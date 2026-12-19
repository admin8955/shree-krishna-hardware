from django.contrib import admin
from .models import Supplier


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'mobile',
        'city',
        'gstin',
        'opening_balance',
        'created_at',
    )

    search_fields = (
        'name',
        'mobile',
        'city',
        'gstin',
    )

    list_filter = ('city',)
    ordering = ('name',)