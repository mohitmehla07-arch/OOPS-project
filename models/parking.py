
from django.db import models


class ParkingLot(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    total_spots = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    def available_spots(self):
        return self.spots.filter(status='AVAILABLE').count()

    class Meta:
        app_label = 'smartparking'
        db_table = 'parking_parkinglot'


class ParkingSpot(models.Model):
    SPOT_TYPES = [
        ('STANDARD', 'Standard'),
        ('EV', 'EV Charging'),
        ('DISABLED', 'Disabled'),
    ]

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('RESERVED', 'Reserved'),
        ('OCCUPIED', 'Occupied'),
    ]

    parking_lot = models.ForeignKey(
        'smartparking.ParkingLot',
        on_delete=models.CASCADE,
        related_name='spots'
    )
    spot_number = models.CharField(max_length=20)
    spot_type = models.CharField(
        max_length=20,
        choices=SPOT_TYPES,
        default='STANDARD'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )

    def __str__(self):
        return f"{self.parking_lot.name} - {self.spot_number}"

    def is_available(self):
        return self.status == 'AVAILABLE'

    class Meta:
        app_label = 'smartparking'
        db_table = 'parking_parkingspot'
        constraints = [
            models.UniqueConstraint(
                fields=['parking_lot', 'spot_number'],
                name='unique_spot_per_lot'
            )
        ]
