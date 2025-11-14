from django.db import models


class Region(models.Model):
    """Регион"""
    name = models.CharField(max_length=100, verbose_name='Название региона')

    def __str__(self):
        return self.name


class Locality(models.Model):
    """Населенный пункт"""
    name = models.CharField(max_length=100, verbose_name='Название населенного пункта')
    region = models.ForeignKey(
        Region,
        on_delete=models.CASCADE,
        db_column='id_региона'
    )

    def __str__(self):
        return f"{self.name}, {self.region}"


class Street(models.Model):
    """Улица"""
    name = models.CharField(max_length=100, verbose_name='Название улицы')
    locality = models.ForeignKey(
        Locality,
        on_delete=models.CASCADE,
        db_column='id_населенного_пункта'
    )

    def __str__(self):
        return f"{self.name}, {self.locality}"

class Address(models.Model):
    """Адрес"""
    street = models.ForeignKey(
        Street,
        on_delete=models.CASCADE,
        db_column='id_улицы'
    )
    house = models.CharField(max_length=10, verbose_name='Дом')
    postal_index = models.CharField(max_length=10, verbose_name='Почтовый индекс')

    def __str__(self):
        return f"{self.postal_index}, {self.street.locality.region}, {self.street.locality}, {self.street.name}, {self.house}"

class Partner(models.Model):
    """Партнеры"""
    PARTNER_TYPES = [
        ('ЗАО', 'ЗАО'),
        ('ООО', 'ООО'),
        ('ПАО', 'ПАО'),
        ('ОАО', 'ОАО'),
    ]

    partner_type = models.CharField(
        max_length=10,
        choices=PARTNER_TYPES,
        verbose_name='Тип партнера'
    )
    name = models.CharField(max_length=255, verbose_name='Наименование партнера')
    director_full_name = models.CharField(max_length=255, verbose_name='ФИО директора')
    email = models.EmailField(verbose_name='Email')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    inn = models.CharField(max_length=12, verbose_name='ИНН')
    rating = models.IntegerField(verbose_name='Рейтинг')
    address = models.ForeignKey(
        Address,
        on_delete=models.CASCADE,
        db_column='id_адреса'
    )

    def __str__(self):
        return self.name

class MaterialType(models.Model):
    """Типы материалов"""
    name = models.CharField(max_length=100, verbose_name='Тип материала')
    defect_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        verbose_name='Процент брака материала'
    )

    def __str__(self):
        return self.name

class ProductType(models.Model):
    """Типы продукции"""
    name = models.CharField(max_length=100, verbose_name='Тип продукции')
    type_coefficient = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name='Коэффициент типа продукции'
    )

    def __str__(self):
        return self.name



class Product(models.Model):
    """Продукция"""
    product_type = models.ForeignKey(
        ProductType,
        on_delete=models.CASCADE,
        db_column='id_типа_продукта'
    )
    name = models.CharField(max_length=255, verbose_name='Наименование продукции')
    article = models.CharField(max_length=50, verbose_name='Артикул')
    min_partner_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Минимальная стоимость для партнера'
    )

    def __str__(self):
        return self.name


class ProductSale(models.Model):
    """Продажи продукции партнерами"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        db_column='id_продукта'
    )
    partner = models.ForeignKey(
        Partner,
        on_delete=models.CASCADE,
        db_column='id_партнера'
    )
    quantity = models.IntegerField(verbose_name='Количество')
    sale_date = models.DateTimeField(verbose_name='Дата продажи')

    def __str__(self):
        return f"{self.product.name} - {self.partner.name} - {self.quantity}"

    def total_amount(self):
        """Общая сумма продажи"""
        return self.quantity * self.product.min_partner_price