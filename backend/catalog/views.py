from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Customer, Product, Supplier
from .serializers import CustomerSerializer, ProductSerializer, SupplierSerializer


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.order_by("name")
    serializer_class = SupplierSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.order_by("name")
    serializer_class = CustomerSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.order_by("name")
    serializer_class = ProductSerializer

    @action(detail=False, methods=["get"], url_path="lookup")
    def lookup(self, request):
        """Barcode-scanner lookup: a keyboard-wedge scanner sends the code and Enter."""
        barcode = request.query_params.get("barcode", "").strip()
        if not barcode:
            return Response({"detail": "barcode query param is required"}, status=400)
        try:
            product = Product.objects.get(barcode=barcode, is_active=True)
        except Product.DoesNotExist:
            return Response({"detail": "product not found"}, status=404)
        return Response(self.get_serializer(product).data)
