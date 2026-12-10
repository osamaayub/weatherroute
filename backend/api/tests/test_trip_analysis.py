import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from api.serializers import (
    ForecastCheckpointRequest,
    ForecastRouteRequest,
    TripForecastRequest,
)
from api.services.route_analysis import analyze_route
from api.services.trip_analysis import refresh_trip_forecast_data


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


class TripForecastRefreshTests(unittest.TestCase):
    @patch("api.services.trip_analysis.fetch_weather")
    def test_refresh_batches_weather_and_recalculates_route_recommendations(
        self,
        fetch_weather,
    ):
        departure = datetime(2026, 12, 10, 9, tzinfo=timezone.utc)
        routes = tuple(
            ForecastRouteRequest(
                id=f"route-{index}",
                distance_miles=10,
                duration_seconds=600,
                checkpoints=(
                    ForecastCheckpointRequest(0, 41, -87, departure),
                    ForecastCheckpointRequest(
                        10,
                        40,
                        -86,
                        departure + timedelta(minutes=10),
                    ),
                ),
            )
            for index in range(1, 4)
        )
        request = TripForecastRequest(
            load_weight_lb=25000,
            forecast_offset_hours=3,
            routes=routes,
        )
        fetch_weather.return_value = [
            {"wind_mph": 10, "rain_in_hr": 0, "snow_in_hr": 0},
            {"wind_mph": 10, "rain_in_hr": 0, "snow_in_hr": 0},
            {"wind_mph": 40, "rain_in_hr": 0, "snow_in_hr": 0},
            {"wind_mph": 10, "rain_in_hr": 0, "snow_in_hr": 0},
            {"wind_mph": 46, "rain_in_hr": 0, "snow_in_hr": 0},
            {"wind_mph": 10, "rain_in_hr": 0, "snow_in_hr": 0},
        ]

        result = refresh_trip_forecast_data(request)

        fetch_weather.assert_called_once()
        weather_checkpoints = fetch_weather.call_args.args[0]
        self.assertEqual(len(weather_checkpoints), 6)
        self.assertEqual(
            weather_checkpoints[0]["forecast_at"],
            departure + timedelta(hours=3),
        )
        self.assertEqual(
            [route["id"] for route in result["routes"]],
            ["route-1", "route-2", "route-3"],
        )
        self.assertTrue(result["routes"][0]["recommended"])
        self.assertFalse(result["routes"][1]["recommended"])
        self.assertEqual(result["routes"][1]["summary"]["high_miles"], 10)
        self.assertEqual(result["routes"][2]["summary"]["severe_miles"], 10)
        self.assertEqual(
            result["routes"][1]["checkpoints"][0]["forecast_at"],
            (departure + timedelta(hours=3)).isoformat(),
        )


if __name__ == "__main__":
    unittest.main()
