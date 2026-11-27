from threading import Lock
from .models import ParkingLot, ParkingSpot


class ParkingSystem:

    _instance = None
    _lock = Lock()

    def __new__(cls):
        # Create only one instance of ParkingSystem.
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ParkingSystem, cls).__new__(cls)

        return cls._instance

    def get_available_spots(self, parking_lot_id=None):
        # Retrieve all available parking spots.
        spots = ParkingSpot.objects.filter(
            status='AVAILABLE'
        ).select_related('parking_lot')

        if parking_lot_id:
            spots = spots.filter(parking_lot_id=parking_lot_id)

        return spots

    def get_all_parking_lots(self):
        # Retrieve all active parking lots.
        return ParkingLot.objects.filter(is_active=True)


# Create the central system instance.
parking_system = ParkingSystem()