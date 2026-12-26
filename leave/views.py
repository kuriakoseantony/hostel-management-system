from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from hostels.models import Block

from .forms import LeaveApplicationForm, RejectionForm
from .models import LeaveApplication
from .services import verify_leave, approve_leave, reject_leave, LeaveWorkflowError


@role_required('student')
def apply_leave(request):
    if request.method == 'POST':
        form = LeaveApplicationForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.student = request.user
            leave.save()

            caretaker = request.user.block.caretaker if request.user.block else None
            if caretaker:
                from notifications.services import notify
                notify(caretaker, f'{request.user.username} applied for leave and needs verification.', link='/leave/caretaker-dashboard/')

            messages.success(request, 'Leave application submitted. Awaiting Caretaker verification.')
            return redirect('leave:student_dashboard')
    else:
        form = LeaveApplicationForm()
    return render(request, 'leave/apply_leave.html', {'form': form})


@role_required('student')
def student_dashboard(request):
    leaves = LeaveApplication.objects.filter(student=request.user)
    return render(request, 'leave/student_dashboard.html', {'leaves': leaves})


@role_required('caretaker')
def caretaker_dashboard(request):
    managed_blocks = Block.objects.filter(caretaker=request.user)
    pending = LeaveApplication.objects.filter(
        student__block__in=managed_blocks,
        status=LeaveApplication.Status.PENDING_VERIFICATION,
    ).select_related('student')
    return render(request, 'leave/caretaker_dashboard.html', {'leaves': pending})


@role_required('caretaker')
def verify_leave_view(request, leave_id):
    managed_blocks = Block.objects.filter(caretaker=request.user)
    leave = get_object_or_404(LeaveApplication, id=leave_id, student__block__in=managed_blocks)
    try:
        verify_leave(leave=leave, caretaker=request.user)
        messages.success(request, 'Leave verified and forwarded to Warden for approval.')
    except LeaveWorkflowError as e:
        messages.error(request, str(e))
    return redirect('leave:caretaker_dashboard')


@role_required('caretaker', 'warden')
def reject_leave_view(request, leave_id):
    leave = get_object_or_404(LeaveApplication, id=leave_id)
    if request.method == 'POST':
        form = RejectionForm(request.POST)
        if form.is_valid():
            try:
                reject_leave(leave=leave, actor=request.user, reason=form.cleaned_data['reason'])
                messages.success(request, 'Leave application rejected.')
            except LeaveWorkflowError as e:
                messages.error(request, str(e))
            destination = 'leave:caretaker_dashboard' if request.user.is_caretaker else 'leave:warden_dashboard'
            return redirect(destination)
    else:
        form = RejectionForm()
    return render(request, 'leave/reject_leave.html', {'form': form, 'leave': leave})


@role_required('warden')
def warden_dashboard(request):
    pending = LeaveApplication.objects.filter(
        student__hostel__warden=request.user,
        status=LeaveApplication.Status.PENDING_APPROVAL,
    ).select_related('student')

    decided = LeaveApplication.objects.filter(
        student__hostel__warden=request.user,
    ).exclude(
        status__in=[LeaveApplication.Status.PENDING_VERIFICATION, LeaveApplication.Status.PENDING_APPROVAL]
    ).select_related('student').order_by('-created_at')[:10]

    return render(request, 'leave/warden_dashboard.html', {'leaves': pending, 'decided_leaves': decided})


@role_required('warden')
def approve_leave_view(request, leave_id):
    leave = get_object_or_404(LeaveApplication, id=leave_id, student__hostel__warden=request.user)
    try:
        approve_leave(leave=leave, warden=request.user)
        messages.success(request, 'Leave approved.')
    except LeaveWorkflowError as e:
        messages.error(request, str(e))
    return redirect('leave:warden_dashboard')
