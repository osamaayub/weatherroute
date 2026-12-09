import math
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from api.domain import classify_weather, summarize_route
from api.providers import fetch_routes, fetch_weather, geocode_place


MILES_PER_METER = 1 / 1609.344


def _haversine_miles(first, second):
    lon1, lat1 = map(math.radians, first)
    lon2, lat2 = map(math.radians, second)
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    )
    return 3958.7613 * 2 * math.atan2(math.sqrt(value), math.sqrt(1 - value))


def _route_path(route):
    coordinates = route.get("geometry", {}).get("coordinates", [])
    if len(coordinates) < 2:
        raise ValueError("The routing provider returned a route without usable geometry.")

    cumulative = [0.0]
    for index in range(1, len(coordinates)):
        cumulative.append(
            cumulative[-1] + _haversine_miles(coordinates[index - 1], coordinates[index])
        )
    return coordinates, cumulative, cumulative[-1]


def _position_at_distance(coordinates, cumulative, distance_miles):
    for index in range(1, len(cumulative)):
        if cumulative[index] >= distance_miles:
            segment_miles = cumulative[index] - cumulative[index - 1]
            fraction = (
                (distance_miles - cumulative[index - 1]) / segment_miles
                if segment_miles
                else 0
            )
            start = coordinates[index - 1]
            end = coordinates[index]
            return (
                start[0] + (end[0] - start[0]) * fraction,
                start[1] + (end[1] - start[1]) * fraction,
            )
    return coordinates[-1]


def _step_durations(route):
    durations = []
    for leg in route.get("legs", []):
        for step in leg.get("steps", []):
            distance = float(step.get("distance", 0)) * MILES_PER_METER
            duration = float(step.get("duration", 0))
            if distance > 0:
                durations.append((distance, duration))
    return durations


def _direction_instruction(step):
    maneuver = step.get("maneuver", {})
    maneuver_type = maneuver.get("type", "continue")
    modifier = maneuver.get("modifier", "")
    road_name = step.get("name") or step.get("ref")

    if maneuver_type == "arrive":
        return "Arrive at your destination"
    if maneuver_type in ("roundabout", "rotary"):
        instruction = "At the roundabout"
        exit_number = maneuver.get("exit")
        if exit_number:
            instruction += f", take exit {exit_number}"
    elif maneuver_type == "depart":
        instruction = "Depart"
    elif maneuver_type == "turn":
        instruction = f"Turn {modifier}".strip()
    elif maneuver_type == "end of road":
        instruction = f"At the end of the road, turn {modifier}".strip()
    elif maneuver_type == "fork":
        instruction = f"Keep {modifier}".strip()
    elif maneuver_type == "merge":
        instruction = f"Merge {modifier}".strip()
    elif maneuver_type == "on ramp":
        instruction = "Take the on-ramp"
    elif maneuver_type == "off ramp":
        instruction = "Take the exit ramp"
    elif maneuver_type == "new name":
        instruction = "Continue"
    else:
        instruction = f"Continue {modifier}".strip()

    if road_name:
        instruction += f" onto {road_name}"
    return instruction


def _build_directions(route, departure_at):
    directions = []
    elapsed_seconds = 0.0
    for leg in route.get("legs", []):
        for step in leg.get("steps", []):
            maneuver = step.get("maneuver", {})
            location = maneuver.get("location", [0, 0])
            duration_seconds = float(step.get("duration", 0))
            directions.append(
                {
                    "instruction": _direction_instruction(step),
                    "distance_miles": round(
                        float(step.get("distance", 0)) * MILES_PER_METER, 1
                    ),
                    "duration_seconds": round(duration_seconds),
                    "eta": (departure_at + timedelta(seconds=elapsed_seconds)).isoformat(),
                    "latitude": round(float(location[1]), 6),
                    "longitude": round(float(location[0]), 6),
                }
            )
            elapsed_seconds += duration_seconds
    return directions


def _elapsed_at_distance(distance_miles, total_miles, route_duration, step_durations):
    if not step_durations:
        return route_duration * distance_miles / total_miles

    distance_left = distance_miles
    elapsed = 0.0
    for step_distance, step_duration in step_durations:
        portion = min(distance_left, step_distance)
        elapsed += step_duration * portion / step_distance
        distance_left -= portion
        if distance_left <= 0:
            break
    return min(elapsed, route_duration)


def _recommendation_key(route):
    summary = route["summary"]
    return (
        summary["severe_miles"],
        summary["high_miles"],
        summary["average_risk"],
        route["duration_seconds"],
    )


