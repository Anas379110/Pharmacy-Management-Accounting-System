from rest_framework.routers import DefaultRouter

from .views import PurchaseInvoiceViewSet, SupplierPaymentViewSet

router = DefaultRouter()
router.register("purchase-invoices", PurchaseInvoiceViewSet, basename="purchase-invoice")
router.register("supplier-payments", SupplierPaymentViewSet, basename="supplier-payment")

urlpatterns = router.urls
