from django.contrib import admin
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'sku',
        'brand',
        'category',
        'purchase_price',
        'retail_price',
        'stock_quantity',
        'unit',
    )

    list_filter = ('category', 'brand', 'unit')
    search_fields = ('name', 'brand', 'sku', 'barcode')

    ordering = ('name',)