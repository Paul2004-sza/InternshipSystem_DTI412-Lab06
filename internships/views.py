# internships/views.py
# Part 4 (Generic Views) + Challenge B (query-parameter filtering).
from rest_framework import generics
from rest_framework.exceptions import ValidationError

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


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
    # select_related avoids one extra SQL query per row for the nested student.
    return InternshipRequest.objects.select_related("student")


# GET list (optional ?status=) & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):  # Challenge B
        queryset = base_queryset()
        status_value = parse_status_filter(self.request)
        if status_value:
            queryset = queryset.filter(status=status_value)
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = base_queryset()
    serializer_class = InternshipRequestSerializer
