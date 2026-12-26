from django.urls import reverse, NoReverseMatch


def _current_view_name(request):
    if not request.resolver_match:
        return None
    ns = request.resolver_match.namespace
    name = request.resolver_match.url_name
    return f'{ns}:{name}' if ns else name


def _build_items(request, definitions):
    current = _current_view_name(request)
    items = []
    for label, icon, view_name in definitions:
        try:
            url = reverse(view_name)
        except NoReverseMatch:
            url = '#'
        items.append({'label': label, 'icon': icon, 'url': url, 'active': view_name == current})
    return items


ADMIN_NAV = [
    ('Dashboard', 'dashboard', 'allotment:admin_dashboard'),
    ('Staff', 'badge', 'accounts:staff_list'),
    ('Accounts', 'manage_accounts', 'accounts:user_accounts'),
    ('Hostels', 'home_work', 'hostels:hostel_list'),
    ('Notices', 'notifications_active', 'notices:notice_list'),
    ('Analytics', 'monitoring', 'dashboard:admin_analytics'),
    ('Complaint Categories', 'tune', 'complaints:manage_categories'),
    ('Meal Settings', 'restaurant', 'mess:manage_meal_configs'),
    ('Reports', 'summarize', 'reports:home'),
]

WARDEN_NAV = [
    ('Dashboard', 'dashboard', 'allotment:warden_dashboard'),
    ('Students', 'groups', 'allotment:student_list'),
    ('Allot Bed', 'bed', 'allotment:allot_bed'),
    ('Leave Requests', 'event_available', 'leave:warden_dashboard'),
    ('Verify Payments', 'credit_card', 'billing:warden_dashboard'),
    ('Inspections', 'fact_check', 'inspections:inspection_list'),
    ('Patrol Log', 'directions_walk', 'security:patrol_log_list'),
    ('Notices', 'notifications_active', 'notices:notice_list'),
    ('Analytics', 'monitoring', 'dashboard:warden_analytics'),
    ('Reports', 'summarize', 'reports:home'),
]

CARETAKER_NAV = [
    ('Dashboard', 'dashboard', 'complaints:caretaker_dashboard'),
    ('Leave Verification', 'event_available', 'leave:caretaker_dashboard'),
    ('Mess Headcount', 'restaurant', 'mess:headcount_today'),
    ('Inventory', 'inventory_2', 'inventory:inventory_list'),
    ('Inspections', 'fact_check', 'inspections:inspection_list'),
    ('Notices', 'notifications_active', 'notices:notice_list'),
    ('Analytics', 'monitoring', 'dashboard:caretaker_analytics'),
]

SECURITY_NAV = [
    ('Gate Log', 'security', 'security:security_dashboard'),
    ('Night Patrol', 'directions_walk', 'security:log_patrol'),
    ('Notices', 'notifications_active', 'notices:notice_list'),
]

STUDENT_NAV = [
    ('Dashboard', 'dashboard', 'complaints:student_dashboard'),
    ('Raise Complaint', 'report_problem', 'complaints:raise_complaint'),
    ('Leave Requests', 'event_available', 'leave:student_dashboard'),
    ('Meal Choices', 'restaurant', 'mess:meal_choice_grid'),
    ('My Bills', 'receipt_long', 'billing:student_dashboard'),
    ('Notices', 'notifications_active', 'notices:notice_list'),
]

ROLE_NAV = {
    'admin': ADMIN_NAV,
    'warden': WARDEN_NAV,
    'caretaker': CARETAKER_NAV,
    'security': SECURITY_NAV,
    'student': STUDENT_NAV,
}


def sidebar_context(request):
    if not request.user.is_authenticated:
        return {}
    definitions = ROLE_NAV.get(request.user.role, [])
    return {'sidebar_items': _build_items(request, definitions)}


BACKGROUND_BY_NAMESPACE = {
    'mess': 'img/backgrounds/dining.jpg',
    'security': 'img/backgrounds/security.jpg',
}
BACKGROUND_DEFAULT = 'img/backgrounds/general.jpg'


def background_context(request):
    from django.templatetags.static import static

    ns = request.resolver_match.namespace if request.resolver_match else None
    image_path = BACKGROUND_BY_NAMESPACE.get(ns, BACKGROUND_DEFAULT)
    return {'body_bg_url': static(image_path)}
