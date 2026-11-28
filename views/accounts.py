
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm

from smartparking.forms import RegistrationForm
from models.accounts import Profile


def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            Profile.objects.create(
                user=user,
                role='DRIVER',
                phone=form.cleaned_data['phone']
            )

            login(request, user)
            return redirect('dashboard')
    else:
        form = RegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})



def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            profile, created = Profile.objects.get_or_create(
                user=user,
                defaults={'role': 'DRIVER'}
            )

            if profile.role == 'ATTENDANT':
                return redirect('attendant_dashboard')

            elif profile.role == 'ADMIN':
                return redirect('admin:index')

            return redirect('dashboard')

        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})



@login_required
def dashboard_view(request):
    profile, created = Profile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'DRIVER'}
    )

    return render(
        request,
        'accounts/dashboard.html',
        {'profile': profile}
    )


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return redirect('dashboard')
