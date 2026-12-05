from django.contrib import admin

from .models import Customer, Product, Supplier

admin.site.register(Supplier)
admin.site.register(Customer)
admin.site.register(Product)
