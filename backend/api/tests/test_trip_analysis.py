import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from api.services.route_analysis import analyze_route


class TripAnalysisCheckpointTests(unittest.TestCase):
    @patch("api.services.route_analysis.fetch_weather")
    def test_weather_checkpoints_use_step_etas_and_forecast_offset(self, fetch_weather):
        departure_at = datetime(2026, 1, 1, 8, tzinfo=timezone.utc)
        route = {
            "distance": 52 * 1609.344,
            "duration": 4400,
            "geometry": {
                "coordinates": [[-87.0, 41.0], [-86.5, 41.0], [-86.0, 41.0]]
            },
            "legs": [
                {
                    "steps": [
                        {"distance": 20 * 1609.344, "duration": 1200},
                        {"distance": 32 * 1609.344, "duration": 3200},
                    ]
                }
            ],
        }
        fetch_weather.return_value = [
            {"wind_mph": 10, "rain_in_hr": 0, "snow_in_hr": 0}
            for _ in range(4)
        ]

        result = analyze_route(
            route,
            index=0,
            departure_at=departure_at,
            interval_miles=25,
            forecast_offset_hours=3,
            load_weight_lb=25000,
        )

        checkpoints = fetch_weather.call_args.args[0]
        expected_arrivals = [
            departure_at + timedelta(seconds=seconds)
            for seconds in (0, 1700, 4200, 4400)
        ]
        expected_forecasts = [
            arrival + timedelta(hours=3) for arrival in expected_arrivals
        ]

        self.assertEqual(
            [checkpoint["distance_miles"] for checkpoint in checkpoints],
            [0, 25, 50, 52],
        )
        self.assertEqual(
            [checkpoint["eta"] for checkpoint in checkpoints],
            expected_arrivals,
        )
        self.assertEqual(
            [checkpoint["forecast_at"] for checkpoint in checkpoints],
            expected_forecasts,
        )
        self.assertEqual(
            [checkpoint["forecast_at"] for checkpoint in result["checkpoints"]],
            [forecast.isoformat() for forecast in expected_forecasts],
        )


if __name__ == "__main__":
    unittest.main()
