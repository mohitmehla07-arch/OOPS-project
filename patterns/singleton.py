
from threading import Lock
from datetime import timedelta

from django.utils import timezone
from django.db import transaction

from models.parking import ParkingLot, ParkingSpot
from models.reservations import Reservation


class ParkingSystem:

    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ParkingSystem, cls).__new__(cls)

        return cls._instance

    def update_reservation_statuses(self):
        current_time = timezone.now()
        expiry_time = current_time - timedelta(minutes=2)

        with transaction.atomic():
            expired_reservations = Reservation.objects.filter(
                status='PENDING',
                created_at__lte=expiry_time
            )

            completed_reservations = Reservation.objects.filter(
                status='CONFIRMED',
                end_time__lte=current_time
            )

            affected_spot_ids = set(
                expired_reservations.values_list(
                    'parking_spot_id',
                    flat=True
                )
            )

            affected_spot_ids.update(
                completed_reservations.values_list(
                    'parking_spot_id',
                    flat=True
                )
            )

            expired_reservations.update(status='EXPIRED')
            completed_reservations.update(status='COMPLETED')

            for spot_id in affected_spot_ids:
                spot = ParkingSpot.objects.select_for_update().get(
                    id=spot_id
                )

                if spot.status == 'OCCUPIED':
                    continue

                active_reservations = Reservation.objects.filter(
                    parking_spot=spot,
                    status='CONFIRMED',
                    end_time__gt=current_time
                )

                new_status = (
                    'RESERVED'
                    if active_reservations.exists()
                    else 'AVAILABLE'
                )

                if spot.status != new_status:
                    spot.status = new_status
                    spot.save(update_fields=['status'])

    def expire_pending_reservations(self):
        self.update_reservation_statuses()

    def get_available_spots(
        self,
        parking_lot_id=None,
        start_time=None,
        end_time=None
    ):
        self.update_reservation_statuses()

        if start_time and end_time:
            spots = ParkingSpot.objects.filter(
                status__in=['AVAILABLE', 'RESERVED']
            ).select_related('parking_lot')

            overlapping_reservations = Reservation.objects.filter(
                status__in=['PENDING', 'CONFIRMED'],
                start_time__lt=end_time,
                end_time__gt=start_time
            )

            spots = spots.exclude(
                id__in=overlapping_reservations.values_list(
                    'parking_spot_id',
                    flat=True
                )
            )

        else:
            spots = ParkingSpot.objects.filter(
                status='AVAILABLE'
            ).select_related('parking_lot')

        if parking_lot_id:
            spots = spots.filter(
                parking_lot_id=parking_lot_id
            )

        return spots

    def get_all_parking_lots(self):
        self.update_reservation_statuses()

        return ParkingLot.objects.filter(is_active=True)


parking_system = ParkingSystem()
