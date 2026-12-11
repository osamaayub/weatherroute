import urllib.parse
from datetime import timedelta, timezone
from threading import BoundedSemaphore

from .common import ProviderError, get_json


_WEATHER_REQUEST_LIMIT = BoundedSemaphore(1)


def _fetch_weather_chunk(checkpoints):
    latitude = ",".join(f"{point['latitude']:.6f}" for point in checkpoints)
    longitude = ",".join(f"{point['longitude']:.6f}" for point in checkpoints)
    query = urllib.parse.urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "wind_speed_10m,rain,showers,snowfall",
            "wind_speed_unit": "mph",
            "start_date": min(point["forecast_at"] for point in checkpoints)
            .astimezone(timezone.utc)
            .date()
            .isoformat(),
            "end_date": (
                max(point["forecast_at"] for point in checkpoints).astimezone(timezone.utc)
                + timedelta(hours=1)
            )
            .date()
            .isoformat(),
            "timezone": "UTC",
        }
    )
    with _WEATHER_REQUEST_LIMIT:
        data = get_json(f"https://api.open-meteo.com/v1/forecast?{query}")
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or len(data) != len(checkpoints):
        raise ProviderError("The weather provider returned an incomplete checkpoint forecast.")

    results = []
    for point, forecast in zip(checkpoints, data):
        hourly = forecast.get("hourly", {})
        times = hourly.get("time", [])
        if not times:
            raise ProviderError("The weather provider returned no hourly forecast data.")

        forecast_time = point["forecast_at"].astimezone(timezone.utc)
        target = forecast_time.replace(minute=0, second=0, microsecond=0)
        if forecast_time.minute >= 30:
            target += timedelta(hours=1)
        target_iso = target.strftime("%Y-%m-%dT%H:%M")
        try:
            index = times.index(target_iso)
        except ValueError as error:
            raise ProviderError(
                f"Forecast data is unavailable for {forecast_time.strftime('%b %d at %I %p UTC')}. "
                "Choose a departure within the available forecast window."
            ) from error

        try:
            results.append(
                {
                    "wind_mph": float(hourly["wind_speed_10m"][index]),
                    "rain_in_hr": (
                        float(hourly["rain"][index]) + float(hourly["showers"][index])
                    )
                    / 25.4,
                    "snow_in_hr": float(hourly["snowfall"][index]) / 2.54,
                }
            )
        except (IndexError, KeyError, TypeError, ValueError) as error:
            raise ProviderError(
                "The weather provider returned incomplete weather conditions."
            ) from error
    return results


def fetch_weather(checkpoints):
    chunks = [checkpoints[start : start + 40] for start in range(0, len(checkpoints), 40)]
    return [
        point
        for chunk in chunks
        for point in _fetch_weather_chunk(chunk)
    ]
