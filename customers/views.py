from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q

from .models import Customer


def add_customer(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        city = request.POST.get('city', '').strip()

        if name and mobile and city:
            Customer.objects.create(
                name=name,
                mobile=mobile,
                city=city
            )
            return redirect('customer_list')

    return render(request, 'customers/add_customer.html')


def customer_list(request):
    customers = Customer.objects.all().order_by('name')

    search = request.GET.get('search', '').strip()

    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(mobile__icontains=search) |
            Q(city__icontains=search)
        )

    return render(request, 'customers/customer_list.html', {
        'customers': customers,
        'search': search,
    })


def edit_customer(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        city = request.POST.get('city', '').strip()

        if name and mobile and city:
            customer.name = name
            customer.mobile = mobile
            customer.city = city
            customer.save()

            return redirect('customer_list')

    return render(request, 'customers/edit_customer.html', {
        'customer': customer
    })


def delete_customer(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)

    if request.method == 'POST':
        customer.delete()
        return redirect('customer_list')

    return render(request, 'customers/delete_customer.html', {
        'customer': customer
    })
from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from customers.models import Customer
from sales.models import Sale, SalePayment
def customer_statement(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)

    entries = []

    for sale in Sale.objects.filter(customer=customer):
        entries.append({
            'date': sale.sale_date,
            'type': 'Invoice',
            'reference': sale.invoice_number,
            'debit': sale.total_amount,
            'credit': Decimal('0.00'),
        })

        for payment in SalePayment.objects.filter(sale=sale):
            entries.append({
                'date': payment.payment_date,
                'type': 'Payment',
                'reference': payment.reference or sale.invoice_number,
                'debit': Decimal('0.00'),
                'credit': payment.amount,
            })

    entries.sort(key=lambda x: x['date'])

    balance = customer.opening_balance

    for entry in entries:
        balance += entry['debit'] - entry['credit']
        entry['balance'] = balance

    return render(request, 'customers/statement.html', {
        'customer': customer,
        'entries': entries,
        'final_balance': balance,
    })