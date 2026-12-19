from django.urls import path
from . import views

urlpatterns = [path(
    'payment/<int:purchase_id>/',
    views.add_purchase_payment,
    name='add_purchase_payment'
),path(
    'payment-history/',
    views.supplier_payment_history,
    name='supplier_payment_history'
),
    path('add/', views.add_purchase, name='add_purchase'),
    path('list/', views.purchase_list, name='purchase_list'),
]