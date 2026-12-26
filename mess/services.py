from .models import MealConfig, MealSelection


class MealSelectionError(Exception):
    pass


def set_meal_choice(*, student, meal_config, meal_date, choice):
    if not meal_config.is_still_open_for(meal_date):
        raise MealSelectionError(
            f'The cutoff for {meal_config.get_meal_type_display()} on {meal_date} has already passed.'
        )

    existing = MealSelection.objects.filter(student=student, meal_config=meal_config, meal_date=meal_date).first()

    if choice == 'default':
        if existing:
            existing.delete()
        return None

    if choice not in (MealSelection.Choice.VEG, MealSelection.Choice.SKIP):
        raise MealSelectionError('Invalid meal choice.')

    if existing:
        existing.choice = choice
        existing.save(update_fields=['choice'])
    else:
        MealSelection.objects.create(student=student, meal_config=meal_config, meal_date=meal_date, choice=choice)

    return choice
