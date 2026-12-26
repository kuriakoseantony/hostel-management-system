from django.utils import timezone

from notifications.services import notify

from .models import LeaveApplication


class LeaveWorkflowError(Exception):
    pass


def verify_leave(*, leave, caretaker):
    if leave.status != LeaveApplication.Status.PENDING_VERIFICATION:
        raise LeaveWorkflowError('This leave application is not awaiting verification.')

    leave.status = LeaveApplication.Status.PENDING_APPROVAL
    leave.verified_by = caretaker
    leave.verified_at = timezone.now()
    leave.save(update_fields=['status', 'verified_by', 'verified_at'])

    warden = leave.student.hostel.warden if leave.student.hostel else None
    if warden:
        notify(
            warden,
            f'{leave.student.get_full_name() or leave.student.username}\'s leave request needs your approval.',
            link='/leave/warden-dashboard/',
        )
    return leave


def reject_leave(*, leave, actor, reason):
    if leave.status not in (LeaveApplication.Status.PENDING_VERIFICATION, LeaveApplication.Status.PENDING_APPROVAL):
        raise LeaveWorkflowError('This leave application cannot be rejected at its current stage.')

    leave.status = LeaveApplication.Status.REJECTED
    leave.rejection_reason = reason
    leave.save(update_fields=['status', 'rejection_reason'])

    notify(leave.student, f'Your leave request ({leave.from_date} to {leave.to_date}) was rejected: {reason}', link='/leave/student-dashboard/')
    return leave


def approve_leave(*, leave, warden):
    if leave.status != LeaveApplication.Status.PENDING_APPROVAL:
        raise LeaveWorkflowError('This leave application is not awaiting approval.')

    leave.status = LeaveApplication.Status.APPROVED
    leave.approved_by = warden
    leave.approved_at = timezone.now()
    leave.save(update_fields=['status', 'approved_by', 'approved_at'])

    notify(leave.student, f'Your leave request ({leave.from_date} to {leave.to_date}) was approved.', link='/leave/student-dashboard/')
    return leave
