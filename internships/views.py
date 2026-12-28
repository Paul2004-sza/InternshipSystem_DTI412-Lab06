# internships/views.py
# Lab 07: ModelViewSets with search, filtering and permissions.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import InternshipRequestFilter
from .models import InternshipRequest, StudentProfile
from .permissions import IsStudentOrReadOnly, IsSupervisorOrAdmin, is_student
from .serializers import InternshipRequestSerializer, StudentProfileSerializer


def base_queryset():
    # select_related avoids extra SQL queries for the nested student and user.
    return InternshipRequest.objects.select_related("student__user")


class StudentProfileViewSet(viewsets.ModelViewSet):
    """CRUD for student profiles."""

    queryset = StudentProfile.objects.select_related("user")
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAuthenticated, IsStudentOrReadOnly]

    def perform_create(self, serializer):
        self._check_own_user(serializer)
        serializer.save()

    def perform_update(self, serializer):
        self._check_own_user(serializer)
        serializer.save()

    def _check_own_user(self, serializer):
        """A student may not create or move a profile to another user."""
        user = self.request.user
        if is_student(user) and not user.is_staff:
            if serializer.validated_data.get("user", user) != user:
                raise PermissionDenied("You can only use your own user account.")


class InternshipRequestViewSet(viewsets.ModelViewSet):
    """CRUD for internship requests, plus approve and reject actions."""

    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsAuthenticated, IsStudentOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = InternshipRequestFilter  # ?status=APPROVED
    search_fields = ["company_name"]  # ?search=TechCorp

    def get_queryset(self):
        return base_queryset()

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