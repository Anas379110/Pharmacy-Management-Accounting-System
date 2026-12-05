from rest_framework import serializers

from .models import Customer, Product, Supplier


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ["id", "name", "phone", "company", "is_active"]


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ["id", "name", "phone", "is_active"]


class ProductSerializer(serializers.ModelSerializer):
    stock = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "name", "barcode", "unit", "sale_price", "purchase_price", "min_stock", "is_active", "stock"]

    def get_stock(self, obj):
        from inventory.models import Batch

        return Batch.available_quantity(obj)
