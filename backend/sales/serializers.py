from rest_framework import serializers

from .models import CustomerPayment, SalesInvoice, SalesItem


class SalesItemSerializer(serializers.ModelSerializer):
    line_total = serializers.ReadOnlyField()
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = SalesItem
        fields = ["id", "product", "product_name", "quantity", "unit_price", "line_total"]


class CustomerPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerPayment
        fields = ["id", "invoice", "amount", "method", "paid_at"]

    def validate(self, attrs):
        payment = CustomerPayment(**attrs)
        payment.clean()
        return attrs


class SalesInvoiceSerializer(serializers.ModelSerializer):
    items = SalesItemSerializer(many=True)
    total = serializers.ReadOnlyField()
    paid = serializers.ReadOnlyField()
    outstanding = serializers.ReadOnlyField()
    customer_name = serializers.CharField(source="customer.name", read_only=True, default=None)

    class Meta:
        model = SalesInvoice
        fields = ["id", "customer", "customer_name", "status", "created_at", "items", "total", "paid", "outstanding"]

    def create(self, validated_data):
        items = validated_data.pop("items")
        invoice = SalesInvoice.objects.create(**validated_data)
        for item in items:
            SalesItem.objects.create(invoice=invoice, **item)
        return invoice
