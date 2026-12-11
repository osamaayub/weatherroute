import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from api.services.trip_analysis import analyze_trip_data


def _route(latitude):
    return {
        "distance": 30 * 1609.344,
        "duration": 1800,
        "geometry": {"coordinates": [[-87.0, latitude], [-86.5, latitude]]},
        "legs": [{"steps": [{"distance": 30 * 1609.344, "duration": 1800}]}],
    }


CALM = {"wind_mph": 5, "rain_in_hr": 0, "snow_in_hr": 0}
STORM = {"wind_mph": 50, "rain_in_hr": 0, "snow_in_hr": 0}


@patch("api.services.trip_analysis.geocode_place")
@patch("api.services.trip_analysis.fetch_routes")
@patch("api.services.trip_analysis.fetch_weather")
class AnalyzeTripTests(unittest.TestCase):
    now = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)

    def _analyze(self):
        return analyze_trip_data(
            origin="A",
            destination="B",
            departure_at=self.now + timedelta(hours=1),
            load_weight_lb=35000,
            interval_miles=10,
            now=self.now,
        )

    def _setup(self, fetch_weather, fetch_routes, geocode_place, weather):
        geocode_place.side_effect = lambda place: {
            "latitude": 41.0,
            "longitude": -87.0,
            "label": place,
        }
        fetch_routes.return_value = [_route(41.0), _route(41.2), _route(41.4)]
        fetch_weather.side_effect = lambda checkpoints: [
            weather(index) for index in range(len(checkpoints))
        ]

    def test_weather_is_fetched_once_for_all_routes(
        self, fetch_weather, fetch_routes, geocode_place
    ):
        self._setup(fetch_weather, fetch_routes, geocode_place, lambda _: CALM)

        result = self._analyze()

        fetch_weather.assert_called_once()
        # Three routes with checkpoints at 0, 10, 20 and 30 miles.
        self.assertEqual(len(fetch_weather.call_args.args[0]), 12)
        self.assertEqual(len(result["routes"]), 3)

    def test_every_route_has_a_recommended_flag_and_one_is_true(
        self, fetch_weather, fetch_routes, geocode_place
    ):
        # Checkpoints 0-3 belong to route 1, which gets a 50 mph wind at a
        # 35,000 lb load (No Travel). Routes 2 and 3 are calm.
        self._setup(
            fetch_weather,
            fetch_routes,
            geocode_place,
            lambda index: STORM if index < 4 else CALM,
        )

        routes = self._analyze()["routes"]

        self.assertEqual([route["recommended"] for route in routes], [True, False, False])
        self.assertEqual(routes[-1]["id"], "route-1")
        self.assertGreater(routes[-1]["summary"]["no_travel_miles"], 0)
        self.assertNotIn("_checkpoints", routes[0])


if __name__ == "__main__":
    unittest.main()
