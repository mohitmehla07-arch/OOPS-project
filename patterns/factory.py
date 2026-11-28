from models.parking import ParkingSpot


class ParkingSpotFactory:
    @staticmethod
    def create_spot(parking_lot, spot_number, spot_type):
        valid_types = ['STANDARD', 'EV', 'DISABLED']

        if spot_type not in valid_types:
            raise ValueError("Invalid parking spot type.")

        return ParkingSpot.objects.create(
            parking_lot=parking_lot,
            spot_number=spot_number,
            spot_type=spot_type,
            status='AVAILABLE'
        )