from dataclasses import dataclass
from datetime import datetime, timezone
import math
from typing import Any


@dataclass(frozen=True)
class TripAnalysisRequest:
    origin: str
    destination: str
    departure_at: datetime
    load_weight_lb: float
    interval_miles: int
    forecast_offset_hours: int


@dataclass(frozen=True)
class ForecastCheckpointRequest:
    distance_miles: float
    latitude: float
    longitude: float
    eta: datetime


@dataclass(frozen=True)
class ForecastRouteRequest:
    id: str
    distance_miles: float
    duration_seconds: int
    checkpoints: tuple[ForecastCheckpointRequest, ...]


@dataclass(frozen=True)
class TripForecastRequest:
    load_weight_lb: float
    forecast_offset_hours: int
    routes: tuple[ForecastRouteRequest, ...]


def parse_trip_analysis_request(payload: Any) -> TripAnalysisRequest:
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object.")

    try:
        departure_at = datetime.fromisoformat(
            str(payload.get("departure_at", "")).replace("Z", "+00:00")
        )
        if departure_at.tzinfo is None:
            departure_at = departure_at.replace(tzinfo=timezone.utc)

        load_weight_lb = float(payload["load_weight_lb"])
        interval_value = float(payload["interval_miles"])
        forecast_value = float(payload.get("forecast_offset_hours", 0))
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("Enter a valid departure time, load weight, and checkpoint interval.") from error

    if not all(math.isfinite(value) for value in (load_weight_lb, interval_value, forecast_value)):
        raise ValueError("Trip values must be finite numbers.")
    if not interval_value.is_integer() or not forecast_value.is_integer():
        raise ValueError("Checkpoint interval and forecast hour must be whole numbers.")

    return TripAnalysisRequest(
        origin=str(payload.get("origin", "")).strip(),
        destination=str(payload.get("destination", "")).strip(),
        departure_at=departure_at,
        load_weight_lb=load_weight_lb,
        interval_miles=int(interval_value),
        forecast_offset_hours=int(forecast_value),
    )


def parse_trip_forecast_request(payload: Any) -> TripForecastRequest:
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object.")

    try:
        load_weight_lb = float(payload["load_weight_lb"])
        forecast_value = float(payload["forecast_offset_hours"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("Enter a valid load weight and forecast hour.") from error

    if not math.isfinite(load_weight_lb) or not math.isfinite(forecast_value):
        raise ValueError("Trip values must be finite numbers.")
    if load_weight_lb <= 0 or load_weight_lb > 200000:
        raise ValueError("Load weight must be between 1 and 200,000 lb.")
    if not forecast_value.is_integer() or not 0 <= forecast_value <= 48:
        raise ValueError("The forecast hour must be a whole number between 0 and 48.")

    routes_data = payload.get("routes")
    if not isinstance(routes_data, list) or len(routes_data) != 3:
        raise ValueError("Forecast updates must include exactly three routes.")

    routes = []
    seen_ids = set()
    for route_data in routes_data:
        if not isinstance(route_data, dict):
            raise ValueError("Each route must be a JSON object.")

        route_id = str(route_data.get("id", "")).strip()
        try:
            route_miles = float(route_data["distance_miles"])
            duration_value = float(route_data["duration_seconds"])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Each route must include valid distance and duration.") from error

        if not route_id or len(route_id) > 64 or route_id in seen_ids:
            raise ValueError("Each route must have a unique valid ID.")
        if (
            not math.isfinite(route_miles)
            or route_miles <= 0
            or route_miles > 10000
            or not math.isfinite(duration_value)
            or duration_value <= 0
            or not duration_value.is_integer()
        ):
            raise ValueError("Each route must include valid distance and duration.")

        checkpoints_data = route_data.get("checkpoints")
        if (
            not isinstance(checkpoints_data, list)
            or not 2 <= len(checkpoints_data) <= 500
        ):
            raise ValueError("Each route must include between 2 and 500 checkpoints.")

        checkpoints = []
        previous_distance = -1.0
        for checkpoint_data in checkpoints_data:
            if not isinstance(checkpoint_data, dict):
                raise ValueError("Each checkpoint must be a JSON object.")
            try:
                distance = float(checkpoint_data["distance_miles"])
                latitude = float(checkpoint_data["latitude"])
                longitude = float(checkpoint_data["longitude"])
                eta = datetime.fromisoformat(
                    str(checkpoint_data["eta"]).replace("Z", "+00:00")
                )
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError("Each checkpoint must include valid coordinates, distance, and ETA.") from error

            if eta.tzinfo is None:
                eta = eta.replace(tzinfo=timezone.utc)
            if (
                not all(math.isfinite(value) for value in (distance, latitude, longitude))
                or distance < previous_distance
                or distance < 0
                or distance > route_miles + 1
                or not -90 <= latitude <= 90
                or not -180 <= longitude <= 180
            ):
                raise ValueError("Checkpoint coordinates and distances are invalid.")

            checkpoints.append(
                ForecastCheckpointRequest(
                    distance_miles=distance,
                    latitude=latitude,
                    longitude=longitude,
                    eta=eta,
                )
            )
            previous_distance = distance

        routes.append(
            ForecastRouteRequest(
                id=route_id,
                distance_miles=route_miles,
                duration_seconds=int(duration_value),
                checkpoints=tuple(checkpoints),
            )
        )
        seen_ids.add(route_id)

    return TripForecastRequest(
        load_weight_lb=load_weight_lb,
        forecast_offset_hours=int(forecast_value),
        routes=tuple(routes),
    )
