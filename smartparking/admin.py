from django.contrib import admin
from models.accounts import Profile
from models.parking import ParkingLot, ParkingSpot
from models.reservations import Reservation
from models.payments import Payment


admin.site.register(Profile)
admin.site.register(ParkingLot)
admin.site.register(ParkingSpot)
admin.site.register(Reservation)
admin.site.register(Payment)