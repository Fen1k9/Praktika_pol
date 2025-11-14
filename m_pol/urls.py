from django.urls import path
from pol import views

urlpatterns = [
    path('', views.partner_list, name='partner_list'),
    path('partner/add/', views.partner_edit, name='partner_add'),
    path('partner/edit/<int:partner_id>/', views.partner_edit, name='partner_edit'),
    path('partner/sales-history/<int:partner_id>/', views.sales_history, name='sales_history'),
    path('calculate-material/', views.calculate_material, name='calculate_material'),
]