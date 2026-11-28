from threading import Lock
from models.parking import ParkingLot, ParkingSpot


class ParkingSystem:

    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ParkingSystem, cls).__new__(cls)

        return cls._instance

    def get_available_spots(self, parking_lot_id=None):
        spots = ParkingSpot.objects.filter(
            status='AVAILABLE'
        ).select_related('parking_lot')

        if parking_lot_id:
            spots = spots.filter(parking_lot_id=parking_lot_id)

        return spots

    def get_all_parking_lots(self):
        return ParkingLot.objects.filter(is_active=True)

parking_system = ParkingSystem()