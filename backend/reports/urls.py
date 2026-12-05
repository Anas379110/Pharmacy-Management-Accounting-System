from django.urls import path

from . import views

urlpatterns = [
    path("reports/dashboard", views.dashboard),
    path("reports/cash-reconciliation", views.cash_reconciliation),
    path("reports/customer-balances", views.customer_balances),
    path("reports/supplier-balances", views.supplier_balances),
    path("reports/inventory.csv", views.inventory_csv),
    path("reports/sales.csv", views.sales_csv),
]
