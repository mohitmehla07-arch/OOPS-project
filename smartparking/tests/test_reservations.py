from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone

from models.accounts import Profile
from models.parking import ParkingLot, ParkingSpot
from models.reservations import Reservation
from .test_helpers import unique_username, unique_email


class ReservationTests(TestCase):

    def setUp(self):
        self.driver = User.objects.create_user(
            username=unique_username("reservation_driver"),
            email=unique_email("reservation"),
            password="TestPass123!"
        )
        Profile.objects.create(
            user=self.driver,
            role="DRIVER",
            phone="1234567890"
        )

        self.parking_lot = ParkingLot.objects.create(
            name=f"Reservation Lot {unique_username('lot')}",
            location="Manchester, UK",
            total_spots=5,
            is_active=True
        )

        self.parking_spot = ParkingSpot.objects.create(
            parking_lot=self.parking_lot,
            spot_number=f"R{unique_username('spot')}",
            spot_type="STANDARD",
            status="AVAILABLE"
        )

        self.start_time = timezone.now() + timedelta(days=1)
        self.end_time = self.start_time + timedelta(hours=2)

    def create_reservation(self):
        return Reservation.objects.create(
            driver=self.driver,
            parking_spot=self.parking_spot,
            start_time=self.start_time,
            end_time=self.end_time,
            status="CONFIRMED",
            total_amount=10
        )

    def test_reservation_creation(self):
        reservation = self.create_reservation()
        self.assertEqual(reservation.driver, self.driver)
        self.assertEqual(reservation.parking_spot, self.parking_spot)
        self.assertEqual(reservation.status, "CONFIRMED")

    def test_reservation_amount(self):
        reservation = self.create_reservation()
        self.assertEqual(float(reservation.total_amount), 10.0)

    def test_reservation_cancellation_status(self):
        reservation = self.create_reservation()
        reservation.status = "CANCELLED"
        reservation.save()
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, "CANCELLED")

    def test_reservation_belongs_to_correct_driver(self):
        reservation = self.create_reservation()
        self.assertEqual(reservation.driver, self.driver)

    def test_reservation_time_difference(self):
        reservation = self.create_reservation()
        self.assertEqual(
            reservation.end_time - reservation.start_time,
            timedelta(hours=2)
        )
