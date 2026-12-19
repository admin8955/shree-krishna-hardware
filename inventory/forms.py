from django import forms
from .models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product

        fields = [
            'name',
            'brand',
            'barcode',
            'category',
            'unit',
            'purchase_price',
            'wholesale_price',
            'retail_price',
            'dealer_price',
            'gst_rate',
            'stock_quantity',
            'minimum_stock',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),

            'brand': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter brand name'
            }),

            'barcode': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter barcode (optional)'
            }),
        }


class ExcelImportForm(forms.Form):

    excel_file = forms.FileField(
        label="Select Excel File"
    )