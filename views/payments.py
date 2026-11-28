
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from uuid import uuid4

from models.reservations import Reservation
from models.payments import Payment


@login_required
def make_payment_view(request, reservation_id):
    reservation = get_object_or_404(
        Reservation,
        id=reservation_id,
        driver=request.user
    )

    if reservation.status != 'CONFIRMED':
        messages.error(request, 'This reservation cannot be paid for.')
        return redirect('my_reservations')

    existing_payment = Payment.objects.filter(
        reservation=reservation,
        status='SUCCESS'
    ).first()

    if existing_payment:
        messages.info(request, 'This reservation has already been paid.')
        return redirect('payment_history')

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        if payment_method not in ['CARD', 'ONLINE']:
            messages.error(request, 'Please select a valid payment method.')
            return redirect('make_payment', reservation_id=reservation.id)

        with transaction.atomic():
            payment, created = Payment.objects.get_or_create(
                reservation=reservation,
                defaults={
                    'amount': reservation.total_amount,
                    'payment_method': payment_method,
                    'status': 'SUCCESS',
                    'transaction_reference': f"SP-{uuid4().hex[:12].upper()}"
                }
            )

            if not created and payment.status != 'SUCCESS':
                payment.amount = reservation.total_amount
                payment.payment_method = payment_method
                payment.status = 'SUCCESS'
                payment.transaction_reference = (
                    f"SP-{uuid4().hex[:12].upper()}"
                )
                payment.save()

        messages.success(request, 'Payment completed successfully!')
        return redirect('payment_history')

    return render(
        request,
        'payments/make_payment.html',
        {'reservation': reservation}
    )


@login_required
def payment_history_view(request):
    payments = Payment.objects.filter(
        reservation__driver=request.user
    ).select_related(
        'reservation',
        'reservation__parking_spot',
        'reservation__parking_spot__parking_lot'
    ).order_by('-created_at')

    return render(
        request,
        'payments/payment_history.html',
        {'payments': payments}
    )
