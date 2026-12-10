from datetime import datetime
from typing import Any, Mapping

from api.providers import fetch_routes, geocode_place

from .route_analysis import analyze_route


def _recommendation_key(route: Mapping[str, Any]) -> tuple[float, float, float, int]:
    summary = route["summary"]
    return (
        summary["severe_miles"],
        summary["high_miles"],
        summary["average_risk"],
        route["duration_seconds"],
    )


def analyze_trip_data(
    origin: str,
    destination: str,
    departure_at: datetime,
    load_weight_lb: float,
    interval_miles: int,
    forecast_offset_hours: int = 0,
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

    origin_point = geocode_place(origin)
    destination_point = geocode_place(destination)
    routes = fetch_routes(origin_point, destination_point)
    analyzed_routes = [
        analyze_route(
            route,
            index,
            departure_at,
            interval_miles,
            forecast_offset_hours,
            load_weight_lb,
        )
        for index, route in enumerate(routes)
    ]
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
