from django import forms

from .models import Hostel, Block, Room, Bed


class HostelForm(forms.ModelForm):
    class Meta:
        model = Hostel
        fields = ['name', 'address', 'monthly_fee', 'warden']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'monthly_fee': forms.NumberInput(attrs={'class': 'form-control'}),
            'warden': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        assigned_ids = Hostel.objects.exclude(pk=self.instance.pk).exclude(warden__isnull=True).values_list('warden_id', flat=True)
        self.fields['warden'].queryset = User.objects.filter(role=User.Role.WARDEN).exclude(id__in=assigned_ids)
        self.fields['warden'].required = False


class BlockForm(forms.ModelForm):
    class Meta:
        model = Block
        fields = ['name', 'caretaker']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'caretaker': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import User
        self.fields['caretaker'].queryset = User.objects.filter(role=User.Role.CARETAKER)
        self.fields['caretaker'].required = False


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['room_number', 'capacity']
        widgets = {
            'room_number': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        }


class BedForm(forms.ModelForm):
    class Meta:
        model = Bed
        fields = ['bed_number']
        widgets = {
            'bed_number': forms.TextInput(attrs={'class': 'form-control'}),
        }
