from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient


class CoreTests(TestCase):
    def test_health_is_public(self):
        resp = APIClient().get("/api/v1/health/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")
        self.assertEqual(resp.json()["service"], "pharmacy-api")

    def test_jwt_token_flow(self):
        get_user_model().objects.create_superuser("jwt-admin", "a@example.com", "pass12345")
        client = APIClient()
        resp = client.post("/api/v1/auth/token/", {"username": "jwt-admin", "password": "pass12345"}, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        token = resp.json()["access"]
        authed = APIClient()
        authed.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(authed.get("/api/v1/reports/dashboard").status_code, 200)

    def test_business_endpoints_require_auth(self):
        client = APIClient()
        for url in [
            "/api/v1/products/",
            "/api/v1/suppliers/",
            "/api/v1/customers/",
            "/api/v1/batches/",
            "/api/v1/sales-invoices/",
            "/api/v1/purchase-invoices/",
            "/api/v1/reports/dashboard",
        ]:
            self.assertEqual(client.get(url).status_code, 401, url)

    def test_wrong_password_rejected(self):
        get_user_model().objects.create_superuser("jwt-admin2", "b@example.com", "pass12345")
        resp = APIClient().post(
            "/api/v1/auth/token/", {"username": "jwt-admin2", "password": "wrong"}, format="json"
        )
        self.assertEqual(resp.status_code, 401)
