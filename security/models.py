from django.conf import settings
from django.db import models


class SecurityLog(models.Model):

    leave = models.OneToOneField(
        'leave.LeaveApplication',
        on_delete=models.CASCADE,
        related_name='security_log',
    )
    out_time = models.DateTimeField(auto_now_add=True)
    in_time = models.DateTimeField(null=True, blank=True)
    logged_out_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='gate_outs_logged',
    )
    logged_in_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='gate_ins_logged',
    )

    class Meta:
        ordering = ['-out_time']

    def __str__(self):
        status = 'still out' if not self.in_time else 'returned'
        return f'{self.leave.student} gate log ({status})'

    @property
    def is_late(self):
        if not self.in_time:
            return False
        return self.in_time.date() > self.leave.to_date


class PatrolLog(models.Model):

    security_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='patrol_logs',
    )
    hostel = models.ForeignKey(
        'hostels.Hostel',
        on_delete=models.CASCADE,
        related_name='patrol_logs',
    )
    block = models.ForeignKey(
        'hostels.Block',
        on_delete=models.CASCADE,
        related_name='patrol_logs',
    )
    visited_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-visited_at']

    def __str__(self):
        return f'{self.security_officer} visited {self.block} at {self.visited_at:%d %b %Y, %H:%M}'
