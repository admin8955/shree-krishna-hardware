from decimal import Decimal

from django.shortcuts import render, redirect
from django.db import transaction
from django.db.models import F

from .forms import PurchaseForm, PurchaseItemFormSet
from .models import Purchase


def add_purchase(request):

    if request.method == 'POST':

        form = PurchaseForm(request.POST)

        purchase = Purchase()

        formset = PurchaseItemFormSet(
            request.POST,
            instance=purchase
        )

        if form.is_valid() and formset.is_valid():

            items = formset.save(commit=False)

            if not items:
                return render(request, 'purchases/add_purchase.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Please add at least one product.'
                })

            total = sum(
                (item.quantity * item.purchase_price for item in items),
                Decimal('0.00')
            )

            if form.cleaned_data['paid_amount'] > total:
                return render(request, 'purchases/add_purchase.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Paid amount cannot exceed purchase total.'
                })

            with transaction.atomic():

                purchase = form.save(commit=False)
                purchase.total_amount = total
                purchase.save()

                formset.instance = purchase
                saved_items = formset.save()

                for item in saved_items:
                    from inventory.models import Product

                    Product.objects.filter(
                        pk=item.product_id
                    ).update(
                        stock_quantity=F('stock_quantity') + item.quantity
                    )

            return redirect('purchase_list')

    else:
        form = PurchaseForm()
        formset = PurchaseItemFormSet(instance=Purchase())

    return render(request, 'purchases/add_purchase.html', {
        'form': form,
        'formset': formset,
    })


def purchase_list(request):

    purchases = Purchase.objects.select_related(
        'supplier'
    ).prefetch_related('items').order_by('-id')

    return render(request, 'purchases/purchase_list.html', {
        'purchases': purchases,
    })
from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from decimal import Decimal

from .models import Purchase, PurchasePayment
from .forms import PurchasePaymentForm 
def add_purchase_payment(request, purchase_id):

    purchase = get_object_or_404(Purchase, id=purchase_id)

    if request.method == 'POST':
        form = PurchasePaymentForm(request.POST)

        if form.is_valid():

            amount = form.cleaned_data['amount']

            with transaction.atomic():

                purchase = Purchase.objects.select_for_update().get(
                    id=purchase_id
                )

                due = purchase.total_amount - purchase.paid_amount

                if amount <= Decimal('0.00'):
                    form.add_error(
                        'amount',
                        'Amount must be greater than zero.'
                    )

                elif amount > due:
                    form.add_error(
                        'amount',
                        f'Payment cannot exceed ₹{due}.'
                    )

                else:
                    payment = form.save(commit=False)
                    payment.purchase = purchase
                    payment.save()

                    purchase.paid_amount += amount
                    purchase.save(update_fields=['paid_amount'])

                    messages.success(
                        request,
                        'Supplier payment recorded successfully!'
                    )

                    return redirect('purchase_list')

    else:
        form = PurchasePaymentForm()

    return render(request, 'purchases/add_payment.html', {
        'form': form,
        'purchase': purchase,
        'due_amount': purchase.total_amount - purchase.paid_amount,
    })
from django.db.models import Sum
from .models import PurchasePayment


def supplier_payment_history(request):

    payments = PurchasePayment.objects.select_related(
        'purchase',
        'purchase__supplier'
    ).order_by('-payment_date', '-id')

    total_paid = payments.aggregate(
        total=Sum('amount')
    )['total'] or 0

    return render(request, 'purchases/payment_history.html', {
        'payments': payments,
        'total_paid': total_paid,
    })