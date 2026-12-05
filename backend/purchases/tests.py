from datetime import date, timedelta

from django.test import TestCase

from catalog.models import Product, Supplier
from inventory.models import Batch
from .models import PurchaseInvoice


class PurchaseTests(TestCase):
    def setUp(self):
        self.supplier = Supplier.objects.create(name="S1")
        self.product = Product.objects.create(name="P1", barcode="B1", sale_price=10, purchase_price=6)

    def _invoice(self):
        inv = PurchaseInvoice.objects.create(supplier=self.supplier)
        inv.items.create(
            product=self.product, batch_number="bn1", expiry_date=date.today() + timedelta(days=100),
            quantity=10, unit_cost=6,
        )
        return inv

    def test_post_creates_batch(self):
        inv = self._invoice()
        inv.post()
        self.assertEqual(Batch.objects.get().quantity, 10)
        self.assertEqual(inv.status, "posted")

    def test_empty_invoice_cannot_post(self):
        inv = PurchaseInvoice.objects.create(supplier=self.supplier)
        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            inv.post()

    def test_outstanding_and_payment_limit(self):
        inv = self._invoice()
        inv.post()
        self.assertEqual(inv.total, 60)
        inv.payments.create(amount=25, method="cash")
        self.assertEqual(inv.outstanding, 35)
        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            inv.payments.model(invoice=inv, amount=50, method="cash").clean()

    def test_payment_on_draft_rejected(self):
        inv = self._invoice()
        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            inv.payments.model(invoice=inv, amount=5, method="cash").clean()
