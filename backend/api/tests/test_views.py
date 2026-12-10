import json

from django.test import SimpleTestCase


class ApiViewTests(SimpleTestCase):
    def test_health_endpoint(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_analysis_endpoint_rejects_non_post_requests(self):
        response = self.client.get("/api/trips/analyze/")
        self.assertEqual(response.status_code, 405)

    def test_analysis_endpoint_reports_invalid_json(self):
        response = self.client.post(
            "/api/trips/analyze/",
            data="{",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {"error": "Request body must be valid JSON."})

    def test_forecast_endpoint_rejects_non_post_requests(self):
        response = self.client.get("/api/trips/forecast/")
        self.assertEqual(response.status_code, 405)

    def test_forecast_endpoint_validates_route_count_before_provider_call(self):
        response = self.client.post(
            "/api/trips/forecast/",
            data=json.dumps(
                {
                    "load_weight_lb": 24000,
                    "forecast_offset_hours": 3,
                    "routes": [],
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"error": "Forecast updates must include exactly three routes."},
        )

    def test_analysis_endpoint_validates_before_calling_providers(self):
        response = self.client.post(
            "/api/trips/analyze/",
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"error": "Enter a valid departure time, load weight, and checkpoint interval."},
        )
