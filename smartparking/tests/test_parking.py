from django.test import TestCase

from models.parking import ParkingLot
from .test_helpers import unique_username


class ParkingTests(TestCase):

    def setUp(self):
        self.lot_name = f"Test Lot {unique_username('lot')}"
        self.parking_lot = ParkingLot.objects.create(
            name=self.lot_name,
            location="Manchester, UK",
            total_spots=5,
            is_active=True
        )

    def test_parking_lot_creation(self):
        self.assertEqual(self.parking_lot.name, self.lot_name)
        self.assertEqual(self.parking_lot.location, "Manchester, UK")
        self.assertEqual(self.parking_lot.total_spots, 5)

    def test_parking_lot_is_active(self):
        self.assertTrue(self.parking_lot.is_active)

    def test_parking_lot_available_spots_without_spots(self):
        self.assertEqual(self.parking_lot.available_spots(), 0)

    def test_parking_lot_deactivation(self):
        self.parking_lot.is_active = False
        self.parking_lot.save()
        self.parking_lot.refresh_from_db()
        self.assertFalse(self.parking_lot.is_active)
