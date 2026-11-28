
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from models.parking import ParkingLot, ParkingSpot
from django.shortcuts import render, get_object_or_404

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
