from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase

from catalog.models import Product
from .models import Batch


class InventoryTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(name="P1", barcode="B1", sale_price=10, purchase_price=6)

    def _batch(self, days, qty, bn):
        return Batch.objects.create(
            product=self.product, batch_number=bn, expiry_date=date.today() + timedelta(days=days), quantity=qty
        )

    def test_fefo_order(self):
        late = self._batch(200, 5, "late")
        early = self._batch(30, 5, "early")
        used = Batch.allocate_fefo(self.product, 7)
        self.assertEqual(used[0], (early, 5))
        self.assertEqual(used[1], (late, 2))
        early.refresh_from_db()
        late.refresh_from_db()
        self.assertEqual((early.quantity, late.quantity), (0, 3))

    def test_expired_excluded_from_available(self):
        self._batch(-1, 10, "expired")
        self._batch(10, 4, "fresh")
        self.assertEqual(Batch.available_quantity(self.product), 4)

    def test_selling_expired_rejected(self):
        self._batch(-5, 10, "expired")
        with self.assertRaises(ValidationError):
            Batch.allocate_fefo(self.product, 3)

    def test_insufficient_stock_rejected_and_rolled_back(self):
        b = self._batch(100, 2, "small")
        with self.assertRaises(ValidationError):
            Batch.allocate_fefo(self.product, 5)
        b.refresh_from_db()
        self.assertEqual(b.quantity, 2)

    def test_zero_quantity_rejected(self):
        with self.assertRaises(ValidationError):
            Batch.allocate_fefo(self.product, 0)
