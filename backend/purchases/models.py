from django.core.exceptions import ValidationError
from django.db import models, transaction

from inventory.models import Batch


class PurchaseInvoice(models.Model):
    DRAFT, POSTED, CANCELLED = "draft", "posted", "cancelled"
    STATUS_CHOICES = [(DRAFT, "Draft"), (POSTED, "Posted"), (CANCELLED, "Cancelled")]

    supplier = models.ForeignKey("catalog.Supplier", on_delete=models.PROTECT, related_name="purchase_invoices")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"PI-{self.pk} {self.supplier.name} ({self.status})"

    @property
    def total(self):
        return sum((item.line_total for item in self.items.all()), start=0) or 0

    @property
    def paid(self):
        return sum((p.amount for p in self.payments.all()), start=0) or 0

    @property
    def outstanding(self):
        return self.total - self.paid

    @transaction.atomic
    def post(self):
        if self.status != self.DRAFT:
            raise ValidationError("Only a draft invoice can be posted.")
        if not self.items.exists():
            raise ValidationError("Cannot post an invoice with no items.")
        for item in self.items.select_related("product"):
            Batch.objects.create(
                product=item.product,
                batch_number=item.batch_number,
                expiry_date=item.expiry_date,
                quantity=item.quantity,
            )
        self.status = self.POSTED
        self.save(update_fields=["status"])

    @transaction.atomic
    def cancel(self):
        if self.status != self.DRAFT:
            raise ValidationError("Only a draft invoice can be cancelled.")
        self.status = self.CANCELLED
        self.save(update_fields=["status"])


class PurchaseItem(models.Model):
    invoice = models.ForeignKey(PurchaseInvoice, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT)
    batch_number = models.CharField(max_length=64)
    expiry_date = models.DateField()
    quantity = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.unit_cost

    def clean(self):
        from datetime import date

        if self.expiry_date and self.expiry_date <= date.today():
            raise ValidationError("Cannot receive an already-expired batch.")


class SupplierPayment(models.Model):
    CASH, CARD, TRANSFER = "cash", "card", "transfer"
    METHOD_CHOICES = [(CASH, "Cash"), (CARD, "Card"), (TRANSFER, "Transfer")]

    invoice = models.ForeignKey(PurchaseInvoice, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default=CASH)
    paid_at = models.DateField(auto_now_add=True)

    def clean(self):
        if self.amount is not None and self.amount <= 0:
            raise ValidationError("Payment amount must be positive.")
        if self.invoice_id and self.invoice.status != PurchaseInvoice.POSTED:
            raise ValidationError("Payments are only allowed on posted invoices.")
        if self.invoice_id and self.amount is not None:
            existing = self.invoice.paid - (self.amount if self.pk and self.invoice.payments.filter(pk=self.pk).exists() else 0)
            if existing + self.amount > self.invoice.total:
                raise ValidationError("Payment exceeds the invoice outstanding balance.")
