"""Deterministic sample data: suppliers, customers, products, batches, invoices, payments."""
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand

from catalog.models import Customer, Product, Supplier
from purchases.models import PurchaseInvoice
from sales.models import CustomerPayment, SalesInvoice


class Command(BaseCommand):
    help = "Seed deterministic sample data for the pharmacy system."

    def handle(self, *args, **options):
        if Supplier.objects.exists():
            self.stdout.write("Data already seeded; skipping.")
            return

        today = date.today()
        suppliers = [
            Supplier.objects.create(name="Damascus Pharma Distributors", phone="011-223344", company="DPD"),
            Supplier.objects.create(name="MedLine Trading", phone="011-556677", company="MedLine"),
        ]
        customers = [
            Customer.objects.create(name="Al-Shifa Clinic", phone="0944-112233"),
            Customer.objects.create(name="Nour Pharmacy (partner)", phone="0955-667788"),
        ]
        products = [
            Product.objects.create(name="Paracetamol 500mg", barcode="6221001", unit="box", sale_price="15.00", purchase_price="9.50", min_stock=10),
            Product.objects.create(name="Amoxicillin 250mg", barcode="6221002", unit="box", sale_price="42.00", purchase_price="28.00", min_stock=5),
            Product.objects.create(name="Ibuprofen 400mg", barcode="6221003", unit="box", sale_price="18.50", purchase_price="11.00", min_stock=8),
            Product.objects.create(name="Cetirizine 10mg", barcode="6221004", unit="box", sale_price="12.00", purchase_price="7.25", min_stock=6),
            Product.objects.create(name="Omeprazole 20mg", barcode="6221005", unit="box", sale_price="33.00", purchase_price="21.00", min_stock=5),
            Product.objects.create(name="Insulin Glargine 100IU", barcode="6221006", unit="pen", sale_price="145.00", purchase_price="110.00", min_stock=3),
            Product.objects.create(name="Vitamin D3 1000IU", barcode="6221007", unit="bottle", sale_price="25.00", purchase_price="14.00", min_stock=6),
        ]

        pi1 = PurchaseInvoice.objects.create(supplier=suppliers[0])
        for p, qty, bn, exp in [
            (products[0], 60, "PAR-2401", today + timedelta(days=400)),
            (products[1], 25, "AMX-2401", today + timedelta(days=300)),
            (products[2], 40, "IBU-2401", today + timedelta(days=45)),
            (products[3], 20, "CET-2401", today + timedelta(days=700)),
            (products[6], 18, "VTD-2401", today + timedelta(days=500)),
        ]:
            pi1.items.create(product=p, quantity=qty, batch_number=bn, expiry_date=exp, unit_cost=p.purchase_price)
        pi1.post()

        pi2 = PurchaseInvoice.objects.create(supplier=suppliers[1])
        for p, qty, bn, exp in [
            (products[4], 12, "OMP-2402", today + timedelta(days=250)),
            (products[5], 6, "INS-2402", today + timedelta(days=180)),
        ]:
            pi2.items.create(product=p, quantity=qty, batch_number=bn, expiry_date=exp, unit_cost=p.purchase_price)
        pi2.post()
        pi2.payments.create(amount=Decimal("300.00"), method="transfer")

        si1 = SalesInvoice.objects.create(customer=customers[0])
        si1.items.create(product=products[0], quantity=10, unit_price=products[0].sale_price)
        si1.items.create(product=products[3], quantity=5, unit_price=products[3].sale_price)
        si1.post()
        CustomerPayment.objects.create(invoice=si1, amount=Decimal("100.00"), method="cash")

        si2 = SalesInvoice.objects.create(customer=None)
        si2.items.create(product=products[2], quantity=3, unit_price=products[2].sale_price)
        si2.items.create(product=products[6], quantity=2, unit_price=products[6].sale_price)
        si2.post()
        CustomerPayment.objects.create(invoice=si2, amount=si2.total, method="card")

        self.stdout.write("Seeded pharmacy sample data.")
