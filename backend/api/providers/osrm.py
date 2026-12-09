import math
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

from .common import ProviderError, get_json


MILES_PER_METER = 1 / 1609.344
ROUTE_SAMPLE_FRACTIONS = tuple(index / 10 for index in range(1, 10))
FALLBACK_WAYPOINT_FRACTIONS = (0.2, 0.4, 0.6, 0.8)
FALLBACK_OFFSET_FACTORS = (0.05, 0.15, 0.3)
FALLBACK_MAX_OFFSET_MILES = 100
FALLBACK_BATCH_SIZE = 3
MAX_FALLBACK_WAYPOINTS = (
    len(FALLBACK_WAYPOINT_FRACTIONS) * len(FALLBACK_OFFSET_FACTORS) * 2
)


def _haversine_miles(first, second):
    lon1, lat1 = map(math.radians, first)
    lon2, lat2 = map(math.radians, second)
    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1
    value = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    )
    return 3958.7613 * 2 * math.atan2(
        math.sqrt(value),
        math.sqrt(max(0, 1 - value)),
    )


def _sample_route(route):
    coordinates = route.get("geometry", {}).get("coordinates", [])
    if len(coordinates) < 2:
        return []

    cumulative = [0.0]
    for index in range(1, len(coordinates)):
        cumulative.append(
            cumulative[-1]
            + _haversine_miles(coordinates[index - 1], coordinates[index])
        )
    measured_miles = cumulative[-1]
    if measured_miles <= 0:
        return []

    samples = []
    segment_index = 1
    for fraction in ROUTE_SAMPLE_FRACTIONS:
        target_miles = measured_miles * fraction
        while (
            segment_index < len(cumulative) - 1
            and cumulative[segment_index] < target_miles
        ):
            segment_index += 1

        start_distance = cumulative[segment_index - 1]
        segment_miles = cumulative[segment_index] - start_distance
        fraction_on_segment = (
            (target_miles - start_distance) / segment_miles if segment_miles else 0
        )
        start = coordinates[segment_index - 1]
        end = coordinates[segment_index]
        samples.append(
            (
                start[0] + (end[0] - start[0]) * fraction_on_segment,
                start[1] + (end[1] - start[1]) * fraction_on_segment,
            )
        )
    return samples


def _is_distinct_route(candidate, existing_routes):
    candidate_samples = _sample_route(candidate)
    if not candidate_samples:
        return False

    candidate_miles = float(candidate.get("distance", 0)) * MILES_PER_METER
    minimum_separation_miles = max(0.5, min(15, candidate_miles * 0.015))
    for existing in existing_routes:
        existing_samples = _sample_route(existing)
        if not existing_samples:
            continue
        average_separation = sum(
            _haversine_miles(candidate_point, existing_point)
            for candidate_point, existing_point in zip(
                candidate_samples,
                existing_samples,
            )
        ) / len(candidate_samples)
        if average_separation < minimum_separation_miles:
            return False
    return True


def _fallback_waypoints(origin, destination):
    longitude1 = float(origin["longitude"])
    latitude1 = float(origin["latitude"])
    longitude2 = float(destination["longitude"])
    latitude2 = float(destination["latitude"])
    middle_latitude = (latitude1 + latitude2) / 2
    longitude_delta = (longitude2 - longitude1 + 180) % 360 - 180
    longitude_scale = max(abs(math.cos(math.radians(middle_latitude))), 0.000001)

    east_delta = longitude_delta * longitude_scale
    north_delta = latitude2 - latitude1
    direct_distance = _haversine_miles(
        (longitude1, latitude1),
        (longitude2, latitude2),
    )
    vector_length = math.hypot(east_delta, north_delta)
    if vector_length <= 0:
        return []

    perpendicular_east = -north_delta / vector_length
    perpendicular_north = east_delta / vector_length
    offsets = sorted(
        {
            max(
                1,
                min(
                    FALLBACK_MAX_OFFSET_MILES,
                    direct_distance * factor,
                ),
            )
            for factor in FALLBACK_OFFSET_FACTORS
        }
    )

    waypoints = []
    seen = set()
    for fraction in FALLBACK_WAYPOINT_FRACTIONS:
        base_latitude = latitude1 + (latitude2 - latitude1) * fraction
        base_longitude = longitude1 + longitude_delta * fraction
        for offset_miles in offsets:
            for side in (-1, 1):
                offset = offset_miles * side
                latitude = base_latitude + perpendicular_north * offset / 69
                longitude = (
                    base_longitude
                    + perpendicular_east * offset / (69 * longitude_scale)
                    + 180
                ) % 360 - 180
                waypoint = (round(longitude, 6), round(latitude, 6))
                if -90 < latitude < 90 and waypoint not in seen:
                    seen.add(waypoint)
                    waypoints.append(waypoint)
    return waypoints[:MAX_FALLBACK_WAYPOINTS]


def _fetch_route_via_waypoint(origin, destination, waypoint):
    coordinates = ";".join(
        f"{longitude:.6f},{latitude:.6f}"
        for longitude, latitude in (
            (origin["longitude"], origin["latitude"]),
            waypoint,
            (destination["longitude"], destination["latitude"]),
        )
    )
    query = urllib.parse.urlencode(
        {
            "alternatives": "false",
            "overview": "full",
            "geometries": "geojson",
            "steps": "true",
        }
    )
    data = get_json(
        f"https://router.project-osrm.org/route/v1/driving/{coordinates}?{query}"
    )
    if data.get("code") != "Ok":
        return []
    return data.get("routes", [])


def fetch_routes(origin, destination):
    coordinates = (
        f"{origin['longitude']},{origin['latitude']};"
        f"{destination['longitude']},{destination['latitude']}"
    )
    query = urllib.parse.urlencode(
        {
            "alternatives": "3",
            "overview": "full",
            "geometries": "geojson",
            "steps": "true",
        }
    )
    data = get_json(
        f"https://router.project-osrm.org/route/v1/driving/{coordinates}?{query}"
    )
    if data.get("code") != "Ok" or not data.get("routes"):
        raise ValueError("No drivable routes were found between those locations.")

    routes = []
    for route in data["routes"]:
        if _is_distinct_route(route, routes):
            routes.append(route)
            if len(routes) == 3:
                return routes

    waypoints = _fallback_waypoints(origin, destination)
    provider_errors = []
    for start in range(0, len(waypoints), FALLBACK_BATCH_SIZE):
        batch = waypoints[start : start + FALLBACK_BATCH_SIZE]
        with ThreadPoolExecutor(max_workers=len(batch)) as executor:
            futures = [
                executor.submit(
                    _fetch_route_via_waypoint,
                    origin,
                    destination,
                    waypoint,
                )
                for waypoint in batch
            ]
            for future in futures:
                try:
                    candidates = future.result()
                except ProviderError as error:
                    provider_errors.append(error)
                    continue

                for candidate in candidates:
                    if _is_distinct_route(candidate, routes):
                        routes.append(candidate)
                        if len(routes) == 3:
                            return routes

    if provider_errors:
        raise ProviderError(
            "The routing provider could not find three distinct routes for this trip. "
            f"Waypoint searches also failed: {provider_errors[-1]}"
        ) from provider_errors[-1]
    raise ProviderError(
        "The routing provider could not find three distinct routes for this trip."
    )
