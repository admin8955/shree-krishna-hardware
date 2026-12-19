from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Product(models.Model):

    UNIT_CHOICES = [
        ('Piece', 'Piece'),
        ('Box', 'Box'),
        ('Packet', 'Packet'),
        ('Metre', 'Metre'),
        ('Kg', 'Kilogram'),
        ('Litre', 'Litre'),
        ('Set', 'Set'),
    ]

    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=50, unique=True, blank=True, null=True)
    barcode = models.CharField(max_length=100, blank=True)
    brand = models.CharField(max_length=100, blank=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products'
    )

    unit = models.CharField(
        max_length=20,
        choices=UNIT_CHOICES,
        default='Piece'
    )

    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    wholesale_price = models.DecimalField(max_digits=10, decimal_places=2)
    retail_price = models.DecimalField(max_digits=10, decimal_places=2)
    dealer_price = models.DecimalField(max_digits=10, decimal_places=2)

    gst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    stock_quantity = models.PositiveIntegerField(default=0)
    minimum_stock = models.PositiveIntegerField(default=5)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.sku:
            super().save(*args, **kwargs)
            self.sku = f"SKU-{self.pk:05d}"
            super().save(update_fields=['sku'])
            return

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name