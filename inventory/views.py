from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.db import transaction
from django.http import HttpResponse

from openpyxl import Workbook, load_workbook

from .models import Product, Category
from .forms import ProductForm, ExcelImportForm


# ==========================================
# ADD PRODUCT
# ==========================================

def add_product(request):

    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('product_list')

    else:
        form = ProductForm()

    return render(request, 'inventory/add_product.html', {
        'form': form
    })


# ==========================================
# PRODUCT LIST AND SEARCH
# ==========================================

def product_list(request):

    products = Product.objects.all().order_by('name')

    search = request.GET.get('search', '')

    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(brand__icontains=search) |
            Q(sku__icontains=search) |
            Q(barcode__icontains=search)
        )

    return render(request, 'inventory/product_list.html', {
        'products': products,
        'search': search
    })


# ==========================================
# EDIT PRODUCT
# ==========================================

def edit_product(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('product_list')

    else:
        form = ProductForm(instance=product)

    return render(request, 'inventory/edit_product.html', {
        'form': form,
        'product': product
    })


# ==========================================
# DELETE PRODUCT
# ==========================================

def delete_product(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('product_list')

    return render(request, 'inventory/delete_product.html', {
        'product': product
    })


# ==========================================
# EXPORT PRODUCTS TO EXCEL
# ==========================================

def export_products_excel(request):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Products'

    headers = [
        'SKU',
        'Product Name',
        'Brand',
        'Category',
        'Unit',
        'Purchase Price',
        'Wholesale Price',
        'Retail Price',
        'Dealer Price',
        'GST Rate',
        'Stock Quantity',
        'Minimum Stock'
    ]

    sheet.append(headers)

    products = Product.objects.select_related('category').all()

    for product in products:
        sheet.append([
            product.sku,
            product.name,
            product.brand,
            product.category.name,
            product.unit,
            float(product.purchase_price),
            float(product.wholesale_price),
            float(product.retail_price),
            float(product.dealer_price),
            float(product.gst_rate),
            product.stock_quantity,
            product.minimum_stock
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="products.xlsx"'
    )

    workbook.save(response)

    return response


# ==========================================
# DOWNLOAD EXCEL IMPORT TEMPLATE
# ==========================================

def download_import_template(request):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Products'

    headers = [
        'SKU',
        'Product Name',
        'Brand',
        'Category',
        'Unit',
        'Purchase Price',
        'Wholesale Price',
        'Retail Price',
        'Dealer Price',
        'GST Rate',
        'Stock Quantity',
        'Minimum Stock'
    ]

    sheet.append(headers)

    # Sample row
    sheet.append([
        '',
        'Example Product',
        'Example Brand',
        'Hardware',
        'Piece',
        100,
        120,
        150,
        130,
        18,
        50,
        5
    ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="product_import_template.xlsx"'
    )

    workbook.save(response)

    return response


# ==========================================
# IMPORT PRODUCTS FROM EXCEL
# ==========================================

def import_products_excel(request):

    if request.method == 'POST':

        form = ExcelImportForm(request.POST, request.FILES)

        if form.is_valid():

            excel_file = request.FILES['excel_file']

            if not excel_file.name.lower().endswith('.xlsx'):
                messages.error(request, 'Please upload an .xlsx Excel file.')

                return redirect('import_products_excel')

            try:
                workbook = load_workbook(
                    excel_file,
                    data_only=True
                )

                sheet = workbook.active

                expected_headers = [
                    'SKU',
                    'Product Name',
                    'Brand',
                    'Category',
                    'Unit',
                    'Purchase Price',
                    'Wholesale Price',
                    'Retail Price',
                    'Dealer Price',
                    'GST Rate',
                    'Stock Quantity',
                    'Minimum Stock'
                ]

                actual_headers = [
                    cell.value for cell in sheet[1][:12]
                ]

                if actual_headers != expected_headers:
                    messages.error(
                        request,
                        'Excel columns do not match the import template. '
                        'Please download and use the correct template.'
                    )

                    return redirect('import_products_excel')

                imported_count = 0

                with transaction.atomic():

                    for row_number, row in enumerate(
                        sheet.iter_rows(min_row=2, values_only=True),
                        start=2
                    ):

                        if not any(value is not None for value in row):
                            continue

                        if len(row) < 12:
                            raise ValueError(
                                f'Row {row_number}: Missing columns.'
                            )

                        (
                            sku,
                            name,
                            brand,
                            category_name,
                            unit,
                            purchase_price,
                            wholesale_price,
                            retail_price,
                            dealer_price,
                            gst_rate,
                            stock_quantity,
                            minimum_stock
                        ) = row[:12]

                        if not name or not category_name:
                            raise ValueError(
                                f'Row {row_number}: Product name and '
                                'category are required.'
                            )

                        name = str(name).strip()
                        category_name = str(category_name).strip()

                        if sku:
                            sku = str(sku).strip()

                            if Product.objects.filter(sku=sku).exists():
                                raise ValueError(
                                    f'Row {row_number}: SKU {sku} '
                                    'already exists.'
                                )
                        else:
                            sku = None

                        category, created = Category.objects.get_or_create(
                            name=category_name
                        )

                        Product.objects.create(
                            sku=sku,
                            name=name,
                            brand=str(brand or '').strip(),
                            category=category,
                            unit=str(unit or 'Piece').strip(),
                            purchase_price=purchase_price or 0,
                            wholesale_price=wholesale_price or 0,
                            retail_price=retail_price or 0,
                            dealer_price=dealer_price or 0,
                            gst_rate=gst_rate or 0,
                            stock_quantity=stock_quantity or 0,
                            minimum_stock=minimum_stock or 5
                        )

                        imported_count += 1

                messages.success(
                    request,
                    f'{imported_count} products imported successfully!'
                )

                return redirect('product_list')

            except Exception as error:

                messages.error(
                    request,
                    f'Excel import failed: {error}'
                )

                return redirect('import_products_excel')

    else:
        form = ExcelImportForm()

    return render(
        request,
        'inventory/import_products.html',
        {'form': form}
    )