from django.urls import path
from . import views

urlpatterns = [path(
    'payment/<int:sale_id>/',
    views.add_sale_payment,
    name='add_sale_payment'
),path(
    'payment-history/',
    views.payment_history,
    name='payment_history'
),path(
    'invoice-pdf/<int:sale_id>/',
    views.download_invoice_pdf,
    name='download_invoice_pdf'
),
    path('add/', views.add_sale, name='add_sale'),
    path('list/', views.sale_list, name='sale_list'),
]