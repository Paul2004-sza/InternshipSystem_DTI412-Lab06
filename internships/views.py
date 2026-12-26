# internships/views.py
# Lab 07: ModelViewSets. Keeps the Lab 06 ?status= filter.
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response

from .models import InternshipRequest, StudentProfile
from .serializers import InternshipRequestSerializer, StudentProfileSerializer


def parse_status_filter(request):
    """Return a normalised status from ``?status=`` or ``None`` if absent.

    * case-insensitive:  ?status=approved  ==  ?status=APPROVED
    * blank is ignored:  ?status=
    * unknown values raise a 400 instead of silently returning nothing.
    """
    raw = request.query_params.get("status")
    if raw is None or not raw.strip():
        return None

    value = raw.strip().upper()
    if value not in InternshipRequest.VALID_STATUSES:
        allowed = ", ".join(sorted(InternshipRequest.VALID_STATUSES))
        raise ValidationError({"status": [f"'{raw}' is not a valid status. Choose one of: {allowed}."]})
    return value


def base_queryset():
    # select_related avoids extra SQL queries for the nested student and user.
    return InternshipRequest.objects.select_related("student__user")


class IsSupervisorOrAdmin(BasePermission):
    """Only supervisors and admins may approve or reject a request."""

    message = "Only a supervisor or admin can approve or reject requests."

    def has_permission(self, request, view):
        user = request.user
        return user.is_staff or user.role in (user.Role.SUPERVISOR, user.Role.ADMIN)


class StudentProfileViewSet(viewsets.ModelViewSet):
    """CRUD for student profiles."""

    queryset = StudentProfile.objects.select_related("user")
    serializer_class = StudentProfileSerializer


class InternshipRequestViewSet(viewsets.ModelViewSet):
    """CRUD for internship requests, plus approve and reject actions."""

    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        queryset = base_queryset()
        if self.action == "list":
            status_value = parse_status_filter(self.request)
            if status_value:
                queryset = queryset.filter(status=status_value)
        return queryset

    @action(detail=True, methods=["post"], url_path="approve",
            permission_classes=[IsAuthenticated, IsSupervisorOrAdmin])
    def approve_request(self, request, pk=None):
        return self._set_status("APPROVED", "Internship request successfully approved.")

    @action(detail=True, methods=["post"], url_path="reject",
            permission_classes=[IsAuthenticated, IsSupervisorOrAdmin])
    def reject_request(self, request, pk=None):
        return self._set_status("REJECTED", "Internship request successfully rejected.")

    def _set_status(self, new_status, message):
        internship_req = self.get_object()
        internship_req.status = new_status
        internship_req.save(update_fields=["status"])
        serializer = self.get_serializer(internship_req)
        return Response(
            {"message": message, "data": serializer.data},
            status=status.HTTP_200_OK,
        )