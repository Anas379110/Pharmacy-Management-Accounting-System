from django.contrib import admin

from .models import CustomerPayment, SalesInvoice, SalesItem

admin.site.register(SalesInvoice)
admin.site.register(SalesItem)
admin.site.register(CustomerPayment)
