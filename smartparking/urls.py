
from django.urls import path
from django.shortcuts import redirect
from views.parking import parking_list_view
from views.parking import parking_spots_view
from views.parking import cancel_reservation_view
from views.attendant import attendant_dashboard_view

from views.accounts import (
    register_view,
    login_view,
    dashboard_view,
    logout_view
)
from views.parking import (
    create_reservation_view,
    my_reservations_view
)
from views.payments import (
    make_payment_view,
    payment_history_view
)
from views.attendant import (
    attendant_dashboard_view,
    attendant_profile_view
)


urlpatterns = [
    path('', lambda request: redirect('login'), name='home'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('logout/', logout_view, name='logout'),

    path('parking/', parking_list_view, name='parking_list'),
    path('parking/<int:lot_id>/spots/', parking_spots_view, name='parking_spots'),
    path('reservations/create/', create_reservation_view, name='create_reservation'),
    path('reservations/my/', my_reservations_view, name='my_reservations'),

    path('payments/<int:reservation_id>/', make_payment_view,name='make_payment'),
    path('payments/my/',payment_history_view,name='payment_history'),
    path('reservations/<int:reservation_id>/cancel/', cancel_reservation_view, name='cancel_reservation'),
    path('attendant/dashboard/', attendant_dashboard_view,name='attendant_dashboard'),
    path('attendant/profile/', attendant_profile_view, name='attendant_profile'),

    
    
]
