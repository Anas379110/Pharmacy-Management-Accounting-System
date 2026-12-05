from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from catalog.models import Customer, Product
from inventory.models import Batch
from .models import CustomerPayment, SalesInvoice


class SalesTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(name="C1")
        self.product = Product.objects.create(name="P1", barcode="B1", sale_price=10, purchase_price=6, min_stock=2)
        Batch.objects.create(
            product=self.product, batch_number="bn1", expiry_date=date.today() + timedelta(days=100), quantity=20
        )

    def _invoice(self, qty=5, customer=None):
        inv = SalesInvoice.objects.create(customer=customer)
        inv.items.create(product=self.product, quantity=qty, unit_price=self.product.sale_price)
        return inv

    def test_post_deducts_stock(self):
        inv = self._invoice(5)
        inv.post()
        self.assertEqual(Batch.available_quantity(self.product), 15)
        self.assertEqual(inv.total, Decimal("50.00"))

    def test_walk_in_sale_allowed(self):
        inv = self._invoice(1)
        self.assertIsNone(inv.customer)
        inv.post()
        self.assertEqual(inv.status, "posted")

    def test_overselling_rejected(self):
        inv = self._invoice(25)
        with self.assertRaises(ValidationError):
            inv.post()
        inv.refresh_from_db()
        self.assertEqual(inv.status, "draft")
        self.assertEqual(Batch.available_quantity(self.product), 20)

    def test_empty_invoice_cannot_post(self):
        inv = SalesInvoice.objects.create(customer=self.customer)
        with self.assertRaises(ValidationError):
            inv.post()

    def test_post_twice_rejected(self):
        inv = self._invoice(1)
        inv.post()
        with self.assertRaises(ValidationError):
            inv.post()

    def test_cancel_draft_keeps_stock(self):
        inv = self._invoice(3)
        inv.cancel()
        self.assertEqual(Batch.available_quantity(self.product), 20)
        with self.assertRaises(ValidationError):
            inv.post()

    def test_payment_tracking(self):
        inv = self._invoice(5)
        inv.post()
        CustomerPayment.objects.create(invoice=inv, amount=20, method="cash")
        self.assertEqual(inv.outstanding, Decimal("30.00"))
        with self.assertRaises(ValidationError):
            CustomerPayment(invoice=inv, amount=40, method="card").clean()

    def test_rate_captured_on_item(self):
        inv = self._invoice(2)
        item = inv.items.get()
        self.product.sale_price = 99
        self.product.save()
        self.assertEqual(item.line_total, Decimal("20.00"))
