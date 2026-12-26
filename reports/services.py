from billing.models import FeeBill
from complaints.models import Complaint
from leave.models import LeaveApplication
from mess.models import MealSelection
from security.models import SecurityLog, PatrolLog
from inventory.models import InventoryItem
from inspections.models import InspectionReport
from datetime import datetime, time, timedelta
from django.utils import timezone


def _range(from_date, to_date):
    tz = timezone.get_current_timezone()
    start = timezone.make_aware(datetime.combine(from_date, time.min), tz)
    end = timezone.make_aware(datetime.combine(to_date + timedelta(days=1), time.min), tz)
    return start, end


def _name(user):
    if not user:
        return '—'
    return user.get_full_name() or user.username


def _dt(value):
    return value.strftime('%d %b %Y, %H:%M') if value else '—'


def _d(value):
    return value.strftime('%d %b %Y') if value else '—'


def _money(value):
    return f'Rs. {value}'


def _billing_sections(from_date, to_date, hostel):
    qs = FeeBill.objects.select_related('student', 'student__hostel', 'payment').filter(
        billing_month__range=(from_date, to_date),
    )
    if hostel:
        qs = qs.filter(student__hostel=hostel)

    rows = []
    for bill in qs:
        payment = getattr(bill, 'payment', None)
        rows.append([
            _name(bill.student),
            bill.student.hostel.name if bill.student.hostel else '—',
            bill.billing_month.strftime('%B %Y'),
            _money(bill.base_amount),
            _money(bill.discount_amount),
            _money(bill.total_amount),
            bill.get_status_display(),
            _money(payment.amount) if payment else '—',
            f'**** {payment.card_last4}' if payment else '—',
            _name(payment.verified_by) if payment and payment.verified_by else '—',
        ])

    headers = ['Student', 'Hostel', 'Billing Month', 'Base', 'Discount', 'Total',
               'Status', 'Paid Amount', 'Card', 'Verified By']
    return [{'label': 'Fee Bills', 'headers': headers, 'rows': rows}]


def _complaints_sections(from_date, to_date, hostel):
    start, end = _range(from_date, to_date)
    qs = Complaint.objects.select_related('student', 'student__hostel', 'category', 'room', 'resolved_by').filter(
        created_at__gte=start, created_at__lt=end,
    )
    if hostel:
        qs = qs.filter(student__hostel=hostel)

    rows = []
    for c in qs:
        rows.append([
            f'#{c.id}',
            _name(c.student),
            c.student.hostel.name if c.student.hostel else '—',
            c.category.name,
            str(c.room) if c.room else '—',
            c.get_status_display(),
            _dt(c.created_at),
            _dt(c.sla_deadline),
            _dt(c.resolved_at),
            _name(c.resolved_by) if c.resolved_by else '—',
            str(c.rating) if c.rating else '—',
        ])

    headers = ['ID', 'Student', 'Hostel', 'Category', 'Room', 'Status',
               'Created', 'SLA Deadline', 'Resolved At', 'Resolved By', 'Rating']
    return [{'label': 'Complaints', 'headers': headers, 'rows': rows}]


def _leave_sections(from_date, to_date, hostel):
    start, end = _range(from_date, to_date)
    qs = LeaveApplication.objects.select_related(
        'student', 'student__hostel', 'verified_by', 'approved_by',
    ).filter(created_at__gte=start, created_at__lt=end)
    if hostel:
        qs = qs.filter(student__hostel=hostel)

    rows = []
    for l in qs:
        rows.append([
            _name(l.student),
            l.student.hostel.name if l.student.hostel else '—',
            _d(l.from_date),
            _d(l.to_date),
            l.get_status_display(),
            _name(l.verified_by) if l.verified_by else '—',
            _dt(l.verified_at),
            _name(l.approved_by) if l.approved_by else '—',
            _dt(l.approved_at),
            l.rejection_reason or '—',
        ])

    headers = ['Student', 'Hostel', 'From', 'To', 'Status',
               'Verified By', 'Verified At', 'Approved By', 'Approved At', 'Rejection Reason']
    return [{'label': 'Leave Applications', 'headers': headers, 'rows': rows}]


def _mess_sections(from_date, to_date, hostel):
    qs = MealSelection.objects.select_related('student', 'student__hostel', 'meal_config').filter(
        meal_date__range=(from_date, to_date),
    )
    if hostel:
        qs = qs.filter(student__hostel=hostel)

    rows = []
    for m in qs:
        rows.append([
            _name(m.student),
            m.student.hostel.name if m.student.hostel else '—',
            _d(m.meal_date),
            m.meal_config.get_meal_type_display(),
            m.get_choice_display(),
        ])

    headers = ['Student', 'Hostel', 'Meal Date', 'Meal', 'Choice']
    return [{'label': 'Meal Selections (deviations from default)', 'headers': headers, 'rows': rows}]


