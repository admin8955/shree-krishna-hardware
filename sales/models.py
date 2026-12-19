from django.db import models
from django.utils import timezone

from customers.models import Customer
from inventory.models import Product


class Sale(models.Model):

    PAYMENT_CHOICES = [
        ('Cash', 'Cash'),
        ('UPI', 'UPI'),
        ('Google Pay', 'Google Pay'),
        ('PhonePe', 'PhonePe'),
        ('Paytm', 'Paytm'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Card', 'Card'),
        ('Credit', 'Credit'),
        ('Partial', 'Partial Payment'),
    ]

    PRICE_CHOICES = [
        ('retail', 'Retail'),
        ('wholesale', 'Wholesale'),
        ('dealer', 'Dealer'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    invoice_number = models.CharField(max_length=100, unique=True)
    sale_date = models.DateField(default=timezone.localdate)

    price_type = models.CharField(
        max_length=20, choices=PRICE_CHOICES, default='retail'
    )

    payment_method = models.CharField(
        max_length=30, choices=PAYMENT_CHOICES, default='Cash'
    )

    place_of_supply = models.CharField(max_length=100, blank=True)

    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    igst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def due_amount(self):
        return self.total_amount - self.paid_amount

    def __str__(self):
        return self.invoice_number


class SaleItem(models.Model):

    sale = models.ForeignKey(
        Sale, on_delete=models.CASCADE, related_name='items'
    )

    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)

    gst_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=0
    )

    @property
    def subtotal(self):
        return self.quantity * self.selling_price

    @property
    def gst_amount(self):
        return self.subtotal * self.gst_rate / 100

    @property
    def total(self):
        return self.subtotal + self.gst_amount


class SalePayment(models.Model):

    PAYMENT_METHODS = [
        ('Cash', 'Cash'),
        ('UPI', 'UPI'),
        ('Google Pay', 'Google Pay'),
        ('PhonePe', 'PhonePe'),
        ('Paytm', 'Paytm'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Card', 'Card'),
    ]

    sale = models.ForeignKey(
        Sale, on_delete=models.PROTECT, related_name='payments'
    )

    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(
        max_length=30, choices=PAYMENT_METHODS, default='Cash'
    )

    payment_date = models.DateField(auto_now_add=True)
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.sale.invoice_number} - ₹{self.amount}"