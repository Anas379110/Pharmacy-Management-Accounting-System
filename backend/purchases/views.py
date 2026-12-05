from django.core.exceptions import ValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import PurchaseInvoice, SupplierPayment
from .serializers import PurchaseInvoiceSerializer, SupplierPaymentSerializer


class PurchaseInvoiceViewSet(viewsets.ModelViewSet):
    queryset = PurchaseInvoice.objects.select_related("supplier").prefetch_related("items", "payments").order_by("-id")
    serializer_class = PurchaseInvoiceSerializer
    http_method_names = ["get", "post", "delete", "head", "options"]

    def perform_destroy(self, instance):
        if instance.status != PurchaseInvoice.DRAFT:
            raise ValidationError("Only draft invoices can be deleted.")
        instance.delete()

    @action(detail=True, methods=["post"], url_path="post")
    def post_invoice(self, request, pk=None):
        invoice = self.get_object()
        try:
            invoice.post()
        except ValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(invoice).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel_invoice(self, request, pk=None):
        invoice = self.get_object()
        try:
            invoice.cancel()
        except ValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self.get_serializer(invoice).data)


class SupplierPaymentViewSet(viewsets.ModelViewSet):
    queryset = SupplierPayment.objects.select_related("invoice").order_by("-id")
    serializer_class = SupplierPaymentSerializer
    http_method_names = ["get", "post", "head", "options"]
