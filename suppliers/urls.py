from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_supplier, name='add_supplier'),
    path('list/', views.supplier_list, name='supplier_list'),
    path('edit/<int:supplier_id>/', views.edit_supplier, name='edit_supplier'),
    path('delete/<int:supplier_id>/', views.delete_supplier, name='delete_supplier'),
]