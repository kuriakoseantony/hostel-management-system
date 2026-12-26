from django.conf import settings
from django.db import models


class Hostel(models.Model):

    name = models.CharField(max_length=100, unique=True)
    address = models.TextField(blank=True)
    monthly_fee = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text='Base monthly hostel fee before any meal-skip discounts.',
    )
    warden = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='hostels_managed',
        limit_choices_to={'role': 'warden'},
        help_text='Default approval authority for this hostel.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Block(models.Model):

    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='blocks')
    name = models.CharField(max_length=50)
    caretaker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='blocks_managed',
        limit_choices_to={'role': 'caretaker'},
    )

    class Meta:
        ordering = ['hostel', 'name']
        unique_together = ('hostel', 'name')

    def __str__(self):
        return f'{self.hostel.name} - {self.name}'


class Room(models.Model):

    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='rooms')
    room_number = models.CharField(max_length=20)
    capacity = models.PositiveSmallIntegerField(default=2)

    class Meta:
        ordering = ['block', 'room_number']
        unique_together = ('block', 'room_number')

    def __str__(self):
        return f'{self.block} - Room {self.room_number}'

    @property
    def occupied_bed_count(self):
        return self.beds.filter(status=Bed.Status.OCCUPIED).count()

    @property
    def is_full(self):
        return self.occupied_bed_count >= self.capacity


class Bed(models.Model):

    class Status(models.TextChoices):
        VACANT = 'vacant', 'Vacant'
        OCCUPIED = 'occupied', 'Occupied'
        MAINTENANCE = 'maintenance', 'Under maintenance'

    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='beds')
    bed_number = models.CharField(max_length=10)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.VACANT)

    class Meta:
        ordering = ['room', 'bed_number']
        unique_together = ('room', 'bed_number')

    def __str__(self):
        return f'{self.room} - Bed {self.bed_number} ({self.get_status_display()})'
