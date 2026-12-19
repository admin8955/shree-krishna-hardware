from django.db import models
from django.utils import timezone

from suppliers.models import Supplier
from inventory.models import Product


class Purchase(models.Model):

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.PROTECT,
        related_name='purchases'
    )

    invoice_number = models.CharField(max_length=100)

    purchase_date = models.DateField(
        default=timezone.localdate
    )

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    paid_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def due_amount(self):
        return self.total_amount - self.paid_amount

    def __str__(self):
        return self.invoice_number


class PurchaseItem(models.Model):

    purchase = models.ForeignKey(
        Purchase,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT
    )

    quantity = models.PositiveIntegerField()

    purchase_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    @property
    def subtotal(self):
        return self.quantity * self.purchase_price

    def __str__(self):
        return self.product.name


class PurchasePayment(models.Model):

    PAYMENT_METHODS = [
        ('Cash', 'Cash'),
        ('UPI', 'UPI'),
        ('Google Pay', 'Google Pay'),
        ('PhonePe', 'PhonePe'),
        ('Paytm', 'Paytm'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Card', 'Card'),
    ]

    purchase = models.ForeignKey(
        Purchase,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=30,
        choices=PAYMENT_METHODS,
        default='Cash'
    )

    payment_date = models.DateField(auto_now_add=True)

    reference = models.CharField(
        max_length=100,
        blank=True
    )

    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.purchase.invoice_number} - ₹{self.amount}"