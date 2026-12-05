from datetime import date, timedelta

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Batch
from .serializers import BatchSerializer


class BatchViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Batch.objects.select_related("product").order_by("expiry_date", "id")
    serializer_class = BatchSerializer
    filterset_fields = ["product"]

    @action(detail=False, methods=["get"], url_path="near-expiry")
    def near_expiry(self, request):
        days = int(request.query_params.get("days", 90))
        limit = date.today() + timedelta(days=days)
        qs = self.get_queryset().filter(quantity__gt=0, expiry_date__gt=date.today(), expiry_date__lte=limit)
        return Response(self.get_serializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="expired")
    def expired(self, request):
        qs = self.get_queryset().filter(quantity__gt=0, expiry_date__lte=date.today())
        return Response(self.get_serializer(qs, many=True).data)
