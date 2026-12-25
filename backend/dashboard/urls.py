from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_redirect, name="dashboard_redirect"),

    path("admin/", views.admin_dashboard, name="admin_dashboard"),
    path("doctor/", views.doctor_dashboard, name="doctor_dashboard"),
    path("patient/", views.patient_dashboard, name="patient_dashboard"),
    path("reception/", views.reception_dashboard, name="reception_dashboard"),
]
