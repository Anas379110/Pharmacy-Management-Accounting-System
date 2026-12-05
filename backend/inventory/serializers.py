from rest_framework import serializers

from .models import Batch


class BatchSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    is_expired = serializers.ReadOnlyField()

    class Meta:
        model = Batch
        fields = ["id", "product", "product_name", "batch_number", "expiry_date", "quantity", "received_at", "is_expired"]
