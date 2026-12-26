from .models import Notification


def notify(recipient, message, link=''):
    notification = Notification.objects.create(
        recipient=recipient,
        message=message,
        link=link,
    )
    _send_email(recipient, message)
    return notification


def _send_email(recipient, message):
    pass
