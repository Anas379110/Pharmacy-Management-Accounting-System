from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Product, Supplier


class CatalogTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        token = APIClient().post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_create_product(self):
        resp = self.client.post(
            "/api/v1/products/",
            {"name": "Aspirin 100mg", "barcode": "9001", "unit": "box", "sale_price": "8.00", "purchase_price": "5.00", "min_stock": 4},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.json()["stock"], 0)

    def test_barcode_unique(self):
        Product.objects.create(name="A", barcode="9002", sale_price=1, purchase_price=1)
        resp = self.client.post(
            "/api/v1/products/",
            {"name": "B", "barcode": "9002", "sale_price": "2.00", "purchase_price": "1.00"},
            format="json",
        )
        self.assertEqual(resp.status_code, 400)

    def test_barcode_lookup(self):
        Product.objects.create(name="Vit C", barcode="9003", sale_price=3, purchase_price=2)
        resp = self.client.get("/api/v1/products/lookup/?barcode=9003")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["name"], "Vit C")

    def test_lookup_missing_and_blank(self):
        self.assertEqual(self.client.get("/api/v1/products/lookup/?barcode=nope").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/products/lookup/").status_code, 400)

    def test_supplier_crud(self):
        resp = self.client.post("/api/v1/suppliers/", {"name": "Med Supply", "phone": "1"}, format="json")
        self.assertEqual(resp.status_code, 201)
        supplier = Supplier.objects.get(name="Med Supply")
        self.assertTrue(self.client.get(f"/api/v1/suppliers/{supplier.id}/").json()["is_active"])
