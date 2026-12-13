"""Project URL configuration."""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", RedirectView.as_view(url="/api/v1/internships/", permanent=False)),
    path("", include("internships.urls")),
    path("api-auth/", include("rest_framework.urls")),  # DRF Browsable API Login
]
