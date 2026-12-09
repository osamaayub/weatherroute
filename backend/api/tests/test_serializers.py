import unittest
from datetime import datetime, timezone

from api.serializers import parse_trip_analysis_request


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
