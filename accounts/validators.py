import re

from django.core.exceptions import ValidationError


def clean_phone_number(value):
    value = (value or '').strip()
    if not value:
        return None
    if not re.fullmatch(r'\d{10}', value):
        raise ValidationError('Enter a valid phone number: exactly 10 digits, numbers only.')
    return value
