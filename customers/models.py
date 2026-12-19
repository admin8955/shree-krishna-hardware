from django.db import models


class Customer(models.Model):

    CUSTOMER_TYPES = [
        ('Retail', 'Retail'),
        ('Wholesale', 'Wholesale'),
        ('Dealer', 'Dealer'),
    ]

    # Required details
    name = models.CharField(max_length=200)

    mobile = models.CharField(max_length=15)

    city = models.CharField(max_length=100)

    # Optional details
    email = models.EmailField(blank=True)

    address = models.TextField(blank=True)

    state = models.CharField(max_length=100, blank=True)

    pincode = models.CharField(max_length=10, blank=True)

    gstin = models.CharField(max_length=15, blank=True)

    customer_type = models.CharField(
        max_length=20,
        choices=CUSTOMER_TYPES,
        default='Retail'
    )

    opening_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.mobile})"