from django.contrib import messages
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required
from notifications.services import notify

from .forms import ComplaintForm, ComplaintPhotoUploadForm, ComplaintResolutionForm, ComplaintRatingForm
from .models import Complaint, ComplaintPhoto


@role_required('student')
def raise_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, student=request.user)
        photo_form = ComplaintPhotoUploadForm(request.POST, request.FILES)
        if form.is_valid() and photo_form.is_valid():
            with transaction.atomic():
                complaint = form.save(commit=False)
                complaint.student = request.user
                complaint.save()

                for f in request.FILES.getlist('photos'):
                    ComplaintPhoto.objects.create(complaint=complaint, image=f)

            caretaker = request.user.block.caretaker if request.user.block else None
            if caretaker:
                notify(caretaker, f'New complaint raised by {request.user.username}: {complaint.category}.', link='/complaints/caretaker-dashboard/')

            messages.success(request, 'Complaint raised successfully.')
            return redirect('complaints:student_dashboard')
    else:
        form = ComplaintForm(student=request.user)
        photo_form = ComplaintPhotoUploadForm()

    return render(request, 'complaints/raise_complaint.html', {'form': form, 'photo_form': photo_form})


@role_required('student')
def student_dashboard(request):
    complaints = Complaint.objects.filter(student=request.user).select_related('category')
    return render(request, 'complaints/student_dashboard.html', {'complaints': complaints})


@role_required('student')
def rate_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id, student=request.user, status=Complaint.Status.RESOLVED)
    if request.method == 'POST':
        form = ComplaintRatingForm(request.POST, instance=complaint)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thanks for your feedback.')
            return redirect('complaints:student_dashboard')
    else:
        form = ComplaintRatingForm(instance=complaint)
    return render(request, 'complaints/rate_complaint.html', {'form': form, 'complaint': complaint})


@role_required('caretaker')
def caretaker_dashboard(request):
    from hostels.models import Block
    managed_blocks = Block.objects.filter(caretaker=request.user)
    complaints = Complaint.objects.filter(
        room__block__in=managed_blocks
    ).exclude(status=Complaint.Status.RESOLVED).select_related('student', 'category', 'room')
    return render(request, 'complaints/caretaker_dashboard.html', {'complaints': complaints})


@role_required('caretaker')
def start_progress(request, complaint_id):
    from hostels.models import Block
    managed_blocks = Block.objects.filter(caretaker=request.user)
    complaint = get_object_or_404(
        Complaint, id=complaint_id, room__block__in=managed_blocks, status=Complaint.Status.OPEN
    )
    complaint.status = Complaint.Status.IN_PROGRESS
    complaint.save(update_fields=['status'])
    notify(complaint.student, f'Your complaint "{complaint.category}" is now being worked on.', link='/complaints/student-dashboard/')
    messages.success(request, 'Complaint marked as In Progress.')
    return redirect('complaints:caretaker_dashboard')


@role_required('caretaker')
def resolve_complaint(request, complaint_id):
    from hostels.models import Block
    managed_blocks = Block.objects.filter(caretaker=request.user)
    complaint = get_object_or_404(Complaint, id=complaint_id, room__block__in=managed_blocks)
    if request.method == 'POST':
        form = ComplaintResolutionForm(request.POST, instance=complaint)
        if form.is_valid():
            from django.utils import timezone
            complaint = form.save(commit=False)
            complaint.status = Complaint.Status.RESOLVED
            complaint.resolved_by = request.user
            complaint.resolved_at = timezone.now()
            complaint.save()

            notify(complaint.student, f'Your complaint "{complaint.category}" has been resolved.', link='/complaints/student-dashboard/')

            messages.success(request, 'Complaint marked resolved.')
            return redirect('complaints:caretaker_dashboard')
    else:
        form = ComplaintResolutionForm(instance=complaint)
    return render(request, 'complaints/resolve_complaint.html', {'form': form, 'complaint': complaint})


@role_required('admin')
def manage_categories(request):
    from .models import ComplaintCategory
    from .forms import ComplaintCategoryForm
    categories = ComplaintCategory.objects.all()
    return render(request, 'complaints/manage_categories.html', {'categories': categories})


@role_required('admin')
def add_category(request):
    from .forms import ComplaintCategoryForm
    if request.method == 'POST':
        form = ComplaintCategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added.')
            return redirect('complaints:manage_categories')
    else:
        form = ComplaintCategoryForm()
    return render(request, 'complaints/category_form.html', {'form': form, 'title': 'Add Category'})


@role_required('admin')
def edit_category(request, category_id):
    from .models import ComplaintCategory
    from .forms import ComplaintCategoryForm
    category = get_object_or_404(ComplaintCategory, id=category_id)
    if request.method == 'POST':
        form = ComplaintCategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category updated.')
            return redirect('complaints:manage_categories')
    else:
        form = ComplaintCategoryForm(instance=category)
    return render(request, 'complaints/category_form.html', {'form': form, 'title': f'Edit {category.name}'})
