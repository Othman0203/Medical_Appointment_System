from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .models import User
from .forms import PatientRegistrationForm


def get_dashboard_url(user):

    if user.is_superuser or user.role == User.Role.SUPERADMIN:
        return "admin_dashboard"

    if user.role == User.Role.DOCTOR:
        return "doctor_dashboard"

    if user.role == User.Role.RECEPTIONIST:
        return "reception_dashboard"

    return "patient_dashboard"


def login_view(request):

    if request.user.is_authenticated:
        return redirect(get_dashboard_url(request.user))

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_active:

            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            return redirect(get_dashboard_url(user))

        messages.error(
            request,
            "Invalid username or password, or your account is disabled."
        )

    return render(request, "accounts/login.html")


def register_view(request):

    if request.user.is_authenticated:
        return redirect(get_dashboard_url(request.user))

    if request.method == "POST":

        form = PatientRegistrationForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Your patient account has been created successfully. Please sign in."
            )

            return redirect("login")

    else:
        form = PatientRegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


@login_required
def account_home(request):

    return redirect(get_dashboard_url(request.user))


@login_required
@require_POST
def logout_view(request):

    logout(request)

    messages.success(
        request,
        "You have been logged out successfully."
    )

    return redirect("login")
