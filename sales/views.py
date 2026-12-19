from io import BytesIO
from decimal import Decimal, ROUND_HALF_UP

from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.db import transaction
from django.db.models import F, Sum

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from inventory.models import Product
from .models import Sale, SalePayment
from .forms import SaleForm, SaleItemFormSet, SalePaymentForm


SHOP_STATE = "Rajasthan"
PAISE = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(PAISE, rounding=ROUND_HALF_UP)


def add_sale(request):

    if request.method == 'POST':
        form = SaleForm(request.POST)
        sale = Sale()
        formset = SaleItemFormSet(request.POST, instance=sale)

        if form.is_valid() and formset.is_valid():

            items = formset.save(commit=False)

            if not items:
                return render(request, 'sales/add_sale.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Please add at least one product.'
                })

            subtotal = sum(
                (item.quantity * item.selling_price for item in items),
                Decimal('0.00')
            )

            discount = form.cleaned_data['discount']
            paid_amount = form.cleaned_data['paid_amount']

            if discount < 0 or discount > subtotal:
                return render(request, 'sales/add_sale.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Discount cannot exceed subtotal.'
                })

            customer = form.cleaned_data['customer']
            customer_state = (customer.state or '').strip()

            if not customer_state:
                return render(request, 'sales/add_sale.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Please enter the customer state.'
                })

            allowed_rates = {
                Decimal('0'),
                Decimal('5'),
                Decimal('12'),
                Decimal('18'),
                Decimal('28'),
            }

            if any(item.gst_rate not in allowed_rates for item in items):
                return render(request, 'sales/add_sale.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Use GST rates 0%, 5%, 12%, 18%, or 28%.'
                })

            total_gst = Decimal('0.00')

            for item in items:
                line_subtotal = item.quantity * item.selling_price

                if subtotal:
                    line_discount = discount * line_subtotal / subtotal
                else:
                    line_discount = Decimal('0.00')

                taxable_line = line_subtotal - line_discount

                total_gst += money(
                    taxable_line * item.gst_rate / Decimal('100')
                )

            total_gst = money(total_gst)

            is_local = customer_state.casefold() == SHOP_STATE.casefold()

            if is_local:
                cgst_amount = money(total_gst / Decimal('2'))
                sgst_amount = total_gst - cgst_amount
                igst_amount = Decimal('0.00')
            else:
                cgst_amount = Decimal('0.00')
                sgst_amount = Decimal('0.00')
                igst_amount = total_gst

            taxable_total = subtotal - discount
            total = money(taxable_total + total_gst)

            if paid_amount < 0 or paid_amount > total:
                return render(request, 'sales/add_sale.html', {
                    'form': form,
                    'formset': formset,
                    'error': 'Invalid paid amount.'
                })

            try:
                with transaction.atomic():

                    for item in items:
                        updated = Product.objects.filter(
                            pk=item.product_id,
                            stock_quantity__gte=item.quantity
                        ).update(
                            stock_quantity=F('stock_quantity') - item.quantity
                        )

                        if updated == 0:
                            raise ValueError(
                                f'Insufficient stock for {item.product.name}.'
                            )

                    sale = form.save(commit=False)

                    sale.subtotal = subtotal
                    sale.discount = discount
                    sale.gst_amount = total_gst
                    sale.cgst_amount = cgst_amount
                    sale.sgst_amount = sgst_amount
                    sale.igst_amount = igst_amount
                    sale.place_of_supply = customer_state
                    sale.total_amount = total

                    sale.save()

                    formset.instance = sale
                    formset.save()

            except ValueError as error:
                return render(request, 'sales/add_sale.html', {
                    'form': form,
                    'formset': formset,
                    'error': str(error)
                })

            return redirect('sale_list')

    else:
        form = SaleForm()
        formset = SaleItemFormSet(instance=Sale())

    return render(request, 'sales/add_sale.html', {
        'form': form,
        'formset': formset,
    })


def sale_list(request):

    sales = Sale.objects.select_related(
        'customer'
    ).prefetch_related('items').order_by('-id')

    return render(request, 'sales/sale_list.html', {
        'sales': sales,
    })


