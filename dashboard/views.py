import json

from django.db.models import Count, Sum
from django.shortcuts import render

from accounts.decorators import role_required
from accounts.models import User


@role_required('admin')
def admin_analytics(request):
    from complaints.models import Complaint
    from leave.models import LeaveApplication
    from billing.models import FeeBill

    total_students = User.objects.filter(role=User.Role.STUDENT).count()

    complaint_breakdown = list(
        Complaint.objects.values('status').annotate(count=Count('id')).order_by('status')
    )
    leave_breakdown = list(
        LeaveApplication.objects.values('status').annotate(count=Count('id')).order_by('status')
    )

    revenue_collected = FeeBill.objects.filter(status=FeeBill.Status.PAID).aggregate(total=Sum('total_amount'))['total'] or 0
    revenue_pending = FeeBill.objects.exclude(status=FeeBill.Status.PAID).aggregate(total=Sum('total_amount'))['total'] or 0

    context = {
        'total_students': total_students,
        'complaint_labels': json.dumps([c['status'].replace('_', ' ').title() for c in complaint_breakdown]),
        'complaint_data': json.dumps([c['count'] for c in complaint_breakdown]),
        'leave_labels': json.dumps([l['status'].replace('_', ' ').title() for l in leave_breakdown]),
        'leave_data': json.dumps([l['count'] for l in leave_breakdown]),
        'revenue_collected': float(revenue_collected),
        'revenue_pending': float(revenue_pending),
    }
    return render(request, 'dashboard/admin_analytics.html', context)


@role_required('warden')
def warden_analytics(request):
    from complaints.models import Complaint
    from leave.models import LeaveApplication
    from billing.models import Payment

    leave_breakdown = list(
        LeaveApplication.objects.filter(student__hostel__warden=request.user)
        .values('status').annotate(count=Count('id')).order_by('status')
    )

    escalated_count = Complaint.objects.filter(
        room__block__hostel__warden=request.user, status=Complaint.Status.ESCALATED
    ).count()
    total_complaints = Complaint.objects.filter(room__block__hostel__warden=request.user).count()

    pending_payments = Payment.objects.filter(bill__student__hostel__warden=request.user, verified_at__isnull=True).count()
    verified_payments = Payment.objects.filter(bill__student__hostel__warden=request.user, verified_at__isnull=False).count()

    context = {
        'leave_labels': json.dumps([l['status'].replace('_', ' ').title() for l in leave_breakdown]),
        'leave_data': json.dumps([l['count'] for l in leave_breakdown]),
        'escalated_count': escalated_count,
        'total_complaints': total_complaints,
        'pending_payments': pending_payments,
        'verified_payments': verified_payments,
    }
    return render(request, 'dashboard/warden_analytics.html', context)


@role_required('caretaker')
def caretaker_analytics(request):
    from complaints.models import Complaint
    from hostels.models import Block
    from inventory.models import InventoryItem

    managed_blocks = Block.objects.filter(caretaker=request.user)

    complaint_breakdown = list(
        Complaint.objects.filter(room__block__in=managed_blocks)
        .values('status').annotate(count=Count('id')).order_by('status')
    )

    items = InventoryItem.objects.filter(block__in=managed_blocks)
    low_stock_count = sum(1 for item in items if item.is_low_stock)

    context = {
        'complaint_labels': json.dumps([c['status'].replace('_', ' ').title() for c in complaint_breakdown]),
        'complaint_data': json.dumps([c['count'] for c in complaint_breakdown]),
        'low_stock_count': low_stock_count,
        'total_items': items.count(),
    }
    return render(request, 'dashboard/caretaker_analytics.html', context)
