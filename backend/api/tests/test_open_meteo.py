import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from api.providers.open_meteo import _fetch_weather_chunk


class OpenMeteoTests(unittest.TestCase):
    @patch("api.providers.open_meteo.get_json")
    def test_converts_precipitation_and_snowfall_to_inches_per_hour(self, get_json):
        get_json.return_value = {
            "hourly": {
                "time": ["2026-12-10T12:00"],
                "wind_speed_10m": [35],
                "rain": [20.32],
                "showers": [5.08],
                "snowfall": [2.54],
            }
        }
        checkpoints = [
            {
                "latitude": 41.88,
                "longitude": -87.63,
                "forecast_at": datetime(2026, 12, 10, 12, tzinfo=timezone.utc),
            }
        ]

        result = _fetch_weather_chunk(checkpoints)

        self.assertEqual(result[0]["rain_in_hr"], 1)
        self.assertEqual(result[0]["snow_in_hr"], 1)

    @patch("api.providers.open_meteo.get_json")
    def test_requests_only_the_dates_the_checkpoints_need(self, get_json):
        get_json.return_value = [
            {
                "hourly": {
                    "time": [time],
                    "wind_speed_10m": [5],
                    "rain": [0],
                    "showers": [0],
                    "snowfall": [0],
                }
            }
            for time in ("2026-12-10T12:00", "2026-12-12T00:00")
        ]
        checkpoints = [
            {
                "latitude": 41.88,
                "longitude": -87.63,
                "forecast_at": datetime(2026, 12, 10, 12, tzinfo=timezone.utc),
            },
            {
                "latitude": 39.74,
                "longitude": -104.99,
                "forecast_at": datetime(2026, 12, 11, 23, 40, tzinfo=timezone.utc),
            },
        ]

        _fetch_weather_chunk(checkpoints)

        url = get_json.call_args.args[0]
        self.assertIn("start_date=2026-12-10", url)
        self.assertIn("end_date=2026-12-12", url)
        self.assertNotIn("forecast_days", url)


if __name__ == "__main__":
    unittest.main()
