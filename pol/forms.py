from django import forms
from .models import ProductType, MaterialType


class MaterialCalculationForm(forms.Form):
    """Форма для расчета материала"""

    product_type = forms.ModelChoiceField(
        queryset=ProductType.objects.all(),
        label='Тип продукции',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    material_type = forms.ModelChoiceField(
        queryset=MaterialType.objects.all(),
        label='Тип материала',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    product_quantity = forms.IntegerField(
        min_value=1,
        label='Количество продукции',
        widget=forms.NumberInput(attrs={
            'class': 'form-input',
            'placeholder': 'Введите количество'
        })
    )

    param1 = forms.FloatField(
        min_value=0.01,
        label='Параметр 1 (например, длина)',
        widget=forms.NumberInput(attrs={
            'class': 'form-input',
            'step': '0.01',  # Разрешаем десятичные значения с шагом 0.01
            'placeholder': 'Введите параметр'
        })
    )

    param2 = forms.FloatField(
        min_value=0.01,
        label='Параметр 2 (например, ширина)',
        widget=forms.NumberInput(attrs={
            'class': 'form-input',
            'step': '0.01',
            'placeholder': 'Введите параметр'
        })
    )

    def calculate_material(self):
        """Выполняет расчет материала с учетом брака"""
        cleaned_data = self.cleaned_data

        product_type = cleaned_data['product_type']
        material_type = cleaned_data['material_type']
        product_quantity = cleaned_data['product_quantity']
        param1 = cleaned_data['param1']
        param2 = cleaned_data['param2']

        # Расчет материала на одну единицу продукции: параметры × коэффициент типа
        material_per_unit = param1 * param2 * float(product_type.type_coefficient)

        # Общее количество материала без учета брака
        total_material_without_defect = material_per_unit * product_quantity

        # Учет процента брака материала: увеличивается количество на процент брака
        # Формула: количество_с_браком = количество_без_брака / (1 - процент_брака)
        defect_factor = 1 / (1 - float(material_type.defect_percentage))

        # Общее количество материала с учетом брака
        total_material_with_defect = total_material_without_defect * defect_factor

        # Округление до целого в большую сторону (материал нельзя купить дробно)
        required_material = int(total_material_with_defect) + 1

        return required_material