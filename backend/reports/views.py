import csv
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Sum
from django.http import HttpResponse
from django.utils.dateparse import parse_date
from rest_framework.decorators import api_view
from rest_framework.response import Response

from catalog.models import Customer, Product, Supplier
from inventory.models import Batch
from purchases.models import PurchaseInvoice, SupplierPayment
from sales.models import CustomerPayment, SalesInvoice


def _csv_response(filename, header, rows):
    resp = HttpResponse(content_type="text/csv; charset=utf-8-sig")
    resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    writer = csv.writer(resp)
    writer.writerow(header)
    writer.writerows(rows)
    return resp


@api_view(["GET"])
def dashboard(_request):
    today = date.today()
    sales_today = SalesInvoice.objects.filter(status="posted", created_at__date=today)
    near_expiry_limit = today + timedelta(days=90)
    return Response(
        {
            "products": Product.objects.filter(is_active=True).count(),
            "suppliers": Supplier.objects.filter(is_active=True).count(),
            "customers": Customer.objects.filter(is_active=True).count(),
            "sales_today_count": sales_today.count(),
            "sales_today_total": sum((inv.total for inv in sales_today), start=Decimal(0)),
            "low_stock": sum(
                1 for p in Product.objects.filter(is_active=True) if Batch.available_quantity(p) < p.min_stock
            ),
            "near_expiry_batches": Batch.objects.filter(
                quantity__gt=0, expiry_date__gt=today, expiry_date__lte=near_expiry_limit
            ).count(),
            "expired_batches": Batch.objects.filter(quantity__gt=0, expiry_date__lte=today).count(),
            "sales_outstanding": sum(
                (inv.outstanding for inv in SalesInvoice.objects.filter(status="posted")), start=Decimal(0)
            ),
            "purchases_outstanding": sum(
                (inv.outstanding for inv in PurchaseInvoice.objects.filter(status="posted")), start=Decimal(0)
            ),
        }
    )


@api_view(["GET"])
def cash_reconciliation(request):
    """Daily cash drawer: payments received by method for one date (default today)."""
    day = parse_date(request.query_params.get("date", "")) or date.today()
    incoming = CustomerPayment.objects.filter(paid_at=day)
    outgoing = SupplierPayment.objects.filter(paid_at=day)
    by_method = {}
    for method, _label in CustomerPayment.METHOD_CHOICES:
        by_method[method] = {
            "received": incoming.filter(method=method).aggregate(s=Sum("amount"))["s"] or Decimal(0),
            "paid_out": outgoing.filter(method=method).aggregate(s=Sum("amount"))["s"] or Decimal(0),
        }
    return Response(
        {
            "date": day,
            "by_method": by_method,
            "net": sum((v["received"] - v["paid_out"] for v in by_method.values()), start=Decimal(0)),
        }
    )


@api_view(["GET"])
def customer_balances(_request):
    rows = []
    for customer in Customer.objects.filter(is_active=True).order_by("name"):
        invoices = SalesInvoice.objects.filter(customer=customer, status="posted")
        total = sum((i.total for i in invoices), start=Decimal(0))
        paid = sum((i.paid for i in invoices), start=Decimal(0))
        rows.append({"id": customer.id, "name": customer.name, "total": total, "paid": paid, "outstanding": total - paid})
    return Response(rows)


@api_view(["GET"])
def supplier_balances(_request):
    rows = []
    for supplier in Supplier.objects.filter(is_active=True).order_by("name"):
        invoices = PurchaseInvoice.objects.filter(supplier=supplier, status="posted")
        total = sum((i.total for i in invoices), start=Decimal(0))
        paid = sum((i.paid for i in invoices), start=Decimal(0))
        rows.append({"id": supplier.id, "name": supplier.name, "total": total, "paid": paid, "outstanding": total - paid})
    return Response(rows)


@api_view(["GET"])
def inventory_csv(_request):
    rows = []
    for product in Product.objects.filter(is_active=True).order_by("name"):
        qty = Batch.available_quantity(product)
        rows.append(
            [product.name, product.barcode, product.unit, qty, product.purchase_price, qty * product.purchase_price]
        )
    return _csv_response("inventory.csv", ["Product", "Barcode", "Unit", "Stock", "Purchase price", "Valuation"], rows)


@api_view(["GET"])
def sales_csv(_request):
    rows = [
        [inv.id, inv.created_at.date(), inv.customer.name if inv.customer else "walk-in", inv.total, inv.paid, inv.outstanding]
        for inv in SalesInvoice.objects.filter(status="posted").order_by("-id")
    ]
    return _csv_response("sales.csv", ["Invoice", "Date", "Customer", "Total", "Paid", "Outstanding"], rows)
