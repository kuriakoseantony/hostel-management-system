from notifications.services import notify

from leave.models import LeaveApplication

from .models import SecurityLog


class SecurityLogError(Exception):
    pass


def log_gate_out(*, leave, security_officer):
    if leave.status != LeaveApplication.Status.APPROVED:
        raise SecurityLogError('Only approved leave requests can be logged out through the gate.')
    if hasattr(leave, 'security_log'):
        raise SecurityLogError('This leave has already been logged out.')

    return SecurityLog.objects.create(leave=leave, logged_out_by=security_officer)


def log_gate_in(*, security_log, security_officer):
    from django.utils import timezone

    if security_log.in_time is not None:
        raise SecurityLogError('This student has already been logged back in.')

    security_log.in_time = timezone.now()
    security_log.logged_in_by = security_officer
    security_log.save(update_fields=['in_time', 'logged_in_by'])

    leave = security_log.leave
    leave.status = LeaveApplication.Status.COMPLETED
    leave.save(update_fields=['status'])

    if security_log.is_late:
        warden = leave.student.hostel.warden if leave.student.hostel else None
        if warden:
            notify(
                warden,
                f'{leave.student.get_full_name() or leave.student.username} returned late from leave (expected {leave.to_date}).',
            )

    return security_log
