from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from billing.services import generate_bill_for_student, BillingError


class Command(BaseCommand):
    help = "Generates last month's fee bill for every student with a hostel assigned."

    def handle(self, *args, **options):
        today = timezone.localdate()
        last_day_of_prev_month = today.replace(day=1) - timedelta(days=1)
        year, month = last_day_of_prev_month.year, last_day_of_prev_month.month

        students = User.objects.filter(role=User.Role.STUDENT, hostel__isnull=False)

        generated_count = 0
        skipped_count = 0
        for student in students:
            try:
                generate_bill_for_student(student=student, year=year, month=month)
                generated_count += 1
            except BillingError as e:
                self.stdout.write(self.style.WARNING(f'Skipped {student}: {e}'))
                skipped_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Generated/confirmed {generated_count} bill(s) for {last_day_of_prev_month.strftime("%B %Y")}, skipped {skipped_count}.'
        ))
