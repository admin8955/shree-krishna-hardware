from django.urls import path
from . import views

urlpatterns = [path(
    'gst-reports/export/',
    views.export_gst_excel,
    name='export_gst_excel'
),path('udhar/', views.udhar_dashboard, name='udhar_dashboard'),
    path('reports/', views.business_reports, name='business_reports'),path('', views.home, name='home'),path('gst-reports/', views.gst_reports, name='gst_reports'),
]