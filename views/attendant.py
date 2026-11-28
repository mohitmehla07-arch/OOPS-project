
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q

from models.parking import ParkingLot, ParkingSpot


@login_required
def attendant_dashboard_view(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'ATTENDANT':
        messages.error(request, 'You are not authorised to access this page.')
        return redirect('dashboard')

    parking_lots = ParkingLot.objects.filter(
        is_active=True
    ).annotate(
        total=Count('spots'),
        available=Count('spots', filter=Q(spots__status='AVAILABLE')),
        reserved=Count('spots', filter=Q(spots__status='RESERVED')),
        occupied=Count('spots', filter=Q(spots__status='OCCUPIED'))
    )

    total_spaces = sum(lot.total for lot in parking_lots)
    available_spaces = sum(lot.available for lot in parking_lots)
    reserved_spaces = sum(lot.reserved for lot in parking_lots)
    occupied_spaces = sum(lot.occupied for lot in parking_lots)

    occupancy = (
        round((occupied_spaces + reserved_spaces) / total_spaces * 100, 1)
        if total_spaces else 0
    )

    return render(request, 'attendant/dashboard.html', {
        'parking_lots': parking_lots,
        'total_spaces': total_spaces,
        'available_spaces': available_spaces,
        'reserved_spaces': reserved_spaces,
        'occupied_spaces': occupied_spaces,
        'occupancy': occupancy,
    })


@login_required
def attendant_profile_view(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'ATTENDANT':
        messages.error(request, 'You are not authorised to access this page.')
        return redirect('dashboard')

    return render(
        request,
        'attendant/profile.html',
        {'profile': request.user.profile}
    )
