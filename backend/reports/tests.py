from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from catalog.models import Customer, Product, Supplier
from inventory.models import Batch
from purchases.models import PurchaseInvoice
from sales.models import SalesInvoice


class ReportTests(TestCase):
    def setUp(self):
        get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345")
        token = APIClient().post(
            "/api/v1/auth/token/", {"username": "admin", "password": "pass12345"}, format="json"
        ).json()["access"]
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.supplier = Supplier.objects.create(name="S1")
        self.customer = Customer.objects.create(name="C1")
        self.product = Product.objects.create(name="P1", barcode="B1", sale_price=10, purchase_price=6, min_stock=5)
        Batch.objects.create(
            product=self.product, batch_number="bn1", expiry_date=date.today() + timedelta(days=30), quantity=8
        )
        inv = SalesInvoice.objects.create(customer=self.customer)
        inv.items.create(product=self.product, quantity=3, unit_price=10)
        inv.post()
        pinv = PurchaseInvoice.objects.create(supplier=self.supplier)
        pinv.items.create(
            product=self.product, batch_number="bn2", expiry_date=date.today() + timedelta(days=200),
            quantity=10, unit_cost=6,
        )
        pinv.post()
        pinv.payments.create(amount=20, method="transfer")

    def test_dashboard(self):
        data = self.client.get("/api/v1/reports/dashboard").json()
        self.assertEqual(data["products"], 1)
        self.assertEqual(data["sales_today_count"], 1)
        self.assertEqual(Decimal(data["sales_today_total"]), Decimal("30.00"))
        self.assertEqual(data["low_stock"], 0)  # stock 8+10-3 = 15, min 5
        self.assertEqual(Decimal(data["sales_outstanding"]), Decimal("30.00"))
        self.assertEqual(Decimal(data["purchases_outstanding"]), Decimal("40.00"))
        self.assertEqual(data["near_expiry_batches"], 1)

    def test_cash_reconciliation(self):
        data = self.client.get("/api/v1/reports/cash-reconciliation").json()
        self.assertEqual(Decimal(data["by_method"]["transfer"]["paid_out"]), Decimal("20.00"))
        self.assertEqual(Decimal(data["net"]), Decimal("-20.00"))

    def test_balances(self):
        cust = self.client.get("/api/v1/reports/customer-balances").json()
        self.assertEqual(Decimal(cust[0]["outstanding"]), Decimal("30.00"))
        supp = self.client.get("/api/v1/reports/supplier-balances").json()
        self.assertEqual(Decimal(supp[0]["outstanding"]), Decimal("40.00"))

    def test_inventory_csv(self):
        resp = self.client.get("/api/v1/reports/inventory.csv")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("text/csv", resp["Content-Type"])
        self.assertIn("P1", resp.content.decode("utf-8-sig"))

    def test_sales_csv(self):
        resp = self.client.get("/api/v1/reports/sales.csv")
        self.assertIn("30.00", resp.content.decode("utf-8-sig"))
