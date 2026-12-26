from django.db import transaction

from accounts.models import User
from hostels.models import Bed
from notifications.services import notify

from .models import RoomAllotment


class AllotmentError(Exception):
    pass


@transaction.atomic
def allot_bed(*, student, bed_id, warden):
    if student.role != User.Role.STUDENT:
        raise AllotmentError('Only student accounts can be allotted a bed.')

    if RoomAllotment.objects.filter(student=student, status=RoomAllotment.Status.ACTIVE).exists():
        raise AllotmentError(f'{student} already has an active bed allotment.')

    bed = Bed.objects.select_for_update().get(pk=bed_id)

    if bed.status != Bed.Status.VACANT:
        raise AllotmentError(f'Bed {bed} is not vacant (current status: {bed.get_status_display()}).')

    allotment = RoomAllotment.objects.create(
        student=student,
        bed=bed,
        allotted_by=warden,
        status=RoomAllotment.Status.ACTIVE,
    )

    bed.status = Bed.Status.OCCUPIED
    bed.save(update_fields=['status'])

    student.hostel = bed.room.block.hostel
    student.block = bed.room.block
    student.save(update_fields=['hostel', 'block'])

    notify(
        student,
        f'You have been allotted Bed {bed.bed_number} in Room {bed.room.room_number}, {bed.room.block}.',
        link='/complaints/student-dashboard/',
    )
    caretaker = bed.room.block.caretaker
    if caretaker:
        notify(
            caretaker,
            f'{student.get_full_name() or student.username} has been allotted to {bed.room}.',
            link='/complaints/caretaker-dashboard/',
        )

    return allotment
