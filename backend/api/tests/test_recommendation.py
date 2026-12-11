import unittest
from datetime import datetime, timedelta, timezone

from api.services.trip_analysis import _recommendation_key, analyze_trip_data


def _route(name, *, no_travel=0, severe=0, high=0, average=1.0, duration=3600):
    return {
        "name": name,
        "duration_seconds": duration,
        "summary": {
            "no_travel_miles": no_travel,
            "severe_miles": severe,
            "high_miles": high,
            "average_risk": average,
        },
    }


class RecommendationOrderTests(unittest.TestCase):
    def test_no_travel_miles_outrank_severe_miles(self):
        blocked = _route("blocked", no_travel=50, average=1.2, duration=100)
        severe = _route("severe", severe=5, average=1.1, duration=200)

        ranked = sorted([blocked, severe], key=_recommendation_key)

        self.assertEqual(ranked[0]["name"], "severe")

    def test_follows_brief_order_when_no_travel_is_equal(self):
        routes = [
            _route("slow-clear", duration=9000),
            _route("fast-high", high=10, duration=3000),
            _route("fast-severe", severe=1, duration=1000),
            _route("clear-but-riskier-average", average=1.4, duration=1000),
        ]

        ranked = [route["name"] for route in sorted(routes, key=_recommendation_key)]

        self.assertEqual(
            ranked,
            ["slow-clear", "clear-but-riskier-average", "fast-high", "fast-severe"],
        )

    def test_duration_breaks_full_ties(self):
        slow = _route("slow", duration=7200)
        fast = _route("fast", duration=3600)

        self.assertEqual(sorted([slow, fast], key=_recommendation_key)[0]["name"], "fast")


class DepartureWindowTests(unittest.TestCase):
    now = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)

    def _analyze(self, departure_at):
        return analyze_trip_data(
            origin="Chicago, IL",
            destination="Denver, CO",
            departure_at=departure_at,
            load_weight_lb=30000,
            interval_miles=25,
            now=self.now,
        )

    def test_rejects_departure_in_the_past(self):
        with self.assertRaisesRegex(ValueError, "in the past"):
            self._analyze(self.now - timedelta(hours=2))

    def test_rejects_departure_beyond_forecast_window(self):
        with self.assertRaisesRegex(ValueError, "within the next 10 days"):
            self._analyze(self.now + timedelta(days=11))


if __name__ == "__main__":
    unittest.main()