def _make_checkpoints(route, departure_at, interval_miles, forecast_offset_hours):
    coordinates, cumulative, measured_miles = _route_path(route)
    route_miles = float(route.get("distance", 0)) * MILES_PER_METER
    total_miles = route_miles or measured_miles
    if total_miles <= 0:
        raise ValueError("The routing provider returned a route with no distance.")

    distances = list(range(0, math.floor(total_miles), interval_miles))
    if not distances or distances[-1] != total_miles:
        distances.append(total_miles)

    route_duration = float(route.get("duration", 0))
    step_durations = _step_durations(route)
    checkpoints = []
    for distance in distances:
        coordinate_distance = distance * measured_miles / total_miles
        longitude, latitude = _position_at_distance(
            coordinates, cumulative, coordinate_distance
        )
        elapsed_seconds = _elapsed_at_distance(
            distance, total_miles, route_duration, step_durations
        )
        eta = departure_at + timedelta(seconds=elapsed_seconds)
        checkpoints.append(
            {
                "distance_miles": round(distance, 1),
                "latitude": round(latitude, 6),
                "longitude": round(longitude, 6),
                "eta": eta,
                "forecast_at": eta + timedelta(hours=forecast_offset_hours),
            }
        )
    return checkpoints, total_miles, route_duration


def _prepare_route(
    route,
    index,
    departure_at,
    interval_miles,
    forecast_offset_hours,
    load_weight_lb,
):
    checkpoints, route_miles, duration_seconds = _make_checkpoints(
        route, departure_at, interval_miles, forecast_offset_hours
    )
    weather_data = fetch_weather(checkpoints)

    public_checkpoints = []
    for checkpoint, weather in zip(checkpoints, weather_data):
        risk = classify_weather(
            weather["wind_mph"],
            weather["rain_in_hr"],
            weather["snow_in_hr"],
            load_weight_lb,
        )
        public_checkpoints.append(
            {
                "distance_miles": checkpoint["distance_miles"],
                "latitude": checkpoint["latitude"],
                "longitude": checkpoint["longitude"],
                "eta": checkpoint["eta"].isoformat(),
                "forecast_at": checkpoint["forecast_at"].isoformat(),
                "weather": {key: round(value, 3) for key, value in weather.items()},
                "risk": risk,
            }
        )

    return {
        "id": f"route-{index + 1}",
        "name": route.get("label") or f"Route {index + 1}",
        "distance_miles": round(route_miles, 1),
        "duration_seconds": round(duration_seconds),
        "eta": (departure_at + timedelta(seconds=duration_seconds)).isoformat(),
        "geometry": route.get("geometry", {}).get("coordinates", []),
        "checkpoints": public_checkpoints,
        "directions": _build_directions(route, departure_at),
        "summary": summarize_route(public_checkpoints, route_miles),
    }


def analyze_trip_data(
    origin,
    destination,
    departure_at,
    load_weight_lb,
    interval_miles,
    forecast_offset_hours=0,
):
    try:
        load_weight_lb = float(load_weight_lb)
        interval_miles = int(interval_miles)
        forecast_offset_hours = int(forecast_offset_hours)
    except (TypeError, ValueError) as error:
        raise ValueError(
            "Load weight, checkpoint interval, and forecast hour must be valid numbers."
        ) from error

    if not origin or not destination:
        raise ValueError("Enter both an origin and a destination.")
    if load_weight_lb <= 0 or load_weight_lb > 200000:
        raise ValueError("Load weight must be between 1 and 200,000 lb.")
    if interval_miles not in (10, 25, 50):
        raise ValueError("Choose a weather checkpoint interval of 10, 25, or 50 miles.")
    if not 0 <= forecast_offset_hours <= 48:
        raise ValueError("The forecast hour must be between 0 and 48.")

    origin_point = geocode_place(origin)
    destination_point = geocode_place(destination)
    routes = fetch_routes(origin_point, destination_point)
    with ThreadPoolExecutor(max_workers=min(3, len(routes))) as executor:
        futures = [
            executor.submit(
                _prepare_route,
                route,
                index,
                departure_at,
                interval_miles,
                forecast_offset_hours,
                load_weight_lb,
            )
            for index, route in enumerate(routes)
        ]
        analyzed_routes = [future.result() for future in futures]
    analyzed_routes.sort(key=_recommendation_key)
    if analyzed_routes:
        analyzed_routes[0]["recommended"] = True

    return {
        "origin_label": origin_point["label"],
        "destination_label": destination_point["label"],
        "checkpoint_interval_miles": interval_miles,
        "forecast_offset_hours": forecast_offset_hours,
        "routes": analyzed_routes,
    }
