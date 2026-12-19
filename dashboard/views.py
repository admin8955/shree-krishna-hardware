from decimal import Decimal
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from django.shortcuts import render
from django.db.models import Sum
from django.utils import timezone
from django.utils.dateparse import parse_date

from inventory.models import Product
from customers.models import Customer
from suppliers.models import Supplier
from sales.models import Sale
from purchases.models import Purchase


def home(request):

    today = timezone.localdate()
    month_start = today.replace(day=1)

    total_products = Product.objects.count()
    total_customers = Customer.objects.count()
    total_suppliers = Supplier.objects.count()

    total_stock = sum(
        product.stock_quantity
        for product in Product.objects.all()
    )

    low_stock_products = Product.objects.filter(
        stock_quantity__lte=5
    ).order_by('stock_quantity')[:10]

    low_stock_count = Product.objects.filter(
        stock_quantity__lte=5
    ).count()

    today_sales = Sale.objects.filter(
        sale_date=today
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    today_purchases = Purchase.objects.filter(
        purchase_date=today
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    monthly_sales = Sale.objects.filter(
        sale_date__gte=month_start,
        sale_date__lte=today
    ).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    customer_due = sum(
        (
            customer.opening_balance +
            sum(
                sale.total_amount - sale.paid_amount
                for sale in customer.sale_set.all()
            )
        )
        for customer in Customer.objects.all()
    )

    supplier_due = sum(
        (
            supplier.opening_balance +
            sum(
                purchase.total_amount - purchase.paid_amount
                for purchase in supplier.purchases.all()
            )
        )
        for supplier in Supplier.objects.all()
    )

    recent_sales = Sale.objects.select_related(
        'customer'
    ).order_by('-sale_date', '-id')[:8]

    context = {
        'today': today,
        'total_products': total_products,
        'total_customers': total_customers,
        'total_suppliers': total_suppliers,
        'total_stock': total_stock,
        'low_stock_products': low_stock_products,
        'low_stock_count': low_stock_count,
        'today_sales': today_sales,
        'today_purchases': today_purchases,
        'monthly_sales': monthly_sales,
        'customer_due': customer_due,
        'supplier_due': supplier_due,
        'recent_sales': recent_sales,
    }

    return render(request, 'dashboard/home.html', context)


def udhar_dashboard(request):

    customers = Customer.objects.all()
    suppliers = Supplier.objects.all()

    customer_due = Decimal('0.00')
    supplier_due = Decimal('0.00')

    customer_balances = []
    supplier_balances = []

    for customer in customers:

        sales_due = sum(
            (
                sale.total_amount - sale.paid_amount
                for sale in customer.sale_set.all()
            ),
            Decimal('0.00')
        )

        balance = customer.opening_balance + sales_due
        customer_due += balance

        customer_balances.append({
            'customer': customer,
            'balance': balance
        })

    for supplier in suppliers:

        purchases_due = sum(
            (
                purchase.total_amount - purchase.paid_amount
                for purchase in supplier.purchases.all()
            ),
            Decimal('0.00')
        )

        balance = supplier.opening_balance + purchases_due
        supplier_due += balance

        supplier_balances.append({
            'supplier': supplier,
            'balance': balance
        })

    context = {
        'customer_due': customer_due,
        'supplier_due': supplier_due,
        'customer_balances': customer_balances,
        'supplier_balances': supplier_balances,
    }

    return render(request, 'dashboard/udhar.html', context)


def business_reports(request):

    today = timezone.localdate()
    start_date = today.replace(day=1)
    end_date = today

    sales = Sale.objects.filter(
        sale_date__range=[start_date, end_date]
    )

    purchases = Purchase.objects.filter(
        purchase_date__range=[start_date, end_date]
    )

    total_sales = sales.aggregate(
        total=Sum('total_amount')
    )['total'] or Decimal('0.00')

    total_purchases = purchases.aggregate(
        total=Sum('total_amount')
    )['total'] or Decimal('0.00')

    total_received = sales.aggregate(
        total=Sum('paid_amount')
    )['total'] or Decimal('0.00')

    total_paid = purchases.aggregate(
        total=Sum('paid_amount')
    )['total'] or Decimal('0.00')

    customer_due = sum(
        (
            customer.opening_balance +
            sum(
                sale.total_amount - sale.paid_amount
                for sale in customer.sale_set.all()
            )
        )
        for customer in Customer.objects.all()
    )

    supplier_due = sum(
        (
            supplier.opening_balance +
            sum(
                purchase.total_amount - purchase.paid_amount
                for purchase in supplier.purchases.all()
            )
        )
        for supplier in Supplier.objects.all()
    )

    context = {
        'start_date': start_date,
        'end_date': end_date,
        'total_sales': total_sales,
        'total_purchases': total_purchases,
        'total_received': total_received,
        'total_paid': total_paid,
        'customer_due': customer_due,
        'supplier_due': supplier_due,
    }

    return render(request, 'dashboard/reports.html', context)


def gst_reports(request):

    today = timezone.localdate()
    default_start = today.replace(day=1)

    start_date = parse_date(request.GET.get('start_date', '')) or default_start
    end_date = parse_date(request.GET.get('end_date', '')) or today

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    sales = Sale.objects.filter(
        sale_date__range=[start_date, end_date]
    )

    summary = sales.aggregate(
        total_sales=Sum('total_amount'),
        subtotal=Sum('subtotal'),
        discount=Sum('discount'),
        cgst=Sum('cgst_amount'),
        sgst=Sum('sgst_amount'),
        igst=Sum('igst_amount'),
        gst=Sum('gst_amount'),
    )

    context = {
        'start_date': start_date,
        'end_date': end_date,
        'total_invoices': sales.count(),
        'total_sales': summary['total_sales'] or Decimal('0.00'),
        'subtotal': summary['subtotal'] or Decimal('0.00'),
        'discount': summary['discount'] or Decimal('0.00'),
        'taxable_amount': (
            (summary['subtotal'] or Decimal('0.00')) -
            (summary['discount'] or Decimal('0.00'))
        ),
        'cgst': summary['cgst'] or Decimal('0.00'),
        'sgst': summary['sgst'] or Decimal('0.00'),
        'igst': summary['igst'] or Decimal('0.00'),
        'total_gst': summary['gst'] or Decimal('0.00'),
        'sales': sales.select_related('customer').order_by('-sale_date', '-id'),
    }

    return render(request, 'dashboard/gst_reports.html', context)
def export_gst_excel(request):

    today = timezone.localdate()
    default_start = today.replace(day=1)

    start_date = parse_date(request.GET.get('start_date', '')) or default_start
    end_date = parse_date(request.GET.get('end_date', '')) or today

    if start_date > end_date:
        start_date, end_date = end_date, start_date

    sales = Sale.objects.filter(
        sale_date__range=[start_date, end_date]
    ).select_related('customer').order_by('sale_date', 'id')

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "GST Sales Report"

    sheet.merge_cells('A1:K1')
    sheet['A1'] = "SHREE KRISHNA HARDWARE & ELECTRICALS"
    sheet['A1'].font = Font(bold=True, size=16)

    sheet.merge_cells('A2:K2')
    sheet['A2'] = f"GST Sales Report: {start_date} to {end_date}"

    headers = [
        'Invoice Number',
        'Date',
        'Customer',
        'Place of Supply',
        'Subtotal',
        'Discount',
        'Taxable Amount',
        'CGST',
        'SGST',
        'IGST',
        'Total GST',
        'Grand Total',
    ]

    # Add headings
    for column, heading in enumerate(headers, 1):
        cell = sheet.cell(row=4, column=column, value=heading)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="172554",
            end_color="172554",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    # Add invoice records
    for row, sale in enumerate(sales, 5):

        taxable = sale.subtotal - sale.discount

        values = [
            sale.invoice_number,
            sale.sale_date,
            sale.customer.name,
            sale.place_of_supply,
            sale.subtotal,
            sale.discount,
            taxable,
            sale.cgst_amount,
            sale.sgst_amount,
            sale.igst_amount,
            sale.gst_amount,
            sale.total_amount,
        ]

        for column, value in enumerate(values, 1):
            sheet.cell(row=row, column=column, value=value)

    # Column widths
    widths = [20, 15, 25, 20, 15, 15, 18, 15, 15, 15, 15, 18]

    for index, width in enumerate(widths, 1):
        sheet.column_dimensions[
            sheet.cell(row=4, column=index).column_letter
        ].width = width

    # Download response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="GST_Sales_Report.xlsx"'
    )

    workbook.save(response)

    return response