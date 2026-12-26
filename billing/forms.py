import re
from datetime import date

from django import forms


class MockCardPaymentForm(forms.Form):

    card_number = forms.CharField(
        max_length=19,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234 5678 9012 3456', 'autocomplete': 'off'}),
    )
    expiry_month = forms.ChoiceField(
        choices=[(f'{m:02d}', f'{m:02d}') for m in range(1, 13)],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    expiry_year = forms.ChoiceField(
        choices=[(str(y), str(y)) for y in range(date.today().year, date.today().year + 11)],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    cvv = forms.CharField(
        max_length=4,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'CVV', 'autocomplete': 'off'}),
    )
    cardholder_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Name on card'}),
    )

    def clean_card_number(self):
        raw = self.cleaned_data['card_number'].replace(' ', '')
        if not re.fullmatch(r'\d{13,19}', raw):
            raise forms.ValidationError('Enter a valid card number (13-19 digits).')
        return raw

    def clean_cvv(self):
        cvv = self.cleaned_data['cvv']
        if not re.fullmatch(r'\d{3,4}', cvv):
            raise forms.ValidationError('Enter a valid 3 or 4 digit CVV.')
        return cvv

    def clean(self):
        cleaned = super().clean()
        month = cleaned.get('expiry_month')
        year = cleaned.get('expiry_year')
        if month and year:
            expiry = date(int(year), int(month), 1)
            today_month_start = date.today().replace(day=1)
            if expiry < today_month_start:
                raise forms.ValidationError('This card has expired.')
        return cleaned
