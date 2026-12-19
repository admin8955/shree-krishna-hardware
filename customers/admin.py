from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'mobile',
        'city',
        'customer_type',
        'created_at',
    )

    search_fields = (
        'name',
        'mobile',
        'city',
    )

    list_filter = (
        'city',
        'customer_type',
    )

    ordering = ('name',)