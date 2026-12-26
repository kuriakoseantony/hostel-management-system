from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.forms import TextInput, PasswordInput


from .models import User
from .validators import clean_phone_number


class StyledLoginForm(AuthenticationForm):

    username = AuthenticationForm.base_fields['username']
    username.widget = TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your username',
        'autofocus': True,
    })

    password = AuthenticationForm.base_fields['password']
    password.widget = PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your password',
    })

class StaffAdmissionForm(forms.ModelForm):
    role = forms.ChoiceField(
        choices=[(User.Role.WARDEN, 'Warden'), (User.Role.CARETAKER, 'Caretaker'), (User.Role.SECURITY, 'Security')],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'maxlength': '10', 'inputmode': 'numeric'}),
        }

    def clean_phone(self):
        return clean_phone_number(self.cleaned_data.get('phone'))

    def save(self, commit=True):
        staff = super().save(commit=False)
        staff.set_password(self.cleaned_data['password'])
        if commit:
            staff.save()
        return staff
