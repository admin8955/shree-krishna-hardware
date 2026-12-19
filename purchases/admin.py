from .models import PurchasePayment 
from django.contrib import admin
from .models import Purchase, PurchaseItem


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 0


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):

    list_display = (
        'invoice_number',
        'supplier',
        'purchase_date',
        'total_amount',
        'paid_amount',
    )

    inlines = [PurchaseItemInline] 
@admin.register(PurchasePayment)
class PurchasePaymentAdmin(admin.ModelAdmin):

    list_display = (
        'purchase',
        'amount',
        'payment_method',
        'payment_date',
    )

    list_filter = ('payment_method', 'payment_date')

    search_fields = (
        'purchase__invoice_number',
        'reference',
    )