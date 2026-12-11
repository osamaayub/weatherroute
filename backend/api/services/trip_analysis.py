from datetime import datetime, timedelta, timezone
from typing import Any, Mapping

from api.domain import summarize_route
from api.providers import fetch_routes, fetch_weather, geocode_place
from api.providers.common import ProviderError
from api.serializers import TripForecastRequest

from .route_analysis import finish_route, prepare_route, score_checkpoints


# Open-Meteo serves 16 forecast days. A departure 10 days out still leaves room
# for a multi-day drive plus the 48-hour forecast offset.
MAX_DEPARTURE_AHEAD = timedelta(days=10)
MAX_DEPARTURE_PAST = timedelta(hours=1)


def _recommendation_key(
    route: Mapping[str, Any],
) -> tuple[float, float, float, float, int]:
    """Sort key: lower is safer.

    No Travel miles come before Severe miles. The brief lists Severe first, but
    without this a route with No Travel conditions and zero Severe miles would
    beat a route that is merely Severe.
    """
    summary = route["summary"]
    return (
        summary["no_travel_miles"],
        summary["severe_miles"],
        summary["high_miles"],
        summary["average_risk"],
        route["duration_seconds"],
    )


def _mark_recommended(routes: list[dict[str, Any]]) -> None:
    """Sort routes safest first and flag exactly one as recommended."""
    routes.sort(key=_recommendation_key)
    for index, route in enumerate(routes):
        route["recommended"] = index == 0


def analyze_trip_data(
    origin: str,
    destination: str,
    departure_at: datetime,
    load_weight_lb: float,
    interval_miles: int,
    forecast_offset_hours: int = 0,
    now: datetime | None = None,
) -> dict[str, Any]:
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

    now = now or datetime.now(timezone.utc)
    if departure_at < now - MAX_DEPARTURE_PAST:
        raise ValueError("Departure time is in the past. Choose a current or future time.")
    if departure_at > now + MAX_DEPARTURE_AHEAD:
        raise ValueError("Departure must be within the next 10 days, the reliable forecast window.")

    origin_point = geocode_place(origin)
    destination_point = geocode_place(destination)
    routes = fetch_routes(origin_point, destination_point)
    prepared_routes = [
        prepare_route(route, index, departure_at, interval_miles, forecast_offset_hours)
        for index, route in enumerate(routes)
    ]

    # One batched weather lookup for all three routes instead of one per route.
    all_checkpoints = [
        checkpoint for prepared in prepared_routes for checkpoint in prepared["_checkpoints"]
    ]
    weather_data = fetch_weather(all_checkpoints)
    if len(weather_data) != len(all_checkpoints):
        raise ProviderError("The weather provider returned an incomplete checkpoint forecast.")

    analyzed_routes = []
    weather_index = 0
    for prepared in prepared_routes:
        next_index = weather_index + len(prepared["_checkpoints"])
        analyzed_routes.append(
            finish_route(prepared, weather_data[weather_index:next_index], load_weight_lb)
        )
        weather_index = next_index

    _mark_recommended(analyzed_routes)

    return {
        "origin_label": origin_point["label"],
        "destination_label": destination_point["label"],
        "checkpoint_interval_miles": interval_miles,
        "forecast_offset_hours": forecast_offset_hours,
        "routes": analyzed_routes,
    }


def refresh_trip_forecast_data(request: TripForecastRequest) -> dict[str, Any]:
    checkpoints_by_route = []
    all_checkpoints = []
    for route in request.routes:
        checkpoints = [
            {
                "distance_miles": checkpoint.distance_miles,
                "latitude": checkpoint.latitude,
                "longitude": checkpoint.longitude,
                "eta": checkpoint.eta,
                "forecast_at": checkpoint.eta
                + timedelta(hours=request.forecast_offset_hours),
            }
            for checkpoint in route.checkpoints
        ]
        checkpoints_by_route.append((route, checkpoints))
        all_checkpoints.extend(checkpoints)

    weather_data = fetch_weather(all_checkpoints)
    analyzed_routes = []
    weather_index = 0
    for route, checkpoints in checkpoints_by_route:
        next_weather_index = weather_index + len(checkpoints)
        public_checkpoints = score_checkpoints(
            checkpoints,
            weather_data[weather_index:next_weather_index],
            request.load_weight_lb,
        )
        weather_index = next_weather_index
        analyzed_routes.append(
            {
                "id": route.id,
                "distance_miles": route.distance_miles,
                "duration_seconds": route.duration_seconds,
                "checkpoints": public_checkpoints,
                "summary": summarize_route(public_checkpoints, route.distance_miles),
            }
        )

    _mark_recommended(analyzed_routes)

    return {
        "forecast_offset_hours": request.forecast_offset_hours,
        "routes": analyzed_routes,
    }
