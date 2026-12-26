from django.core.exceptions import ValidationError


def validate_max_5mb(file):
    max_size = 5 * 1024 * 1024
    if file.size > max_size:
        raise ValidationError('Image file too large - maximum size is 5MB.')


def validate_real_image(file):
    from PIL import Image

    try:
        file.seek(0)
        with Image.open(file) as img:
            img.verify()
            if img.format not in ('JPEG', 'PNG'):
                raise ValidationError('Only JPG and PNG images are allowed.')
    except ValidationError:
        raise
    except Exception:
        raise ValidationError('This file is not a valid image.')
    finally:
        file.seek(0)
