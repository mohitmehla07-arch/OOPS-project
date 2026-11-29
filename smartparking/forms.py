
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from models.parking import ParkingSpot
from models.reservations import Reservation
from datetime import timedelta


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=True)

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'password1',
            'password2'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()

        return user



class ReservationForm(forms.ModelForm):

    class Meta:
        model = Reservation
        fields = ['parking_spot', 'start_time', 'end_time']

        widgets = {
            'parking_spot': forms.Select(attrs={
                'class': 'form-select'
            }),
            'start_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),
            'end_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            })
        }

    def expire_old_reservations(self):
        expiry_time = timezone.now() - timedelta(minutes=2)

        Reservation.objects.filter(
            status='PENDING',
            created_at__lte=expiry_time
        ).update(status='EXPIRED')

    def __init__(self, *args, selected_spot_id=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.expire_old_reservations()

        available_spots = ParkingSpot.objects.filter(
            status='AVAILABLE',
            parking_lot__is_active=True
        ).select_related('parking_lot')

        if selected_spot_id:
            available_spots = available_spots.filter(
                id=selected_spot_id
            )

        self.fields['parking_spot'].queryset = available_spots

        self.fields['parking_spot'].label_from_instance = (
            lambda spot: (
                f"{spot.parking_lot.name} - "
                f"{spot.spot_number} "
                f"({spot.get_spot_type_display()})"
            )
        )

    def clean(self):
        cleaned_data = super().clean()

        self.expire_old_reservations()

        spot = cleaned_data.get('parking_spot')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and start_time <= timezone.now():
            self.add_error(
                'start_time',
                'Please select a future date and time.'
            )

        if start_time and end_time and end_time <= start_time:
            self.add_error(
                'end_time',
                'End time must be after start time.'
            )

        if spot and start_time and end_time and end_time > start_time:
            overlapping = Reservation.objects.filter(
                parking_spot=spot,
                status__in=['PENDING', 'CONFIRMED'],
                start_time__lt=end_time,
                end_time__gt=start_time
            )

            if overlapping.exists():
                self.add_error(
                    'parking_spot',
                    'This parking space is already booked for the selected time.'
                )

        return cleaned_data


    
    def __init__(self, *args, selected_spot_id=None, **kwargs):
        super().__init__(*args, **kwargs)

        available_spots = ParkingSpot.objects.filter(
            status='AVAILABLE',
            parking_lot__is_active=True
        ).select_related('parking_lot')

        if selected_spot_id:
            available_spots = available_spots.filter(
                id=selected_spot_id
            )

        self.fields['parking_spot'].queryset = available_spots

        self.fields['parking_spot'].label_from_instance = (
            lambda spot: f"{spot.parking_lot.name} - {spot.spot_number} ({spot.get_spot_type_display()})"
        )


    def clean(self):
        cleaned_data = super().clean()

        spot = cleaned_data.get('parking_spot')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and start_time <= timezone.now():
            self.add_error(
                'start_time',
                'Please select a future date and time.'
            )

        if start_time and end_time and end_time <= start_time:
            self.add_error(
                'end_time',
                'End time must be after start time.'
            )

        if spot and start_time and end_time and end_time > start_time:
            overlapping = Reservation.objects.filter(
                parking_spot=spot,
                status__in=['PENDING', 'CONFIRMED'],
                start_time__lt=end_time,
                end_time__gt=start_time
            )

            if overlapping.exists():
                self.add_error(
                    'parking_spot',
                    'This parking space is already booked for the selected time.'
                )

        return cleaned_data
