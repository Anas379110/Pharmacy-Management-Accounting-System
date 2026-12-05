from django.core.exceptions import ValidationError
from django.db import models, transaction

from inventory.models import Batch


class SalesInvoice(models.Model):
    DRAFT, POSTED, CANCELLED = "draft", "posted", "cancelled"
    STATUS_CHOICES = [(DRAFT, "Draft"), (POSTED, "Posted"), (CANCELLED, "Cancelled")]

    customer = models.ForeignKey(
        "catalog.Customer", on_delete=models.PROTECT, null=True, blank=True, related_name="sales_invoices"
    )  # null = walk-in counter sale
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"SI-{self.pk} ({self.status})"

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
            Batch.allocate_fefo(item.product, item.quantity)
        self.status = self.POSTED
        self.save(update_fields=["status"])

    @transaction.atomic
    def cancel(self):
        if self.status != self.DRAFT:
            raise ValidationError("Only a draft invoice can be cancelled.")
        self.status = self.CANCELLED
        self.save(update_fields=["status"])


class SalesItem(models.Model):
    invoice = models.ForeignKey(SalesInvoice, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.unit_price


class CustomerPayment(models.Model):
    CASH, CARD, TRANSFER = "cash", "card", "transfer"
    METHOD_CHOICES = [(CASH, "Cash"), (CARD, "Card"), (TRANSFER, "Transfer")]

    invoice = models.ForeignKey(SalesInvoice, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default=CASH)
    paid_at = models.DateField(auto_now_add=True)

    def clean(self):
        if self.amount is not None and self.amount <= 0:
            raise ValidationError("Payment amount must be positive.")
        if self.invoice_id and self.invoice.status != SalesInvoice.POSTED:
            raise ValidationError("Payments are only allowed on posted invoices.")
        if self.invoice_id and self.amount is not None:
            existing = self.invoice.paid - (self.amount if self.pk and self.invoice.payments.filter(pk=self.pk).exists() else 0)
            if existing + self.amount > self.invoice.total:
                raise ValidationError("Payment exceeds the invoice outstanding balance.")
