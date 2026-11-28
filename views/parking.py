
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from models.parking import ParkingLot, ParkingSpot
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal

from smartparking.forms import ReservationForm
from models.reservations import Reservation
from patterns.strategy import (
    ParkingPriceCalculator,
    HourlyPricing,
    EVPremiumPricing
)
@login_required

@login_required
def create_reservation_view(request):
    if request.method == 'POST':
        selected_spot = request.POST.get('parking_spot')

        form = ReservationForm(
            request.POST,
            selected_spot_id=selected_spot
        )

        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.driver = request.user

            duration = (
                reservation.end_time - reservation.start_time
            ).total_seconds() / 3600

            if reservation.parking_spot.spot_type == 'EV':
                strategy = EVPremiumPricing()
            else:
                strategy = HourlyPricing()

            calculator = ParkingPriceCalculator(strategy)

            reservation.total_amount = calculator.calculate(duration)
            reservation.status = 'CONFIRMED'
            reservation.save()

            messages.success(
                request,
                f'Reservation confirmed! Total charge: £{reservation.total_amount}'
            )

            return redirect(
                'make_payment',
                reservation_id=reservation.id
            )

    else:
        selected_spot = request.GET.get('spot')

        form = ReservationForm(
            initial={'parking_spot': selected_spot},
            selected_spot_id=selected_spot
        )

    return render(
        request,
        'reservations/create_reservation.html',
        {'form': form}
    )


@login_required
def my_reservations_view(request):
    reservations = Reservation.objects.filter(
        driver=request.user
    ).select_related(
        'parking_spot',
        'parking_spot__parking_lot'
    ).order_by('-created_at')

    return render(
        request,
        'reservations/my_reservations.html',
        {'reservations': reservations}
    )


@login_required
def parking_list_view(request):
    parking_lots = ParkingLot.objects.filter(is_active=True).prefetch_related('spots')

    parking_data = []

    for lot in parking_lots:
        spots = lot.spots.all()

        parking_data.append({
            'lot': lot,
            'total': spots.count(),
            'available': spots.filter(status='AVAILABLE').count(),
            'reserved': spots.filter(status='RESERVED').count(),
            'occupied': spots.filter(status='OCCUPIED').count(),
        })

    return render(
        request,
        'parking/parking_list.html',
        {'parking_data': parking_data}
    )

@login_required
def parking_spots_view(request, lot_id):
    parking_lot = get_object_or_404(
        ParkingLot,
        id=lot_id,
        is_active=True
    )

    spots = ParkingSpot.objects.filter(
        parking_lot=parking_lot
    ).order_by('spot_number')

    return render(
        request,
        'parking/parking_spots.html',
        {
            'parking_lot': parking_lot,
            'spots': spots
        }
    )

