from django.contrib import messages
from django.shortcuts import render, redirect,get_object_or_404
from django.db.models import Sum
from billing.models import FeeBill
from accounts.decorators import role_required
from accounts.models import User

from .forms import StudentAdmissionForm, BedAllotmentForm
from .models import RoomAllotment
from .services import allot_bed, AllotmentError


@role_required('admin')
def admit_student(request):
    if request.method == 'POST':
        form = StudentAdmissionForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'{student.username} admitted successfully. Awaiting bed allotment by a Warden.')
            return redirect('allotment:admin_dashboard')
    else:
        form = StudentAdmissionForm()

    return render(request, 'allotment/admit_student.html', {'form': form})


@role_required('warden')
def allot_bed_view(request):
    if request.method == 'POST':
        form = BedAllotmentForm(request.POST)
        if form.is_valid():
            try:
                allotment = allot_bed(
                    student=form.cleaned_data['student'],
                    bed_id=form.cleaned_data['bed'].id,
                    warden=request.user,
                )
                messages.success(request, f'{allotment.student} allotted to {allotment.bed} successfully.')
                return redirect('allotment:warden_dashboard')
            except AllotmentError as e:
                messages.error(request, str(e))
    else:
        form = BedAllotmentForm()

    return render(request, 'allotment/allot_bed.html', {'form': form})


@role_required('admin')
def admin_dashboard(request):
    allotted_ids = RoomAllotment.objects.filter(status=RoomAllotment.Status.ACTIVE).values_list('student_id', flat=True)
    unallotted_students = User.objects.filter(role=User.Role.STUDENT).exclude(id__in=allotted_ids)

    revenue_collected = FeeBill.objects.filter(status=FeeBill.Status.PAID).aggregate(total=Sum('total_amount'))['total'] or 0
    pending_bills = FeeBill.objects.exclude(status=FeeBill.Status.PAID).count()

    context = {
        'total_students': User.objects.filter(role=User.Role.STUDENT).count(),
        'unallotted_students': unallotted_students,
        'unallotted_count': unallotted_students.count(),
        'revenue_collected': revenue_collected,
        'pending_bills': pending_bills,
    }
    return render(request, 'allotment/admin_dashboard.html', context)


@role_required('warden')
def warden_dashboard(request):
    recent_allotments = RoomAllotment.objects.filter(
        allotted_by=request.user
    ).select_related('student', 'bed', 'bed__room')[:10]

    context = {'recent_allotments': recent_allotments}
    return render(request, 'allotment/warden_dashboard.html', context)

def student_list(request):
    from billing.models import FeeBill
    from complaints.models import Complaint
    from leave.models import LeaveApplication
    from django.db.models import Q

    search = request.GET.get('q', '').strip()
    students = User.objects.filter(role=User.Role.STUDENT, hostel__warden=request.user).select_related('block')
    if search:
        students = students.filter(Q(username__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search))

    student_rows = []
    for student in students:
        has_unpaid = FeeBill.objects.filter(student=student, status__in=[FeeBill.Status.UNPAID, FeeBill.Status.PENDING_VERIFICATION]).exists()
        has_open_complaint = Complaint.objects.filter(student=student, status__in=[Complaint.Status.OPEN, Complaint.Status.IN_PROGRESS, Complaint.Status.ESCALATED]).exists()
        has_overdue_leave = LeaveApplication.objects.filter(student=student, status=LeaveApplication.Status.OVERDUE).exists()
        student_rows.append({'student': student, 'has_unpaid': has_unpaid, 'has_open_complaint': has_open_complaint, 'has_overdue_leave': has_overdue_leave})

    return render(request, 'allotment/student_list.html', {'student_rows': student_rows, 'search': search})


def student_profile(request, student_id):
    from allotment.models import RoomAllotment
    from billing.models import FeeBill
    from complaints.models import Complaint
    from leave.models import LeaveApplication
    from decimal import Decimal

    student = get_object_or_404(User, id=student_id, role=User.Role.STUDENT, hostel__warden=request.user)
    current_allotment = RoomAllotment.objects.filter(student=student, status=RoomAllotment.Status.ACTIVE).select_related('bed__room__block').first()
    complaints = Complaint.objects.filter(student=student).select_related('category')
    leaves = LeaveApplication.objects.filter(student=student)
    bills = FeeBill.objects.filter(student=student)
    unpaid_bills = bills.filter(status__in=[FeeBill.Status.UNPAID, FeeBill.Status.PENDING_VERIFICATION])
    outstanding_total = sum((b.total_amount for b in unpaid_bills), start=Decimal('0'))

    context = {
        'student': student, 'current_allotment': current_allotment, 'complaints': complaints, 'leaves': leaves, 'bills': bills,
        'open_complaint_count': complaints.filter(status__in=[Complaint.Status.OPEN, Complaint.Status.IN_PROGRESS, Complaint.Status.ESCALATED]).count(),
        'unpaid_bill_count': bills.filter(status__in=[FeeBill.Status.UNPAID, FeeBill.Status.PENDING_VERIFICATION]).count(),
        'overdue_leave_count': leaves.filter(status=LeaveApplication.Status.OVERDUE).count(),
        'outstanding_total': outstanding_total,
    }
    return render(request, 'allotment/student_profile.html', context)
