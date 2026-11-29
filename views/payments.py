
from datetime import timedelta
from uuid import uuid4

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from models.reservations import Reservation
from models.payments import Payment
from models.parking import ParkingSpot
from patterns.observer import notification_manager


@login_required
def make_payment_view(request, reservation_id):
    reservation = get_object_or_404(
        Reservation,
        id=reservation_id,
        driver=request.user
    )

    if reservation.status not in ['PENDING', 'CONFIRMED']:
        messages.error(
            request,
            'This reservation cannot be paid for.'
        )
        return redirect('my_reservations')

    existing_payment = Payment.objects.filter(
        reservation=reservation,
        status='SUCCESS'
    ).first()

    if existing_payment:
        messages.info(
            request,
            'This reservation has already been paid.'
        )
        return redirect('payment_history')

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        if payment_method not in ['CARD', 'ONLINE']:
            messages.error(
                request,
                'Please select a valid payment method.'
            )
            return redirect(
                'make_payment',
                reservation_id=reservation.id
            )

        with transaction.atomic():
            reservation = Reservation.objects.select_for_update().get(
                id=reservation_id,
                driver=request.user
            )

            if reservation.status not in ['PENDING', 'CONFIRMED']:
                messages.error(
                    request,
                    'This reservation has expired or is no longer valid.'
                )
                return redirect('my_reservations')

            if (
                reservation.status == 'PENDING'
                and reservation.created_at <= timezone.now() - timedelta(minutes=2)
            ):
                reservation.status = 'EXPIRED'
                reservation.save(update_fields=['status'])

                messages.error(
                    request,
                    'Your payment time has expired. Please make a new reservation.'
                )
                return redirect('my_reservations')

            spot = ParkingSpot.objects.select_for_update().get(
                id=reservation.parking_spot_id
            )

            other_reservations = Reservation.objects.filter(
                parking_spot=spot,
                status__in=['PENDING', 'CONFIRMED'],
                start_time__lt=reservation.end_time,
                end_time__gt=reservation.start_time
            ).exclude(id=reservation.id)

            if other_reservations.exists():
                messages.error(
                    request,
                    'This parking space is no longer available for your selected time.'
                )
                return redirect('my_reservations')

            if reservation.status == 'PENDING' and spot.status != 'AVAILABLE':
                messages.error(
                    request,
                    'This parking spot is currently unavailable.'
                )
                return redirect('my_reservations')

            payment, created = Payment.objects.get_or_create(
                reservation=reservation,
                defaults={
                    'amount': reservation.total_amount,
                    'payment_method': payment_method,
                    'status': 'SUCCESS',
                    'transaction_reference': (
                        f"SP-{uuid4().hex[:12].upper()}"
                    )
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

            reservation.status = 'CONFIRMED'
            reservation.save(update_fields=['status'])

            spot.status = 'RESERVED'
            spot.save(update_fields=['status'])

            notification_manager.notify_availability_changed(
                spot.spot_number,
                spot.status
            )

        messages.success(
            request,
            'Payment completed successfully! Your reservation is confirmed.'
        )

        return redirect('my_reservations')

    if (
        reservation.status == 'PENDING'
        and reservation.created_at <= timezone.now() - timedelta(minutes=2)
    ):
        reservation.status = 'EXPIRED'
        reservation.save(update_fields=['status'])

        messages.error(
            request,
            'Your payment time has expired. Please make a new reservation.'
        )
        return redirect('my_reservations')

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
