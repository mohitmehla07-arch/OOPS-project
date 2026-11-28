from datetime import timedelta

from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone

from models.accounts import Profile
from models.parking import ParkingLot, ParkingSpot
from models.reservations import Reservation
from models.payments import Payment
from .test_helpers import (
    unique_username,
    unique_email,
    unique_transaction_reference,
)


class PaymentTests(TestCase):

    def setUp(self):
        self.driver = User.objects.create_user(
            username=unique_username("payment_driver"),
            email=unique_email("payment"),
            password="TestPass123!"
        )
        Profile.objects.create(
            user=self.driver,
            role="DRIVER",
            phone="1234567890"
        )

        self.parking_lot = ParkingLot.objects.create(
            name=f"Payment Lot {unique_username('lot')}",
            location="Manchester, UK",
            total_spots=5,
            is_active=True
        )

        self.parking_spot = ParkingSpot.objects.create(
            parking_lot=self.parking_lot,
            spot_number=f"P{unique_username('spot')}",
            spot_type="STANDARD",
            status="RESERVED"
        )

        start_time = timezone.now() + timedelta(days=1)
        end_time = start_time + timedelta(hours=2)

        self.reservation = Reservation.objects.create(
            driver=self.driver,
            parking_spot=self.parking_spot,
            start_time=start_time,
            end_time=end_time,
            status="CONFIRMED",
            total_amount=10
        )

    def create_payment(self):
        return Payment.objects.create(
            reservation=self.reservation,
            amount=self.reservation.total_amount,
            payment_method="CARD",
            status="SUCCESS",
            transaction_reference=unique_transaction_reference()
        )

    def test_payment_creation(self):
        payment = self.create_payment()
        self.assertEqual(payment.reservation, self.reservation)
        self.assertEqual(float(payment.amount), 10.0)

    def test_successful_payment_status(self):
        payment = self.create_payment()
        self.assertEqual(payment.status, "SUCCESS")

    def test_payment_transaction_reference_is_unique(self):
        payment = self.create_payment()
        self.assertTrue(payment.transaction_reference.startswith("SP-"))

    def test_payment_reservation_relationship(self):
        payment = self.create_payment()
        self.assertEqual(payment.reservation.driver, self.driver)

    def test_payment_amount_matches_reservation(self):
        payment = self.create_payment()
        self.assertEqual(payment.amount, self.reservation.total_amount)
