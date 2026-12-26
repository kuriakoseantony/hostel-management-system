from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        WARDEN = 'warden', 'Warden'
        CARETAKER = 'caretaker', 'Caretaker'
        SECURITY = 'security', 'Security'
        STUDENT = 'student', 'Student'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        help_text='Determines which portal and permissions this account has.',
    )
    phone = models.CharField(max_length=15, blank=True, null=True)

    hostel = models.ForeignKey(
        'hostels.Hostel',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
    )
    block = models.ForeignKey(
        'hostels.Block',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
    )


    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'

    @property
    def is_admin_role(self):
        return self.role == self.Role.ADMIN

    @property
    def is_warden(self):
        return self.role == self.Role.WARDEN

    @property
    def is_caretaker(self):
        return self.role == self.Role.CARETAKER

    @property
    def is_security(self):
        return self.role == self.Role.SECURITY

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT
