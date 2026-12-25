from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.shortcuts import render, redirect
from django.utils.dateparse import parse_date

from accounts.models import User
from .models import PatientProfile


@login_required
def patient_profile(request):
    if request.user.role != User.Role.PATIENT:
        return redirect("dashboard_redirect")

    profile, created = PatientProfile.objects.get_or_create(
        user=request.user,
        defaults={
            "date_of_birth": date(2000, 1, 1),
            "gender": PatientProfile.Gender.OTHER,
            "cin": f"TEMP-{request.user.pk}",
            "address": "",
            "is_profile_complete": False,
        }
    )

    if request.method == "POST":
        date_value = request.POST.get("date_of_birth", "").strip()
        gender = request.POST.get("gender", "").strip()
        cin = request.POST.get("cin", "").strip().upper()
        address = request.POST.get("address", "").strip()
        emergency_contact = request.POST.get("emergency_contact", "").strip()
        blood_group = request.POST.get("blood_group", "UNKNOWN").strip()
        allergies = request.POST.get("allergies", "").strip()
        chronic_diseases = request.POST.get("chronic_diseases", "").strip()
        medical_notes = request.POST.get("medical_notes", "").strip()

        parsed_date = parse_date(date_value)
        errors = []

        if not parsed_date:
            errors.append("Please enter a valid date of birth.")
        elif parsed_date >= date.today():
            errors.append("Date of birth must be in the past.")

        valid_genders = [value for value, label in PatientProfile.Gender.choices]
        if gender not in valid_genders:
            errors.append("Please select a valid gender.")

        if not cin or cin.startswith("TEMP-"):
            errors.append("Please enter a valid CIN.")

        if not address:
            errors.append("Address is required.")

        valid_blood_groups = [
            value for value, label in PatientProfile.BloodGroup.choices
        ]
        if blood_group not in valid_blood_groups:
            errors.append("Please select a valid blood group.")

        # Keep submitted values when the form has errors.
        if parsed_date:
            profile.date_of_birth = parsed_date

        profile.gender = gender
        profile.cin = cin
        profile.address = address
        profile.emergency_contact = emergency_contact
        profile.blood_group = blood_group
        profile.allergies = allergies
        profile.chronic_diseases = chronic_diseases
        profile.medical_notes = medical_notes

        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            profile.is_profile_complete = True

            try:
                profile.full_clean()
                profile.save()

                messages.success(
                    request,
                    "Your medical profile has been saved successfully."
                )
                return redirect("patient_dashboard")

            except IntegrityError:
                profile.is_profile_complete = False
                messages.error(request, "This CIN is already registered.")

            except ValidationError as error:
                profile.is_profile_complete = False

                if hasattr(error, "message_dict"):
                    for field_errors in error.message_dict.values():
                        for error_message in field_errors:
                            messages.error(request, error_message)
                else:
                    messages.error(request, str(error))

    return render(
        request,
        "patient/profile.html",
        {
            "profile": profile,
            "user": request.user,
            "blood_groups": PatientProfile.BloodGroup.choices,
            "genders": PatientProfile.Gender.choices,
        }
    )


@login_required
def check_patient_profile(request):
    if request.user.role != User.Role.PATIENT:
        return redirect("dashboard_redirect")

    try:
        profile = request.user.patient_profile

        if profile.is_profile_complete:
            return redirect("book_appointment")

    except PatientProfile.DoesNotExist:
        pass

    messages.info(
        request,
        "Please complete your personal and medical information before booking."
    )

    return redirect("patient_profile")
