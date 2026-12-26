# internships/urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InternshipRequestViewSet, StudentProfileViewSet
from .views_apiview import InternshipRequestListAPIView

router = DefaultRouter()
router.register(r"students", StudentProfileViewSet, basename="student")
router.register(r"requests", InternshipRequestViewSet, basename="internship-request")

urlpatterns = [
    path("api/v1/", include(router.urls)),
    # Lab 06 Part 3 demo: list/create written explicitly with APIView.
    path(
        "api/v1/apiview/internships/",
        InternshipRequestListAPIView.as_view(),
        name="internship-list-apiview",
    ),
]