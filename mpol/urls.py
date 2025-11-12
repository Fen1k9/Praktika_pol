from django.urls import path
from pol import views

urlpatterns = [
    path('', views.partner_list, name='partner_list'),
]