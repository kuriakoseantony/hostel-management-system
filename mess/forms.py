from django import forms
from .models import MealConfig

class MealConfigForm(forms.ModelForm):
    class Meta:
        model = MealConfig
        fields = ['serving_time', 'cutoff_hours_before', 'discount_amount']
        widgets = {
            'serving_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'cutoff_hours_before': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'discount_amount': forms.NumberInput(attrs={'class': 'form-control'}),
        }
