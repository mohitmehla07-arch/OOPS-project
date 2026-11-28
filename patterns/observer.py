from datetime import timedelta
from django.utils import timezone
from models.reservations import Reservation


class ParkingObserver:
    def update(self, message):
        raise NotImplementedError("Subclasses must implement update().")


class DriverNotificationObserver(ParkingObserver):
    def update(self, message):
        print(f"DRIVER NOTIFICATION: {message}")


class ParkingSubject:
    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, message):
        for observer in self._observers:
            observer.update(message)


class ParkingNotificationManager(ParkingSubject):
    def notify_availability_changed(self, spot_number, status):
        self.notify(f"Parking spot {spot_number} is now {status}.")

    def notify_reservation_expiring(self, reservation):
        self.notify(
            f"Reservation #{reservation.id} will expire at "
            f"{reservation.end_time.strftime('%Y-%m-%d %H:%M')}."
        )

    def check_expiring_reservations(self):
        current_time = timezone.now()
        upcoming_time = current_time + timedelta(minutes=15)

        reservations = Reservation.objects.filter(
            status='CONFIRMED',
            end_time__gt=current_time,
            end_time__lte=upcoming_time
        )

        for reservation in reservations:
            self.notify(
                f"Your reservation #{reservation.id} is expiring soon."
            )


notification_manager = ParkingNotificationManager()
notification_manager.attach(DriverNotificationObserver())