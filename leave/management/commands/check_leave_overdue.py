from django.core.management.base import BaseCommand
from django.utils import timezone

from leave.models import LeaveApplication
from notifications.services import notify


class Command(BaseCommand):
    help = 'Flags approved leave applications as overdue if the student has not returned by to_date.'

    def handle(self, *args, **options):
        overdue = LeaveApplication.objects.filter(
            status=LeaveApplication.Status.APPROVED,
            to_date__lt=timezone.now().date(),
        ).select_related('student__hostel__warden')

        flagged_count = 0
        for leave in overdue:
            has_returned = hasattr(leave, 'security_log') and leave.security_log.in_time is not None
            if has_returned:
                continue

            leave.status = LeaveApplication.Status.OVERDUE
            leave.save(update_fields=['status'])

            warden = leave.student.hostel.warden if leave.student.hostel else None
            if warden:
                notify(
                    warden,
                    f'{leave.student.get_full_name() or leave.student.username} has not returned from leave (was due {leave.to_date}).',
                )
            flagged_count += 1

        self.stdout.write(self.style.SUCCESS(f'Flagged {flagged_count} overdue leave(s).'))
