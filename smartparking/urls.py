
from django.urls import path
from django.shortcuts import redirect
from views.parking import parking_list_view
from views.parking import parking_spots_view

from views.accounts import (
    register_view,
    login_view,
    dashboard_view,
    logout_view
)


urlpatterns = [
    path('', lambda request: redirect('login'), name='home'),
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('logout/', logout_view, name='logout'),

    path('parking/', parking_list_view, name='parking_list'),
    path('parking/<int:lot_id>/spots/', parking_spots_view, name='parking_spots'),
]
