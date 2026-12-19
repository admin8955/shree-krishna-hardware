from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from .models import Supplier


def add_supplier(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        city = request.POST.get('city', '').strip()
        gstin = request.POST.get('gstin', '').strip()
        address = request.POST.get('address', '').strip()

        if name and mobile and city:
            Supplier.objects.create(
                name=name,
                mobile=mobile,
                city=city,
                gstin=gstin,
                address=address
            )
            return redirect('supplier_list')

    return render(request, 'suppliers/add_supplier.html')


def supplier_list(request):
    suppliers = Supplier.objects.all().order_by('name')
    search = request.GET.get('search', '').strip()

    if search:
        suppliers = suppliers.filter(
            Q(name__icontains=search) |
            Q(mobile__icontains=search) |
            Q(city__icontains=search) |
            Q(gstin__icontains=search)
        )

    return render(request, 'suppliers/supplier_list.html', {
        'suppliers': suppliers,
        'search': search,
    })


def edit_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        city = request.POST.get('city', '').strip()

        if name and mobile and city:
            supplier.name = name
            supplier.mobile = mobile
            supplier.city = city
            supplier.gstin = request.POST.get('gstin', '').strip()
            supplier.address = request.POST.get('address', '').strip()
            supplier.save()

            return redirect('supplier_list')

    return render(request, 'suppliers/edit_supplier.html', {
        'supplier': supplier
    })


def delete_supplier(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)

    if request.method == 'POST':
        supplier.delete()
        return redirect('supplier_list')

    return render(request, 'suppliers/delete_supplier.html', {
        'supplier': supplier
    })
from decimal import Decimal
from suppliers.models import Supplier
from purchases.models import Purchase, PurchasePayment
def supplier_statement(request, supplier_id):
    supplier = get_object_or_404(Supplier, id=supplier_id)

    entries = []

    for purchase in Purchase.objects.filter(supplier=supplier):
        entries.append({
            'date': purchase.purchase_date,
            'type': 'Purchase',
            'reference': purchase.invoice_number,
            'debit': Decimal('0.00'),
            'credit': purchase.total_amount,
        })

        for payment in PurchasePayment.objects.filter(purchase=purchase):
            entries.append({
                'date': payment.payment_date,
                'type': 'Payment',
                'reference': payment.reference or purchase.invoice_number,
                'debit': payment.amount,
                'credit': Decimal('0.00'),
            })

    entries.sort(key=lambda x: x['date'])

    balance = supplier.opening_balance

    for entry in entries:
        balance += entry['credit'] - entry['debit']
        entry['balance'] = balance

    return render(request, 'suppliers/statement.html', {
        'supplier': supplier,
        'entries': entries,
        'final_balance': balance,
    })