from django.contrib import admin

from .models import PurchaseInvoice, PurchaseItem, SupplierPayment

admin.site.register(PurchaseInvoice)
admin.site.register(PurchaseItem)
admin.site.register(SupplierPayment)
