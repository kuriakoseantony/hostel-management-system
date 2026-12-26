from django.contrib import messages
from django.shortcuts import render, redirect

from accounts.decorators import role_required

from .forms import InspectionReportForm
from .models import InspectionReport


@role_required('warden', 'caretaker')
def log_inspection(request):
    if request.method == 'POST':
        form = InspectionReportForm(request.POST, warden_or_caretaker=request.user)
        if form.is_valid():
            report = form.save(commit=False)
            report.conducted_by = request.user
            report.save()
            messages.success(request, 'Inspection report logged.')
            return redirect('inspections:inspection_list')
    else:
        form = InspectionReportForm(warden_or_caretaker=request.user)
    return render(request, 'inspections/log_inspection.html', {'form': form})


@role_required('warden', 'caretaker')
def inspection_list(request):
    if request.user.is_warden:
        reports = InspectionReport.objects.filter(room__block__hostel__warden=request.user)
    else:
        reports = InspectionReport.objects.filter(room__block__caretaker=request.user)
    return render(request, 'inspections/inspection_list.html', {'reports': reports.select_related('room', 'conducted_by')})
