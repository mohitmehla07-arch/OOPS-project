
from django.db import models
from django.contrib.auth.models import User


class Reservation(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
        ('EXPIRED', 'Expired'),
    ]

    driver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    parking_spot = models.ForeignKey(
        'smartparking.ParkingSpot',
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reservation #{self.id} - {self.driver.username}"

    class Meta:
        app_label = 'smartparking'
        db_table = 'reservations_reservation'
