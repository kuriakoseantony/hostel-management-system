from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import role_required

from .forms import MockCardPaymentForm
from .models import FeeBill, Payment
from .services import submit_mock_payment, verify_payment, BillingError


@role_required('student')
def student_dashboard(request):
    bills = FeeBill.objects.filter(student=request.user)
    return render(request, 'billing/student_dashboard.html', {'bills': bills})


@role_required('student')
def pay_bill(request, bill_id):
    bill = get_object_or_404(FeeBill, id=bill_id, student=request.user, status=FeeBill.Status.UNPAID)
    if request.method == 'POST':
        form = MockCardPaymentForm(request.POST)
        if form.is_valid():
            try:
                submit_mock_payment(bill=bill, student=request.user, card_number=form.cleaned_data['card_number'])
                messages.success(request, 'Payment submitted. It will appear as Paid once your Warden verifies it.')
                return redirect('billing:student_dashboard')
            except BillingError as e:
                messages.error(request, str(e))
    else:
        form = MockCardPaymentForm()
    return render(request, 'billing/pay_bill.html', {'bill': bill, 'form': form})


@role_required('student')
def receipt(request, bill_id):
    bill = get_object_or_404(FeeBill, id=bill_id, student=request.user, status=FeeBill.Status.PAID)
    return render(request, 'billing/receipt.html', {'bill': bill, 'payment': bill.payment})


@role_required('student')
def receipt_pdf(request, bill_id):
    from .pdf import build_receipt_pdf

    bill = get_object_or_404(FeeBill, id=bill_id, student=request.user, status=FeeBill.Status.PAID)
    pdf_buffer = build_receipt_pdf(bill=bill, payment=bill.payment)

    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{bill.payment.receipt_no}.pdf"'
    return response


@role_required('warden')
def warden_dashboard(request):
    pending_payments = Payment.objects.filter(
        bill__student__hostel__warden=request.user,
        verified_at__isnull=True,
    ).select_related('bill', 'bill__student')
    return render(request, 'billing/warden_dashboard.html', {'pending_payments': pending_payments})


@role_required('warden')
def verify_payment_view(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id, bill__student__hostel__warden=request.user)
    if request.method == 'POST':
        try:
            verify_payment(payment=payment, warden=request.user)
            messages.success(request, f'Payment verified for {payment.bill.student}.')
        except BillingError as e:
            messages.error(request, str(e))
    return redirect('billing:warden_dashboard')
