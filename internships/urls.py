# internships/urls.py
from django.urls import path

from .views import InternshipRequestDetailView, InternshipRequestListCreateView
from .views_apiview import InternshipRequestListAPIView

urlpatterns = [
    path(
        "api/v1/internships/",
        InternshipRequestListCreateView.as_view(),
        name="internship-list-create",
    ),
    path(
        "api/v1/internships/<int:pk>/",
        InternshipRequestDetailView.as_view(),
        name="internship-detail",
    ),
    # Part 3 demo only: same list/create logic written explicitly with APIView.
    path(
        "api/v1/apiview/internships/",
        InternshipRequestListAPIView.as_view(),
        name="internship-list-apiview",
    ),
]
