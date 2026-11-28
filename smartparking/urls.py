
from django.urls import path
from django.shortcuts import redirect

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
]
