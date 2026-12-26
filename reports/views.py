from datetime import datetime

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, redirect

from accounts.decorators import role_required
from hostels.models import Hostel

from .services import MODULES, get_module, get_report_sections, get_all_sections


def _parse_date(value):
    return datetime.strptime(value, '%Y-%m-%d').date() if value else None


def _resolve_scope(request):
    from_date = _parse_date(request.GET.get('from_date'))
    to_date = _parse_date(request.GET.get('to_date'))

    if request.user.role == 'warden':
        hostel = request.user.hostel
    else:
        hostel_id = request.GET.get('hostel_id')
        hostel = Hostel.objects.filter(id=hostel_id).first() if hostel_id else None

    return from_date, to_date, hostel


@role_required('admin', 'warden')
def reports_home(request):
    return render(request, 'reports/home.html', {'modules': MODULES})


@role_required('admin', 'warden')
def combined_report_view(request):
    from_date, to_date, hostel = _resolve_scope(request)
    hostels = Hostel.objects.all() if request.user.role == 'admin' else None

    sections = None
    if from_date and to_date:
        if from_date > to_date:
            messages.error(request, '"From" date must be before "To" date.')
        else:
            sections = get_all_sections(from_date=from_date, to_date=to_date, hostel=hostel)

    return render(request, 'reports/report.html', {
        'module': {'slug': 'all', 'label': 'All Modules (Combined)'},
        'is_combined': True,
        'hostels': hostels,
        'from_date': request.GET.get('from_date', ''),
        'to_date': request.GET.get('to_date', ''),
        'selected_hostel_id': request.GET.get('hostel_id', ''),
        'sections': sections,
    })


@role_required('admin', 'warden')
def combined_report_pdf(request):
    from_date, to_date, hostel = _resolve_scope(request)
    if not (from_date and to_date) or from_date > to_date:
        messages.error(request, 'Pick a valid date range first.')
        return redirect('reports:combined_report')

    sections = get_all_sections(from_date=from_date, to_date=to_date, hostel=hostel)

    from .pdf import build_report_pdf
    hostel_label = hostel.name if hostel else 'All Hostels'
    pdf_buffer = build_report_pdf(
        title='All Modules (Combined)', from_date=from_date, to_date=to_date,
        hostel_label=hostel_label, sections=sections,
    )

    filename = f'combined_report_{from_date}_{to_date}.pdf'
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@role_required('admin', 'warden')
def report_view(request, module_slug):
    module = get_module(module_slug)
    if module is None:
        messages.error(request, 'Unknown report.')
        return redirect('reports:home')

    from_date, to_date, hostel = _resolve_scope(request)
    hostels = Hostel.objects.all() if request.user.role == 'admin' else None

    sections = None
    if from_date and to_date:
        if from_date > to_date:
            messages.error(request, '"From" date must be before "To" date.')
        else:
            sections = get_report_sections(module_slug, from_date=from_date, to_date=to_date, hostel=hostel)

    return render(request, 'reports/report.html', {
        'module': module,
        'hostels': hostels,
        'from_date': request.GET.get('from_date', ''),
        'to_date': request.GET.get('to_date', ''),
        'selected_hostel_id': request.GET.get('hostel_id', ''),
        'sections': sections,
    })


@role_required('admin', 'warden')
def report_pdf(request, module_slug):
    module = get_module(module_slug)
    if module is None:
        messages.error(request, 'Unknown report.')
        return redirect('reports:home')

    from_date, to_date, hostel = _resolve_scope(request)
    if not (from_date and to_date) or from_date > to_date:
        messages.error(request, 'Pick a valid date range first.')
        return redirect('reports:report', module_slug=module_slug)

    sections = get_report_sections(module_slug, from_date=from_date, to_date=to_date, hostel=hostel)

    from .pdf import build_report_pdf
    hostel_label = hostel.name if hostel else 'All Hostels'
    pdf_buffer = build_report_pdf(
        title=module['label'], from_date=from_date, to_date=to_date,
        hostel_label=hostel_label, sections=sections,
    )

    filename = f'{module_slug}_report_{from_date}_{to_date}.pdf'
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
