from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from models.accounts import Profile
from models.parking import ParkingLot, ParkingSpot
from .test_helpers import unique_username, unique_email


class AttendantTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.attendant = User.objects.create_user(
            username=unique_username("attendant"),
            email=unique_email("attendant"),
            password="TestPass123!"
        )
        Profile.objects.create(
            user=self.attendant,
            role="ATTENDANT",
            phone="1234567890"
        )

        self.driver = User.objects.create_user(
            username=unique_username("driver"),
            email=unique_email("driver"),
            password="TestPass123!"
        )
        Profile.objects.create(
            user=self.driver,
            role="DRIVER",
            phone="1234567891"
        )

        self.parking_lot = ParkingLot.objects.create(
            name=f"Attendant Lot {unique_username('lot')}",
            location="Manchester, UK",
            total_spots=3,
            is_active=True
        )

        for number, status in enumerate(
            ["AVAILABLE", "RESERVED", "OCCUPIED"], start=1
        ):
            ParkingSpot.objects.create(
                parking_lot=self.parking_lot,
                spot_number=f"A{number}-{unique_username('spot')}",
                spot_type="STANDARD",
                status=status
            )

    def test_attendant_dashboard_access(self):
        self.client.force_login(self.attendant)
        response = self.client.get(reverse("attendant_dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_driver_cannot_access_attendant_dashboard(self):
        self.client.force_login(self.driver)
        response = self.client.get(reverse("attendant_dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_attendant_profile_access(self):
        self.client.force_login(self.attendant)
        response = self.client.get(reverse("attendant_profile"))
        self.assertEqual(response.status_code, 200)

    def test_driver_cannot_access_attendant_profile(self):
        self.client.force_login(self.driver)
        response = self.client.get(reverse("attendant_profile"))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_displays_parking_lot(self):
        self.client.force_login(self.attendant)
        response = self.client.get(reverse("attendant_dashboard"))
        self.assertContains(response, self.parking_lot.name)

    def test_dashboard_displays_occupancy_labels(self):
        self.client.force_login(self.attendant)
        response = self.client.get(reverse("attendant_dashboard"))
        self.assertContains(response, "Available")
        self.assertContains(response, "Reserved")
        self.assertContains(response, "Occupied")
