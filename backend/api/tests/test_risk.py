import unittest

from api.domain import classify_weather, summarize_route
from api.services.route_analysis import _build_directions
from api.services.trip_analysis import _recommendation_key


class ClassifyWeatherTests(unittest.TestCase):
    def test_wind_thresholds_and_load_rules(self):
        self.assertEqual(classify_weather(24.9, 0, 0, 50000), "low")
        self.assertEqual(classify_weather(25, 0, 0, 30000), "moderate")
        self.assertEqual(classify_weather(34.9, 0, 0, 30000), "moderate")
        self.assertEqual(classify_weather(35, 0, 0, 40000), "high")
        self.assertEqual(classify_weather(35, 0, 0, 40001), "severe")
        self.assertEqual(classify_weather(45, 0, 0, 30000), "severe")
        self.assertEqual(classify_weather(45, 0, 0, 30001), "no_travel")
        self.assertEqual(classify_weather(54.9, 0, 0, 30000), "severe")
        self.assertEqual(classify_weather(55, 0, 0, 1), "no_travel")

    def test_rain_and_snow_boundaries(self):
        self.assertEqual(classify_weather(0, 0.1, 0, 1), "moderate")
        self.assertEqual(classify_weather(0, 0.25, 0, 1), "high")
        self.assertEqual(classify_weather(0, 0.5, 0, 1), "severe")
        self.assertEqual(classify_weather(0, 1, 0, 1), "severe")
        self.assertEqual(classify_weather(0, 1.001, 0, 1), "no_travel")
        self.assertEqual(classify_weather(0, 0, 0.5, 1), "moderate")
        self.assertEqual(classify_weather(0, 0, 1, 1), "high")
        self.assertEqual(classify_weather(0, 0, 2, 1), "severe")
        self.assertEqual(classify_weather(0, 0, 3, 1), "severe")
        self.assertEqual(classify_weather(0, 0, 3.001, 1), "no_travel")

    def test_route_summary_weights_weather_by_segment_miles(self):
        checkpoints = [
            {"distance_miles": 0, "risk": "high"},
            {"distance_miles": 10, "risk": "low"},
            {"distance_miles": 15, "risk": "low"},
        ]
        summary = summarize_route(checkpoints, 15)
        self.assertEqual(summary["high_miles"], 10)
        self.assertEqual(summary["low_miles"], 5)
        self.assertEqual(summary["average_risk"], 2.333)

    def test_all_low_route_has_nonzero_average_risk(self):
        checkpoints = [
            {"distance_miles": 0, "risk": "low"},
            {"distance_miles": 10, "risk": "low"},
        ]

        summary = summarize_route(checkpoints, 10)

        self.assertEqual(summary["average_risk"], 1)

    def test_route_summary_counts_no_travel_as_highest_risk(self):
        checkpoints = [
            {"distance_miles": 0, "risk": "no_travel"},
            {"distance_miles": 10, "risk": "severe"},
            {"distance_miles": 20, "risk": "low"},
        ]

        summary = summarize_route(checkpoints, 20)

        self.assertEqual(summary["no_travel_miles"], 10)
        self.assertEqual(summary["severe_miles"], 10)
        self.assertEqual(summary["average_risk"], 4.5)
        self.assertEqual(summary["dominant_risk"], "no_travel")

    def test_no_travel_weather_dominates_other_conditions(self):
        self.assertEqual(classify_weather(56, 0, 0, 20000), "no_travel")
        self.assertEqual(classify_weather(20, 1.1, 0, 20000), "no_travel")
        self.assertEqual(classify_weather(20, 0, 3.1, 20000), "no_travel")

    def test_recommendation_orders_severe_high_average_risk_then_duration(self):
        fewer_severe = {
            "summary": {
                "severe_miles": 0,
                "high_miles": 20,
                "average_risk": 2.5,
                "no_travel_miles": 20,
            },
            "duration_seconds": 50000,
        }
        fewer_high = {
            "summary": {
                "severe_miles": 0,
                "high_miles": 10,
                "average_risk": 3,
                "no_travel_miles": 0,
            },
            "duration_seconds": 100000,
        }
        more_severe = {
            "summary": {
                "severe_miles": 1,
                "high_miles": 0,
                "average_risk": 1,
                "no_travel_miles": 0,
            },
            "duration_seconds": 30000,
        }
        lower_average = {
            "summary": {
                "severe_miles": 0,
                "high_miles": 20,
                "average_risk": 1.5,
                "no_travel_miles": 0,
            },
            "duration_seconds": 60000,
        }
        faster_same_risk = {
            "summary": {
                "severe_miles": 0,
                "high_miles": 20,
                "average_risk": 1.5,
                "no_travel_miles": 0,
            },
            "duration_seconds": 30000,
        }
        self.assertLess(_recommendation_key(fewer_high), _recommendation_key(fewer_severe))
        self.assertLess(_recommendation_key(fewer_severe), _recommendation_key(more_severe))
        self.assertLess(_recommendation_key(lower_average), _recommendation_key(fewer_severe))
        self.assertLess(_recommendation_key(faster_same_risk), _recommendation_key(lower_average))

    def test_builds_turn_by_turn_directions_with_arrival_times(self):
        from datetime import datetime, timezone

        departure = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
        route = {
            "legs": [
                {
                    "steps": [
                        {
                            "distance": 1609.344,
                            "duration": 120,
                            "name": "Lake Shore Drive",
                            "maneuver": {
                                "type": "turn",
                                "modifier": "right",
                                "location": [-87.6, 41.8],
                            },
                        },
                        {
                            "distance": 0,
                            "duration": 0,
                            "name": "",
                            "maneuver": {
                                "type": "arrive",
                                "location": [-87.5, 41.7],
                            },
                        },
                    ]
                }
            ]
        }

        directions = _build_directions(route, departure)

        self.assertEqual(directions[0]["instruction"], "Turn right onto Lake Shore Drive")
        self.assertEqual(directions[0]["distance_miles"], 1)
        self.assertEqual(directions[1]["instruction"], "Arrive at your destination")
        self.assertEqual(
            directions[1]["eta"], "2026-12-10T12:02:00+00:00"
        )


if __name__ == "__main__":
    unittest.main()
