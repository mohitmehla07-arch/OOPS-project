from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse

from models.accounts import Profile
from .test_helpers import unique_username, unique_email


class AccountTests(TestCase):

    def setUp(self):
        self.client = Client()

        self.driver = User.objects.create_user(
            username=unique_username("driver"),
            email=unique_email("driver"),
            password="TestPass123!"
        )
        Profile.objects.create(
            user=self.driver,
            role="DRIVER",
            phone="1234567890"
        )

        self.attendant = User.objects.create_user(
            username=unique_username("attendant"),
            email=unique_email("attendant"),
            password="TestPass123!"
        )
        Profile.objects.create(
            user=self.attendant,
            role="ATTENDANT",
            phone="1234567891"
        )

    def test_driver_profile_creation(self):
        self.assertEqual(self.driver.profile.role, "DRIVER")

    def test_attendant_profile_creation(self):
        self.assertEqual(self.attendant.profile.role, "ATTENDANT")

    def test_valid_driver_login(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": self.driver.username,
                "password": "TestPass123!"
            }
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            self.driver.id
        )

    def test_invalid_login(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": self.driver.username,
                "password": "WrongPassword!"
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_driver_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_authenticated_driver_dashboard(self):
        self.client.force_login(self.driver)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
