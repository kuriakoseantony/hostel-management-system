from django import forms

from accounts.models import User
from accounts.validators import clean_phone_number


class StudentAdmissionForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        help_text='',
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone']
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
        student = super().save(commit=False)
        student.role = User.Role.STUDENT
        student.set_password(self.cleaned_data['password'])
        if commit:
            student.save()
        return student


class BedAllotmentForm(forms.Form):

    student = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    bed = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from hostels.models import Bed
        from .models import RoomAllotment

        allotted_student_ids = RoomAllotment.objects.filter(
            status=RoomAllotment.Status.ACTIVE
        ).values_list('student_id', flat=True)

        self.fields['student'].queryset = User.objects.filter(
            role=User.Role.STUDENT
        ).exclude(id__in=allotted_student_ids).order_by('username')

        self.fields['bed'].queryset = Bed.objects.filter(
            status=Bed.Status.VACANT
        ).select_related('room', 'room__block', 'room__block__hostel').order_by('room__block__hostel', 'room')
