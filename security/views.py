from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.decorators import role_required
from hostels.models import Block
from leave.models import LeaveApplication

from .models import SecurityLog, PatrolLog
from .services import log_gate_out, log_gate_in, SecurityLogError


@role_required('security')
def security_dashboard(request):
    if not request.user.hostel:
        messages.error(request, "You don't have a hostel assigned yet - contact an Admin.")
        return render(request, 'security/dashboard.html', {'awaiting_gate_out': [], 'currently_out': []})

    awaiting_gate_out = LeaveApplication.objects.filter(
        status=LeaveApplication.Status.APPROVED,
        security_log__isnull=True,
        student__hostel=request.user.hostel,
    ).select_related('student')

    currently_out = SecurityLog.objects.filter(
        in_time__isnull=True,
        leave__student__hostel=request.user.hostel,
    ).select_related('leave', 'leave__student')

    context = {
        'awaiting_gate_out': awaiting_gate_out,
        'currently_out': currently_out,
    }
    return render(request, 'security/dashboard.html', context)


@role_required('security')
def gate_out_view(request, leave_id):
    leave = get_object_or_404(LeaveApplication, id=leave_id)
    try:
        log_gate_out(leave=leave, security_officer=request.user)
        messages.success(request, f'{leave.student} logged out through the gate.')
    except SecurityLogError as e:
        messages.error(request, str(e))
    return redirect('security:security_dashboard')


@role_required('security')
def gate_in_view(request, log_id):
    security_log = get_object_or_404(SecurityLog, id=log_id)
    try:
        log_gate_in(security_log=security_log, security_officer=request.user)
        messages.success(request, f'{security_log.leave.student} logged back in through the gate.')
    except SecurityLogError as e:
        messages.error(request, str(e))
    return redirect('security:security_dashboard')


@role_required('security')
def log_patrol(request):
    if not request.user.hostel:
        messages.error(request, "You don't have a hostel assigned yet - contact an Admin.")
        return redirect('security:security_dashboard')

    blocks = Block.objects.filter(hostel=request.user.hostel).order_by('name')

    tonight_start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    tonight_logs = {
        log.block_id: log
        for log in PatrolLog.objects.filter(
            security_officer=request.user,
            hostel=request.user.hostel,
            visited_at__gte=tonight_start,
        )
    }

    block_rows = [
        {'block': block, 'log': tonight_logs.get(block.id)}
        for block in blocks
    ]

    context = {'block_rows': block_rows}
    return render(request, 'security/log_patrol.html', context)


@role_required('security')
def log_patrol_visit(request, block_id):
    block = get_object_or_404(Block, id=block_id)
    if block.hostel_id != request.user.hostel_id:
        messages.error(request, "That block isn't in your assigned hostel.")
        return redirect('security:log_patrol')

    if request.method == 'POST':
        PatrolLog.objects.create(
            security_officer=request.user,
            hostel=block.hostel,
            block=block,
        )
        messages.success(request, f'Logged patrol visit to {block} at {timezone.localtime():%H:%M}.')
    return redirect('security:log_patrol')


@role_required('warden')
def patrol_log_list(request):
    logs = PatrolLog.objects.filter(hostel=request.user.hostel).select_related('security_officer', 'block')

    selected_date = request.GET.get('date', '')
    if selected_date:
        from datetime import datetime, time, timedelta
        d = datetime.strptime(selected_date, '%Y-%m-%d').date()
        tz = timezone.get_current_timezone()
        start = timezone.make_aware(datetime.combine(d, time.min), tz)
        logs = logs.filter(visited_at__gte=start, visited_at__lt=start + timedelta(days=1))

    context = {'logs': logs, 'selected_date': selected_date}
    return render(request, 'security/patrol_log.html', context)
