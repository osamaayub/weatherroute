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
