from django.contrib import admin
from django.urls import path, include
from dashboard.public_views import home_view

urlpatterns = [
    path("", home_view, name="home"),
    path("django-admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("patients/", include("patients.urls")),
]
