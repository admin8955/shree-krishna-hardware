from django import forms
from django.forms import inlineformset_factory

from .models import Sale, SaleItem


class SaleForm(forms.ModelForm):

    class Meta:
        model = Sale

        fields = [
            'customer',
            'invoice_number',
            'sale_date',
            'price_type',
            'payment_method',
            'discount',
            'paid_amount',
        ]

        widgets = {
            'sale_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }


SaleItemFormSet = inlineformset_factory(
    Sale,
    SaleItem,
    fields=[
        'product',
        'quantity',
        'selling_price',
        'gst_rate',
    ],
    extra=3,
    can_delete=False
)
from .models import SalePayment


class SalePaymentForm(forms.ModelForm):

    class Meta:
        model = SalePayment

        fields = [
            'amount',
            'payment_method',
            'reference',
            'notes',
        ]

        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter payment amount',
                'min': '0.01',
                'step': '0.01',
            }),

            'payment_method': forms.Select(attrs={
                'class': 'form-control',
            }),

            'reference': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Transaction ID (optional)',
            }),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Payment notes',
            }),
        }