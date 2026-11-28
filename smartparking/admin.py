from django.contrib import admin
from models.accounts import Profile
from models.parking import ParkingLot, ParkingSpot
from models.reservations import Reservation
from models.payments import Payment
from patterns.factory import ParkingSpotFactory


admin.site.register(Profile)
admin.site.register(ParkingLot)


@admin.register(ParkingSpot)
class ParkingSpotAdmin(admin.ModelAdmin):

    def save_model(self, request, obj, form, change):
        if not change:
            created_spot = ParkingSpotFactory.create_spot(
                parking_lot=obj.parking_lot,
                spot_number=obj.spot_number,
                spot_type=obj.spot_type
            )

            obj.pk = created_spot.pk
            obj._state.adding = False
            obj._state.db = created_spot._state.db
            obj.refresh_from_db()
        else:
            super().save_model(request, obj, form, change)


admin.site.register(Reservation)
admin.site.register(Payment)