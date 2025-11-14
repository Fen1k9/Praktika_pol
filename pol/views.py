from django.shortcuts import render, get_object_or_404, redirect
from django.db import models
from django.contrib import messages
from .models import Partner, ProductSale, Address, Street, Locality, Region
from .forms import MaterialCalculationForm

def partner_list(request):
    """Главная страница - список партнеров"""
    partners = Partner.objects.all()

    partners_data = []
    for partner in partners:
        # Используется объединение БД для подсчета суммы продаж (оптимизация)
        total_sales = ProductSale.objects.filter(partner=partner).aggregate(
            total=models.Sum('quantity')
        )['total'] or 0

        # Последовательность скидок в зависимости от объема продаж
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


def partner_edit(request, partner_id=None):
    """Добавление/редактирование партнера"""
    partner = None
    initial_data = {}

    if partner_id:
        partner = get_object_or_404(Partner, id=partner_id)
        initial_data = {
            'name': partner.name,
            'partner_type': partner.partner_type,
            'rating': partner.rating,
            'director_full_name': partner.director_full_name,
            'phone': partner.phone,
            'email': partner.email,
        }

        if partner.address:
            address = partner.address
            # Извлекаются вложенные данные адреса для предзаполнения формы
            initial_data.update({
                'region': address.street.locality.region.name,
                'locality': address.street.locality.name,
                'street': address.street.name,
                'house': address.house,
                'postal_index': address.postal_index,
            })

    if request.method == 'POST':
        # Получение данных из формы
        name = request.POST.get('name')
        partner_type = request.POST.get('partner_type')
        rating = request.POST.get('rating')
        director_full_name = request.POST.get('director_full_name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        region_name = request.POST.get('region')
        locality_name = request.POST.get('locality')
        street_name = request.POST.get('street')
        house = request.POST.get('house')
        postal_index = request.POST.get('postal_index')

        # Валидация рейтинга - защита от отрицательных значений
        try:
            rating = int(rating)
            if rating < 0:
                rating = 0
        except (ValueError, TypeError):
            rating = 0

        if partner:
            # Редактирование существующего партнера
            partner.name = name
            partner.partner_type = partner_type
            partner.rating = rating
            partner.director_full_name = director_full_name
            partner.phone = phone
            partner.email = email
            partner.save()

            # Обновление адрес
            if partner.address:
                address = partner.address
            else:
                address = Address()

            # get_or_create предотвращает дублирование записей в связанных таблицах
            region, _ = Region.objects.get_or_create(name=region_name)
            locality, _ = Locality.objects.get_or_create(name=locality_name, region=region)
            street, _ = Street.objects.get_or_create(name=street_name, locality=locality)

            address.street = street
            address.house = house
            address.postal_index = postal_index
            address.save()

            partner.address = address
            partner.save()

        else:
            # Создание нового партнера
            # Создается иерархия (регион -> населенный пункт -> улица)
            region, _ = Region.objects.get_or_create(name=region_name)
            locality, _ = Locality.objects.get_or_create(name=locality_name, region=region)
            street, _ = Street.objects.get_or_create(name=street_name, locality=locality)

            address = Address.objects.create(
                street=street,
                house=house,
                postal_index=postal_index
            )

            # Создается партнер с привязкой к адресу
            partner = Partner.objects.create(
                name=name,
                partner_type=partner_type,
                rating=rating,
                director_full_name=director_full_name,
                phone=phone,
                email=email,
                address=address
            )

        return redirect('partner_list')

    PARTNER_TYPES = Partner.PARTNER_TYPES

    context = {
        'partner': partner,
        'initial_data': initial_data,
        'PARTNER_TYPES': PARTNER_TYPES,
        'is_edit': partner_id is not None
    }
    return render(request, 'partner_edit.html', context)


def sales_history(request, partner_id):
    """История продаж партнера"""
    partner = get_object_or_404(Partner, id=partner_id)
    # select_related оптимизирует запрос, загружая связанные объекты за один SQL-запрос
    sales = ProductSale.objects.filter(partner=partner).select_related('product').order_by('-sale_date')

    return render(request, 'sales_history.html', {
        'partner': partner,
        'sales': sales
    })


def calculate_material(request):
    """Расчет необходимого материала"""
    result = None
    form = MaterialCalculationForm()

    if request.method == 'POST':
        form = MaterialCalculationForm(request.POST)
        if form.is_valid():
            try:
                result = form.calculate_material()
            except Exception as e:
                # Добавляется ошибка в форму для отображения пользователю
                form.add_error(None, f'Ошибка расчета: {str(e)}')

    return render(request, 'calculate_material.html', {
        'form': form,
        'result': result
    })