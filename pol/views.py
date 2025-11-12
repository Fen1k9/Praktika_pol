from django.shortcuts import render
from .models import Partner, ProductSale
from django.db.models import Sum


def partner_list(request):
    """Главная страница - список партнеров"""
    partners = Partner.objects.all()

    partners_data = []
    for partner in partners:
        # Расчет общего количества продаж
        total_sales = ProductSale.objects.filter(partner=partner).aggregate(
            total=Sum('quantity')
        )['total'] or 0

        # Расчет скидки
        if total_sales >= 300000:
            discount = 15
        elif total_sales >= 50000:
            discount = 10
        elif total_sales >= 10000:
            discount = 5
        else:
            discount = 0

        partners_data.append({
            'partner': partner,
            'discount': discount,
            'total_sales': total_sales
        })

    return render(request, 'partner_list.html', {
        'partners_data': partners_data
    })