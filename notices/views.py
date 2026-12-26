from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from accounts.decorators import role_required

from .forms import NoticeForm
from .models import Notice


@role_required('admin', 'warden')
def post_notice(request):
    if request.method == 'POST':
        form = NoticeForm(request.POST)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.posted_by = request.user
            notice.save()
            messages.success(request, 'Notice posted.')
            return redirect('notices:notice_list')
    else:
        form = NoticeForm()
    return render(request, 'notices/post_notice.html', {'form': form})


@login_required
def notice_list(request):
    from django.db.models import Q
    from django.utils import timezone

    notices = Notice.objects.filter(
        Q(hostel__isnull=True) | Q(hostel=request.user.hostel)
    ).filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now())
    ).select_related('posted_by')

    return render(request, 'notices/notice_list.html', {'notices': notices})
