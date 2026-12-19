from django.db import models


class Supplier(models.Model):

    name = models.CharField(max_length=200)
    mobile = models.CharField(max_length=15)
    city = models.CharField(max_length=100)

    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    gstin = models.CharField(max_length=15, blank=True)

    opening_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.mobile})"