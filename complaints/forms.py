from django import forms
from django.core.exceptions import ValidationError
from django.forms import ClearableFileInput

from .models import Complaint, ComplaintCategory, ComplaintPhoto
from .validators import validate_real_image


class ComplaintForm(forms.ModelForm):

    class Meta:
        model = Complaint
        fields = ['category', 'room', 'description']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'room': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        if student and student.block:
            from hostels.models import Room
            self.fields['room'].queryset = Room.objects.filter(block=student.block)
        else:
            self.fields['room'].queryset = self.fields['room'].queryset.none()


class MultiFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultiFileInput(attrs={'class': 'form-control', 'multiple': True}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_clean = super().clean
        if isinstance(data, (list, tuple)):
            return [single_clean(d, initial) for d in data]
        return [single_clean(data, initial)] if data else []


class ComplaintPhotoUploadForm(forms.Form):
    photos = MultipleFileField(required=False)

    def clean(self):
        cleaned = super().clean()
        validators = ComplaintPhoto._meta.get_field('image').validators + [validate_real_image]
        for f in self.files.getlist('photos'):
            for validator in validators:
                try:
                    validator(f)
                except ValidationError as e:
                    self.add_error('photos', f'{f.name}: ' + ' '.join(e.messages))
                    break
        return cleaned


class ComplaintResolutionForm(forms.ModelForm):

    class Meta:
        model = Complaint
        fields = ['resolution_notes']
        widgets = {
            'resolution_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ComplaintRatingForm(forms.ModelForm):

    class Meta:
        model = Complaint
        fields = ['rating', 'rating_feedback']
        widgets = {
            'rating': forms.Select(choices=[(i, i) for i in range(1, 6)], attrs={'class': 'form-select'}),
            'rating_feedback': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ComplaintCategoryForm(forms.ModelForm):
    class Meta:
        model = ComplaintCategory
        fields = ['name', 'sla_hours']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'sla_hours': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }
