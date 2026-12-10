import unittest
from datetime import datetime, timezone

from api.serializers import (
    ForecastCheckpointRequest,
    parse_trip_analysis_request,
    parse_trip_forecast_request,
)


def make_forecast_routes(first_latitude=41):
    return [
        {
            "id": f"route-{index}",
            "distance_miles": 10,
            "duration_seconds": 600,
            "checkpoints": [
                {
                    "distance_miles": 0,
                    "latitude": first_latitude,
                    "longitude": -87,
                    "eta": "2026-12-10T09:00:00",
                },
                {
                    "distance_miles": 10,
                    "latitude": 40,
                    "longitude": -86,
                    "eta": "2026-12-10T09:10:00Z",
                },
            ],
        }
        for index in range(1, 4)
    ]


class TripAnalysisRequestTests(unittest.TestCase):
    def test_parses_valid_request_and_assumes_utc_for_naive_time(self):
        request = parse_trip_analysis_request(
            {
                "origin": " Chicago, IL ",
                "destination": "Denver, CO",
                "departure_at": "2026-12-10T09:00:00",
                "load_weight_lb": 24000,
                "interval_miles": 25,
            }
        )
        self.assertEqual(request.origin, "Chicago, IL")
        self.assertEqual(request.departure_at.tzinfo, timezone.utc)
        self.assertEqual(request.forecast_offset_hours, 0)

    def test_rejects_fractional_intervals(self):
        with self.assertRaisesRegex(ValueError, "whole numbers"):
            parse_trip_analysis_request(
                {
                    "origin": "Chicago, IL",
                    "destination": "Denver, CO",
                    "departure_at": datetime.now(timezone.utc).isoformat(),
                    "load_weight_lb": 24000,
                    "interval_miles": 10.5,
                }
            )

    def test_rejects_non_finite_load_weight(self):
        with self.assertRaisesRegex(ValueError, "finite"):
            parse_trip_analysis_request(
                {
                    "origin": "Chicago, IL",
                    "destination": "Denver, CO",
                    "departure_at": datetime.now(timezone.utc).isoformat(),
                    "load_weight_lb": float("inf"),
                    "interval_miles": 25,
                }
            )


class TripForecastRequestTests(unittest.TestCase):
    def test_parses_forecast_routes_and_assumes_utc_for_naive_etas(self):
        request = parse_trip_forecast_request(
            {
                "load_weight_lb": 24000,
                "forecast_offset_hours": 3,
                "routes": make_forecast_routes(),
            }
        )

        self.assertEqual(request.forecast_offset_hours, 3)
        self.assertEqual(len(request.routes), 3)
        self.assertEqual(
            request.routes[0].checkpoints[0],
            ForecastCheckpointRequest(
                distance_miles=0,
                latitude=41,
                longitude=-87,
                eta=datetime(2026, 12, 10, 9, tzinfo=timezone.utc),
            ),
        )

    def test_rejects_forecast_routes_without_three_routes(self):
        with self.assertRaisesRegex(ValueError, "exactly three routes"):
            parse_trip_forecast_request(
                {
                    "load_weight_lb": 24000,
                    "forecast_offset_hours": 3,
                    "routes": [],
                }
            )

    def test_rejects_invalid_checkpoint_coordinates(self):
        with self.assertRaisesRegex(ValueError, "coordinates and distances are invalid"):
            parse_trip_forecast_request(
                {
                    "load_weight_lb": 24000,
                    "forecast_offset_hours": 3,
                    "routes": make_forecast_routes(first_latitude=91),
                }
            )


if __name__ == "__main__":
    unittest.main()