def _security_sections(from_date, to_date, hostel):
    start, end = _range(from_date, to_date)
    gate_qs = SecurityLog.objects.select_related(
        'leave', 'leave__student', 'leave__student__hostel', 'logged_out_by', 'logged_in_by',
    ).filter(out_time__gte=start, out_time__lt=end)
    if hostel:
        gate_qs = gate_qs.filter(leave__student__hostel=hostel)

    gate_rows = []
    for g in gate_qs:
        gate_rows.append([
            _name(g.leave.student),
            g.leave.student.hostel.name if g.leave.student.hostel else '—',
            _dt(g.out_time),
            _dt(g.in_time),
            'Yes' if g.is_late else 'No',
            _name(g.logged_out_by) if g.logged_out_by else '—',
            _name(g.logged_in_by) if g.logged_in_by else '—',
        ])
    gate_headers = ['Student', 'Hostel', 'Out Time', 'In Time', 'Returned Late?', 'Logged Out By', 'Logged In By']

    patrol_qs = PatrolLog.objects.select_related('security_officer', 'hostel', 'block').filter(
        visited_at__gte=start, visited_at__lt=end,
    )
    if hostel:
        patrol_qs = patrol_qs.filter(hostel=hostel)

    patrol_rows = []
    for p in patrol_qs:
        patrol_rows.append([
            _name(p.security_officer),
            p.hostel.name,
            str(p.block),
            _dt(p.visited_at),
        ])
    patrol_headers = ['Security Officer', 'Hostel', 'Block', 'Visited At']

    return [
        {'label': 'Gate Logs', 'headers': gate_headers, 'rows': gate_rows},
        {'label': 'Night Patrol Logs', 'headers': patrol_headers, 'rows': patrol_rows},
    ]


def _inventory_sections(from_date, to_date, hostel):
    start, end = _range(from_date, to_date)
    qs = InventoryItem.objects.select_related('block', 'block__hostel').filter(
        updated_at__gte=start, updated_at__lt=end,
    )
    if hostel:
        qs = qs.filter(block__hostel=hostel)

    rows = []
    for i in qs:
        rows.append([
            i.block.hostel.name,
            str(i.block),
            i.name,
            str(i.quantity),
            str(i.reorder_threshold),
            'Yes' if i.is_low_stock else 'No',
            _dt(i.updated_at),
        ])

    headers = ['Hostel', 'Block', 'Item', 'Quantity', 'Reorder Threshold', 'Low Stock?', 'Last Updated']
    return [{'label': 'Inventory (updated in range)', 'headers': headers, 'rows': rows}]


def _inspections_sections(from_date, to_date, hostel):
    start, end = _range(from_date, to_date)
    qs = InspectionReport.objects.select_related(
        'room', 'room__block', 'room__block__hostel', 'conducted_by',
    ).filter(inspected_at__gte=start, inspected_at__lt=end)
    if hostel:
        qs = qs.filter(room__block__hostel=hostel)

    rows = []
    for i in qs:
        rows.append([
            i.room.block.hostel.name,
            str(i.room),
            _name(i.conducted_by) if i.conducted_by else '—',
            i.get_rating_display(),
            i.findings,
            i.action_needed or '—',
            _dt(i.inspected_at),
        ])

    headers = ['Hostel', 'Room', 'Conducted By', 'Rating', 'Findings', 'Action Needed', 'Inspected At']
    return [{'label': 'Inspection Reports', 'headers': headers, 'rows': rows}]


MODULES = [
    {'slug': 'billing', 'label': 'Billing / Fees', 'icon': 'receipt_long', 'builder': _billing_sections},
    {'slug': 'complaints', 'label': 'Complaints', 'icon': 'report_problem', 'builder': _complaints_sections},
    {'slug': 'leave', 'label': 'Leave / Outpass', 'icon': 'event_available', 'builder': _leave_sections},
    {'slug': 'mess', 'label': 'Mess', 'icon': 'restaurant', 'builder': _mess_sections},
    {'slug': 'security', 'label': 'Security (Gate + Patrol)', 'icon': 'security', 'builder': _security_sections},
    {'slug': 'inventory', 'label': 'Inventory', 'icon': 'inventory_2', 'builder': _inventory_sections},
    {'slug': 'inspections', 'label': 'Inspections', 'icon': 'fact_check', 'builder': _inspections_sections},
]

_MODULES_BY_SLUG = {m['slug']: m for m in MODULES}


def get_module(slug):
    return _MODULES_BY_SLUG.get(slug)


def get_report_sections(slug, *, from_date, to_date, hostel):
    module = get_module(slug)
    if module is None:
        return []
    return module['builder'](from_date, to_date, hostel)


def get_all_sections(*, from_date, to_date, hostel):
    all_sections = []
    for module in MODULES:
        for section in module['builder'](from_date, to_date, hostel):
            all_sections.append({
                'label': f"{module['label']} — {section['label']}",
                'headers': section['headers'],
                'rows': section['rows'],
            })
    return all_sections
