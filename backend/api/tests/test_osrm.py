import unittest
from unittest.mock import patch

from api.providers.common import ProviderError
from api.providers.osrm import _is_distinct_route, fetch_routes


def make_route(coordinates, distance_miles):
    return {
        "distance": distance_miles * 1609.344,
        "duration": distance_miles * 60,
        "geometry": {"coordinates": coordinates},
    }


class OsrmRouteTests(unittest.TestCase):
    def setUp(self):
        self.origin = {"longitude": 0, "latitude": 0}
        self.destination = {"longitude": 10, "latitude": 0}
        self.routes = [
            make_route([[0, 0], [3, 0], [7, 0], [10, 0]], 690),
            make_route([[0, 0], [3, 1], [7, 1], [10, 0]], 700),
        ]
        self.third_route = make_route(
            [[0, 0], [2, -2], [5, -2], [8, -1], [10, 0]],
            720,
        )

    @patch("api.providers.osrm.get_json")
    def test_requests_distinct_waypoint_routes_when_osrm_returns_only_two(
        self,
        get_json,
    ):
        def route_response(url):
            if "alternatives=3" in url:
                return {"code": "Ok", "routes": self.routes}
            return {"code": "Ok", "routes": [self.third_route]}

        get_json.side_effect = route_response

        routes = fetch_routes(self.origin, self.destination)

        self.assertEqual(len(routes), 3)
        self.assertIs(routes[2], self.third_route)
        self.assertEqual(get_json.call_count, 4)

    @patch("api.providers.osrm.get_json")
    def test_returns_three_initial_alternatives_without_fallback(self, get_json):
        routes = self.routes + [self.third_route]
        get_json.return_value = {"code": "Ok", "routes": routes}

        result = fetch_routes(self.origin, self.destination)

        self.assertEqual(result, routes)
        get_json.assert_called_once()

    @patch("api.providers.osrm.get_json")
    def test_discards_duplicate_initial_alternatives_and_finds_another_route(
        self,
        get_json,
    ):
        def route_response(url):
            if "alternatives=3" in url:
                return {
                    "code": "Ok",
                    "routes": [self.routes[0], self.routes[0], self.routes[1]],
                }
            return {"code": "Ok", "routes": [self.third_route]}

        get_json.side_effect = route_response

        routes = fetch_routes(self.origin, self.destination)

        self.assertEqual(routes, [self.routes[0], self.routes[1], self.third_route])

    @patch("api.providers.osrm.get_json")
    def test_expands_waypoint_search_when_initial_candidates_are_duplicates(
        self,
        get_json,
    ):
        fallback_calls = 0

        def route_response(url):
            nonlocal fallback_calls
            if "alternatives=3" in url:
                return {"code": "Ok", "routes": self.routes}
            fallback_calls += 1
            route = self.routes[0] if fallback_calls <= 3 else self.third_route
            return {"code": "Ok", "routes": [route]}

        get_json.side_effect = route_response

        routes = fetch_routes(self.origin, self.destination)

        self.assertEqual(len(routes), 3)
        self.assertIs(routes[2], self.third_route)
        self.assertEqual(get_json.call_count, 7)

    def test_accepts_meaningfully_distinct_short_trip_routes(self):
        primary = make_route([[0, 0], [0.15, 0], [0.3, 0]], 21)
        nearby_alternative = make_route(
            [[0, 0], [0.1, 0.02], [0.2, 0.02], [0.3, 0]],
            24,
        )

        self.assertTrue(_is_distinct_route(nearby_alternative, [primary]))

    @patch("api.providers.osrm.get_json")
    def test_surfaces_error_when_no_third_distinct_route_exists(self, get_json):
        def route_response(url):
            if "alternatives=3" in url:
                return {"code": "Ok", "routes": self.routes}
            return {"code": "NoRoute", "routes": []}

        get_json.side_effect = route_response

        with self.assertRaisesRegex(ProviderError, "three distinct routes"):
            fetch_routes(self.origin, self.destination)


if __name__ == "__main__":
    unittest.main()
