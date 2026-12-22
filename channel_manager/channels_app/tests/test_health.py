"""Smoke tests for home page and health check endpoints."""

from django.test import SimpleTestCase
from django.urls import reverse


class HealthAndHomeEndpointTests(SimpleTestCase):
    """Verify the minimal HTTP endpoints exposed by channels_app."""

    def test_health_endpoint_returns_operational_json(self) -> None:
        response = self.client.get(reverse("channels_app:health"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertJSONEqual(response.content, {"status": "ok"})

    def test_home_page_returns_french_html_for_ytnp(self) -> None:
        response = self.client.get(reverse("channels_app:home"))

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response["Content-Type"])
        self.assertContains(response, "ytnp")
        self.assertContains(response, 'lang="fr"')
