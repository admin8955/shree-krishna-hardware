from django.contrib import admin
from .models import Sale, SaleItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):

    list_display = (
        'invoice_number',
        'customer',
        'sale_date',
        'total_amount',
        'paid_amount',
    )

    inlines = [SaleItemInline]
from .models import SalePayment

@admin.register(SalePayment)
class SalePaymentAdmin(admin.ModelAdmin):
    list_display = (
        'sale',
        'amount',
        'payment_method',
        'payment_date',
    )
    list_filter = ('payment_method', 'payment_date')
    search_fields = ('sale__invoice_number', 'reference')