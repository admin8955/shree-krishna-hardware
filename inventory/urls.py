from django.urls import path
from . import views

urlpatterns = [
    path('add-product/', views.add_product, name='add_product'),
    path('products/', views.product_list, name='product_list'),
    path('edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:product_id>/', views.delete_product, name='delete_product'),

    path('export-excel/', views.export_products_excel, name='export_products_excel'),

    path('import-template/', views.download_import_template, name='download_import_template'),
    path('import-excel/', views.import_products_excel, name='import_products_excel'),
]