from functools import wraps

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

from accounts.models import User


# ==========================================
# ROLE MANAGEMENT
# ==========================================

def get_dashboard_url(user):

    if user.is_superuser or user.role == User.Role.SUPERADMIN:
        return "admin_dashboard"

    if user.role == User.Role.DOCTOR:
        return "doctor_dashboard"

    if user.role == User.Role.RECEPTIONIST:
        return "reception_dashboard"

    return "patient_dashboard"


def role_required(*allowed_roles):

    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            if not request.user.is_authenticated:
                raise PermissionDenied

            if (
                request.user.is_superuser
                or request.user.role in allowed_roles
            ):
                return view_func(request, *args, **kwargs)

            raise PermissionDenied

        return wrapper

    return decorator


# ==========================================
# DASHBOARD REDIRECTION
# ==========================================

@login_required
def dashboard_redirect(request):

    return redirect(get_dashboard_url(request.user))


# ==========================================
# SUPER ADMIN DASHBOARD
# ==========================================

@login_required
@role_required(User.Role.SUPERADMIN)
def admin_dashboard(request):

    context = {
        "total_patients": User.objects.filter(
            role=User.Role.PATIENT
        ).count(),

        "total_doctors": User.objects.filter(
            role=User.Role.DOCTOR
        ).count(),

        "total_receptionists": User.objects.filter(
            role=User.Role.RECEPTIONIST
        ).count(),

        "total_staff": User.objects.filter(
            role__in=[
                User.Role.DOCTOR,
                User.Role.RECEPTIONIST,
                User.Role.SUPERADMIN,
            ]
        ).count(),

        "total_users": User.objects.count(),
    }

    return render(
        request,
        "admin/dashboard.html",
        context
    )


# ==========================================
# DOCTOR DASHBOARD
# ==========================================

@login_required
@role_required(User.Role.DOCTOR)
def doctor_dashboard(request):

    context = {
        "user": request.user,
    }

    return render(
        request,
        "doctor/dashboard.html",
        context
    )


# ==========================================
# PATIENT DASHBOARD
# ==========================================

@login_required
@role_required(User.Role.PATIENT)
def patient_dashboard(request):

    context = {
        "user": request.user,
    }

    return render(
        request,
        "patient/dashboard.html",
        context
    )


# ==========================================
# RECEPTIONIST DASHBOARD
# ==========================================

@login_required
@role_required(User.Role.RECEPTIONIST)
def reception_dashboard(request):

    context = {
        "user": request.user,
    }

    return render(
        request,
        "reception/dashboard.html",
        context
    )
