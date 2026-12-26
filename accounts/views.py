from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.contrib.auth.views import LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse

from .decorators import role_required
from .forms import StyledLoginForm, StaffAdmissionForm
from .models import User


class HostelLoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = StyledLoginForm
    redirect_authenticated_user = True


class HostelLogoutView(LogoutView):
    next_page = 'accounts:login'


@login_required
def role_redirect(request):
    role_destinations = {
        User.Role.ADMIN: 'allotment:admin_dashboard',
        User.Role.WARDEN: 'allotment:warden_dashboard',
        User.Role.CARETAKER: 'complaints:caretaker_dashboard',
        User.Role.SECURITY: 'security:security_dashboard',
        User.Role.STUDENT: 'complaints:student_dashboard',
    }
    destination = role_destinations.get(request.user.role, 'admin:index')
    return redirect(reverse(destination))

@role_required('admin')
def add_staff(request):
    if request.method == 'POST':
        form = StaffAdmissionForm(request.POST)
        if form.is_valid():
            staff = form.save()
            messages.success(request, f'{staff.username} added as {staff.get_role_display()}.')
            return redirect('accounts:staff_list')
    else:
        form = StaffAdmissionForm()
    return render(request, 'accounts/add_staff.html', {'form': form})


@role_required('admin')
def staff_list(request):
    staff = User.objects.exclude(role=User.Role.STUDENT).exclude(role=User.Role.ADMIN).select_related('hostel', 'block')
    return render(request, 'accounts/staff_list.html', {'staff': staff})


@role_required('admin')
def assign_staff_scope(request, user_id):
    from django.shortcuts import get_object_or_404
    from hostels.models import Hostel, Block

    staff = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        if staff.is_warden:
            hostel = Hostel.objects.filter(id=request.POST.get('hostel')).first()
            if hostel:
                hostel.warden = staff
                hostel.save(update_fields=['warden'])
                staff.hostel = hostel
                staff.save(update_fields=['hostel'])
                messages.success(request, f'{staff} assigned as Warden of {hostel}.')
        elif staff.is_caretaker:
            block = Block.objects.filter(id=request.POST.get('block')).first()
            if block:
                block.caretaker = staff
                block.save(update_fields=['caretaker'])
                staff.hostel = block.hostel
                staff.block = block
                staff.save(update_fields=['hostel', 'block'])
                messages.success(request, f'{staff} assigned as Caretaker of {block}.')
        elif staff.is_security:
            hostel = Hostel.objects.filter(id=request.POST.get('hostel')).first()
            if hostel:
                staff.hostel = hostel
                staff.save(update_fields=['hostel'])
                messages.success(request, f'{staff} assigned to patrol {hostel}.')
        return redirect('accounts:staff_list')

    context = {'staff': staff}
    if staff.is_warden or staff.is_security:
        context['hostels'] = Hostel.objects.all()
    elif staff.is_caretaker:
        context['blocks'] = Block.objects.all()
    return render(request, 'accounts/assign_staff_scope.html', context)


RESETTABLE_ROLES = [User.Role.STUDENT, User.Role.WARDEN, User.Role.CARETAKER, User.Role.SECURITY]


def _generate_password(user, length=10):
    import secrets
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError

    letters = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ'
    digits = '23456789'
    alphabet = letters + digits
    while True:
        pw = ''.join(secrets.choice(alphabet) for _ in range(length))
        if any(c in digits for c in pw) and any(c in letters for c in pw):
            try:
                validate_password(pw, user)
                return pw
            except ValidationError:
                continue


@role_required('admin')
def user_accounts(request):
    from django.db.models import Q

    q = request.GET.get('q', '').strip()
    role = request.GET.get('role', '')
    users = User.objects.filter(role__in=RESETTABLE_ROLES, is_superuser=False).select_related('hostel', 'block')
    if role in RESETTABLE_ROLES:
        users = users.filter(role=role)
    if q:
        users = users.filter(Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
    users = users.order_by('role', 'username')[:200]
    return render(request, 'accounts/user_accounts.html', {
        'users': users, 'q': q, 'role': role,
        'role_choices': [(r, User.Role(r).label) for r in RESETTABLE_ROLES],
    })


@never_cache
@role_required('admin')
def reset_user_password(request, user_id):
    from django.contrib.auth.password_validation import validate_password
    from django.core.exceptions import ValidationError
    from django.shortcuts import get_object_or_404

    target = get_object_or_404(User, id=user_id, role__in=RESETTABLE_ROLES, is_superuser=False)

    if request.method == 'POST':
        typed = request.POST.get('new_password', '').strip()
        if typed:
            try:
                validate_password(typed, target)
            except ValidationError as e:
                return render(request, 'accounts/reset_password.html', {'target': target, 'errors': e.messages})
            new_password = typed
        else:
            new_password = _generate_password(target)

        target.set_password(new_password)
        target.save(update_fields=['password'])
        return render(request, 'accounts/reset_password.html', {'target': target, 'new_password': new_password})

    return render(request, 'accounts/reset_password.html', {'target': target})
