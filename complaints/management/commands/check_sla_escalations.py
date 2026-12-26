from django.core.management.base import BaseCommand
from django.utils import timezone

from complaints.models import Complaint
from notifications.services import notify


class Command(BaseCommand):
    help = 'Escalates complaints that have passed their SLA deadline to the Warden.'

    def handle(self, *args, **options):
        overdue = Complaint.objects.filter(
            status__in=[Complaint.Status.OPEN, Complaint.Status.IN_PROGRESS],
            sla_deadline__lt=timezone.now(),
        ).select_related('student', 'room__block__hostel__warden', 'category')

        escalated_count = 0
        for complaint in overdue:
            complaint.status = Complaint.Status.ESCALATED
            complaint.save(update_fields=['status'])

            warden = None
            if complaint.room and complaint.room.block:
                warden = complaint.room.block.hostel.warden
            if warden:
                notify(
                    warden,
                    f'Complaint #{complaint.id} ({complaint.category}) breached its SLA and needs attention.',
                )
            escalated_count += 1

        self.stdout.write(self.style.SUCCESS(f'Escalated {escalated_count} overdue complaint(s).'))
