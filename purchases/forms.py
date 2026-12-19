from django import forms
from django.forms import inlineformset_factory

from .models import Purchase, PurchaseItem


class PurchaseForm(forms.ModelForm):

    class Meta:
        model = Purchase

        fields = [
            'supplier',
            'invoice_number',
            'purchase_date',
            'paid_amount',
        ]

        widgets = {
            'purchase_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }


PurchaseItemFormSet = inlineformset_factory(
    Purchase,
    PurchaseItem,
    fields=[
        'product',
        'quantity',
        'purchase_price',
    ],
    extra=3,
    can_delete=False
)
from .models import PurchasePayment


class PurchasePaymentForm(forms.ModelForm):

    class Meta:
        model = PurchasePayment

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