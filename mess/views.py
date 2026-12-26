from datetime import timedelta

from django.contrib import messages
from django.shortcuts import render, redirect
from django.utils import timezone

from accounts.decorators import role_required
from hostels.models import Block

from .models import MealConfig, MealSelection
from .services import set_meal_choice, MealSelectionError


@role_required('student')
def meal_choice_grid(request):
    if request.method == 'POST':
        meal_config_id = request.POST.get('meal_config_id')
        meal_date_str = request.POST.get('meal_date')
        choice = request.POST.get('choice')
        try:
            meal_config = MealConfig.objects.get(id=meal_config_id)
            meal_date = timezone.datetime.strptime(meal_date_str, '%Y-%m-%d').date()
            set_meal_choice(student=request.user, meal_config=meal_config, meal_date=meal_date, choice=choice)
            messages.success(request, f'{meal_config.get_meal_type_display()} on {meal_date} updated.')
        except MealSelectionError as e:
            messages.error(request, str(e))
        return redirect('mess:meal_choice_grid')

    today = timezone.localdate()
    days = [today + timedelta(days=i) for i in range(7)]
    meal_configs = MealConfig.objects.all()

    existing = {
        (s.meal_config_id, s.meal_date): s.choice
        for s in MealSelection.objects.filter(student=request.user, meal_date__in=days)
    }

    grid = []
    for day in days:
        row = {'date': day, 'cells': []}
        for mc in meal_configs:
            row['cells'].append({
                'meal_config': mc,
                'current_choice': existing.get((mc.id, day), 'default'),
                'is_open': mc.is_still_open_for(day),
            })
        grid.append(row)

    return render(request, 'mess/meal_choice_grid.html', {'grid': grid})


@role_required('caretaker')
def headcount_today(request):
    managed_blocks = Block.objects.filter(caretaker=request.user)
    today = timezone.localdate()

    from accounts.models import User
    total_students = User.objects.filter(role=User.Role.STUDENT, block__in=managed_blocks).count()

    rows = []
    for mc in MealConfig.objects.all():
        selections = MealSelection.objects.filter(meal_config=mc, meal_date=today, student__block__in=managed_blocks)
        veg_count = selections.filter(choice=MealSelection.Choice.VEG).count()
        skip_count = selections.filter(choice=MealSelection.Choice.SKIP).count()
        nonveg_count = total_students - veg_count - skip_count
        rows.append({
            'meal_config': mc,
            'nonveg_count': nonveg_count,
            'veg_count': veg_count,
            'skip_count': skip_count,
        })

    context = {'rows': rows, 'total_students': total_students, 'today': today}
    return render(request, 'mess/headcount_today.html', context)

@role_required('admin')
def manage_meal_configs(request):
    from .models import MealConfig
    configs = MealConfig.objects.all()
    return render(request, 'mess/manage_meal_configs.html', {'configs': configs})


@role_required('admin')
def edit_meal_config(request, config_id):
    from .models import MealConfig
    from .forms import MealConfigForm
    config = get_object_or_404(MealConfig, id=config_id)
    if request.method == 'POST':
        form = MealConfigForm(request.POST, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, f'{config.get_meal_type_display()} settings updated.')
            return redirect('mess:manage_meal_configs')
    else:
        form = MealConfigForm(instance=config)
    return render(request, 'mess/meal_config_form.html', {'form': form, 'config': config})