def add_sale_payment(request, sale_id):

    sale = get_object_or_404(Sale, id=sale_id)

    if request.method == 'POST':
        form = SalePaymentForm(request.POST)

        if form.is_valid():
            amount = form.cleaned_data['amount']

            with transaction.atomic():
                sale = Sale.objects.select_for_update().get(id=sale_id)
                due = sale.total_amount - sale.paid_amount

                if amount <= Decimal('0.00'):
                    form.add_error('amount', 'Amount must be greater than zero.')

                elif amount > due:
                    form.add_error(
                        'amount',
                        f'Payment cannot exceed due amount ₹{due}.'
                    )

                else:
                    payment = form.save(commit=False)
                    payment.sale = sale
                    payment.save()

                    sale.paid_amount += amount
                    sale.save(update_fields=['paid_amount'])

                    messages.success(
                        request,
                        'Payment recorded successfully!'
                    )

                    return redirect('sale_list')

    else:
        form = SalePaymentForm()

    return render(request, 'sales/add_payment.html', {
        'form': form,
        'sale': sale,
        'due_amount': sale.total_amount - sale.paid_amount,
    })


def payment_history(request):

    payments = SalePayment.objects.select_related(
        'sale',
        'sale__customer'
    ).order_by('-payment_date', '-id')

    total_collected = payments.aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0.00')

    return render(request, 'sales/payment_history.html', {
        'payments': payments,
        'total_collected': total_collected,
    })


def download_invoice_pdf(request, sale_id):

    sale = get_object_or_404(
        Sale.objects.select_related('customer').prefetch_related(
            'items__product'
        ),
        id=sale_id
    )

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(
        "<b>SHREE KRISHNA HARDWARE &amp; ELECTRICALS</b>",
        styles['Title']
    ))

    elements.append(Spacer(1, 8))

    elements.append(Paragraph(
        "<b>INVOICE</b>",
        styles['Heading2']
    ))

    elements.append(Paragraph(
        f"Invoice Number: {sale.invoice_number}",
        styles['Normal']
    ))

    elements.append(Paragraph(
        f"Date: {sale.sale_date}",
        styles['Normal']
    ))

    elements.append(Paragraph(
        f"Place of Supply: {sale.place_of_supply or '-'}",
        styles['Normal']
    ))

    elements.append(Spacer(1, 12))

    elements.append(Paragraph(
        f"<b>Customer:</b> {sale.customer.name}",
        styles['Normal']
    ))

    elements.append(Paragraph(
        f"<b>Mobile:</b> {sale.customer.mobile}",
        styles['Normal']
    ))

    elements.append(Paragraph(
        f"<b>Address:</b> {sale.customer.address or '-'}",
        styles['Normal']
    ))

    elements.append(Spacer(1, 15))

    data = [[
        'Product',
        'Qty',
        'Rate',
        'Taxable',
        'GST %',
        'GST Amt',
        'Total'
    ]]

    for item in sale.items.all():

        line_subtotal = item.quantity * item.selling_price

        if sale.subtotal:
            line_discount = (
                sale.discount * line_subtotal / sale.subtotal
            )
        else:
            line_discount = Decimal('0.00')

        taxable_amount = money(line_subtotal - line_discount)

        gst_amount = money(
            taxable_amount * item.gst_rate / Decimal('100')
        )

        line_total = taxable_amount + gst_amount

        data.append([
            item.product.name,
            str(item.quantity),
            f"{item.selling_price:.2f}",
            f"{taxable_amount:.2f}",
            f"{item.gst_rate}%",
            f"{gst_amount:.2f}",
            f"{line_total:.2f}",
        ])

    table = Table(
        data,
        colWidths=[
            42*mm,
            14*mm,
            23*mm,
            26*mm,
            16*mm,
            25*mm,
            26*mm
        ],
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#172554')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    summary = [
        ['Subtotal', f"Rs. {sale.subtotal}"],
        ['Discount', f"Rs. {sale.discount}"],
        ['Taxable Amount', f"Rs. {sale.subtotal - sale.discount}"],
        ['CGST', f"Rs. {sale.cgst_amount}"],
        ['SGST', f"Rs. {sale.sgst_amount}"],
        ['IGST', f"Rs. {sale.igst_amount}"],
        ['Total GST', f"Rs. {sale.gst_amount}"],
        ['Grand Total', f"Rs. {sale.total_amount}"],
        ['Paid Amount', f"Rs. {sale.paid_amount}"],
        ['Balance Due', f"Rs. {sale.due_amount}"],
    ]

    summary_table = Table(
        summary,
        colWidths=[120*mm, 60*mm]
    )

    summary_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('BACKGROUND', (0, 7), (-1, 7), colors.lightgrey),
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 25))

    elements.append(Paragraph(
        "<b>Thank you for shopping with us!</b>",
        styles['Normal']
    ))

    doc.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(
        pdf,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="Invoice-{sale.invoice_number}.pdf"'
    )

    return response