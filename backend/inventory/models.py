from datetime import date

from django.core.exceptions import ValidationError
from django.db import models, transaction


class Batch(models.Model):
    """One received lot of a product with its own expiry date."""

    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=64)
    expiry_date = models.DateField()
    quantity = models.PositiveIntegerField()
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("product", "batch_number")
        ordering = ["expiry_date", "id"]

    def __str__(self):
        return f"{self.product.name} #{self.batch_number} exp {self.expiry_date} ({self.quantity})"

    @property
    def is_expired(self):
        return self.expiry_date <= date.today()

    @classmethod
    def available_quantity(cls, product, today=None):
        today = today or date.today()
        return (
            cls.objects.filter(product=product, expiry_date__gt=today)
            .aggregate(models.Sum("quantity"))["quantity__sum"]
            or 0
        )

    @classmethod
    @transaction.atomic
    def allocate_fefo(cls, product, quantity):
        """Deduct `quantity` first-expiry-first-out. Returns the (batch, qty) pairs used."""
        if quantity <= 0:
            raise ValidationError("Quantity must be positive.")
        batches = list(
            cls.objects.select_for_update()
            .filter(product=product, quantity__gt=0, expiry_date__gt=date.today())
            .order_by("expiry_date", "id")
        )
        remaining = quantity
        used = []
        for batch in batches:
            if remaining == 0:
                break
            take = min(batch.quantity, remaining)
            batch.quantity -= take
            batch.save(update_fields=["quantity"])
            used.append((batch, take))
            remaining -= take
        if remaining > 0:
            raise ValidationError(
                f"Not enough unexpired stock for {product.name}: requested {quantity}, available {quantity - remaining}."
            )
        return used
