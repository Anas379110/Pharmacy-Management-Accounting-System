from rest_framework import serializers

from .models import PurchaseInvoice, PurchaseItem, SupplierPayment


class PurchaseItemSerializer(serializers.ModelSerializer):
    line_total = serializers.ReadOnlyField()

    class Meta:
        model = PurchaseItem
        fields = ["id", "product", "batch_number", "expiry_date", "quantity", "unit_cost", "line_total"]


class SupplierPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierPayment
        fields = ["id", "invoice", "amount", "method", "paid_at"]

    def validate(self, attrs):
        payment = SupplierPayment(**{**attrs, "invoice": attrs.get("invoice")})
        payment.clean()
        return attrs


class PurchaseInvoiceSerializer(serializers.ModelSerializer):
    items = PurchaseItemSerializer(many=True)
    total = serializers.ReadOnlyField()
    paid = serializers.ReadOnlyField()
    outstanding = serializers.ReadOnlyField()
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

    class Meta:
        model = PurchaseInvoice
        fields = ["id", "supplier", "supplier_name", "status", "created_at", "items", "total", "paid", "outstanding"]

    def create(self, validated_data):
        items = validated_data.pop("items")
        invoice = PurchaseInvoice.objects.create(**validated_data)
        for item in items:
            PurchaseItem.objects.create(invoice=invoice, **item)
        return invoice
