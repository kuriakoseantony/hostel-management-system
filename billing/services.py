import calendar
from datetime import date

from django.db import transaction
from django.utils import timezone

from notifications.services import notify

from .models import FeeBill, Payment


class BillingError(Exception):
    pass


def generate_bill_for_student(*, student, year, month):
    from mess.models import MealSelection

    billing_month = date(year, month, 1)

    if FeeBill.objects.filter(student=student, billing_month=billing_month).exists():
        return FeeBill.objects.get(student=student, billing_month=billing_month)

    if not student.hostel:
        raise BillingError(f'{student} has no hostel assigned - cannot generate a bill.')

    base_amount = student.hostel.monthly_fee

    _, days_in_month = calendar.monthrange(year, month)
    month_start = billing_month
    month_end = date(year, month, days_in_month)

    skips = MealSelection.objects.filter(
        student=student,
        choice=MealSelection.Choice.SKIP,
        meal_date__gte=month_start,
        meal_date__lte=month_end,
    ).select_related('meal_config')

    discount_amount = sum((s.meal_config.discount_amount for s in skips), start=type(base_amount)(0))

    total_amount = max(base_amount - discount_amount, type(base_amount)(0))

    bill = FeeBill.objects.create(
        student=student,
        billing_month=billing_month,
        base_amount=base_amount,
        discount_amount=discount_amount,
        total_amount=total_amount,
    )

    notify(
        student,
        f'Your fee bill for {billing_month.strftime("%B %Y")} is ready: ₹{total_amount}.',
        link='/billing/student-dashboard/',
    )
    return bill


@transaction.atomic
def submit_mock_payment(*, bill, student, card_number):
    locked_bill = FeeBill.objects.select_for_update().get(pk=bill.pk)

    if locked_bill.student_id != student.id:
        raise BillingError('You can only pay your own bills.')
    if locked_bill.status != FeeBill.Status.UNPAID:
        raise BillingError('This bill is not awaiting payment.')

    payment = Payment.objects.create(
        bill=locked_bill,
        amount=locked_bill.total_amount,
        card_last4=card_number[-4:],
    )
    locked_bill.status = FeeBill.Status.PENDING_VERIFICATION
    locked_bill.save(update_fields=['status'])

    warden = student.hostel.warden if student.hostel else None
    if warden:
        notify(
            warden,
            f'{student.get_full_name() or student.username} submitted a payment for verification.',
            link='/billing/warden-dashboard/',
        )

    return payment


@transaction.atomic
def verify_payment(*, payment, warden):
    locked_payment = Payment.objects.select_for_update().select_related('bill').get(pk=payment.pk)

    if locked_payment.verified_at is not None:
        raise BillingError('This payment has already been verified.')

    locked_payment.verified_by = warden
    locked_payment.verified_at = timezone.now()
    locked_payment.save(update_fields=['verified_by', 'verified_at'])

    locked_payment.bill.status = FeeBill.Status.PAID
    locked_payment.bill.save(update_fields=['status'])

    notify(
        locked_payment.bill.student,
        f'Your payment for {locked_payment.bill.billing_month.strftime("%B %Y")} has been verified. Receipt available.',
        link='/billing/student-dashboard/',
    )
    return locked_payment
