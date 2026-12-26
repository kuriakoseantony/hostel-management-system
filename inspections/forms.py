from django import forms

from .models import InspectionReport


class InspectionReportForm(forms.ModelForm):
    class Meta:
        model = InspectionReport
        fields = ['room', 'rating', 'findings', 'action_needed']
        widgets = {
            'room': forms.Select(attrs={'class': 'form-select'}),
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'findings': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'action_needed': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, warden_or_caretaker=None, **kwargs):
        super().__init__(*args, **kwargs)
        from hostels.models import Room
        if warden_or_caretaker and warden_or_caretaker.is_warden:
            self.fields['room'].queryset = Room.objects.filter(block__hostel__warden=warden_or_caretaker)
        elif warden_or_caretaker and warden_or_caretaker.is_caretaker:
            self.fields['room'].queryset = Room.objects.filter(block__caretaker=warden_or_caretaker)
