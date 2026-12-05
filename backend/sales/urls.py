from rest_framework.routers import DefaultRouter

from .views import CustomerPaymentViewSet, SalesInvoiceViewSet

router = DefaultRouter()
router.register("sales-invoices", SalesInvoiceViewSet, basename="sales-invoice")
router.register("customer-payments", CustomerPaymentViewSet, basename="customer-payment")

urlpatterns = router.urls
