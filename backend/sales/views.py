from django.core.exceptions import ValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import CustomerPayment, SalesInvoice
from .serializers import CustomerPaymentSerializer, SalesInvoiceSerializer


class SalesInvoiceViewSet(viewsets.ModelViewSet):
    queryset = (
        SalesInvoice.objects.select_related("customer").prefetch_related("items__product", "payments").order_by("-id")
    )
    serializer_class = SalesInvoiceSerializer
    http_method_names = ["get", "post", "delete", "head", "options"]

    def perform_destroy(self, instance):
        if instance.status != SalesInvoice.DRAFT:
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


class CustomerPaymentViewSet(viewsets.ModelViewSet):
    queryset = CustomerPayment.objects.select_related("invoice").order_by("-id")
    serializer_class = CustomerPaymentSerializer
    http_method_names = ["get", "post", "head", "options"]
