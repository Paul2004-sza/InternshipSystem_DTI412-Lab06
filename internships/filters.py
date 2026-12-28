# internships/filters.py
# Challenge B: ?status= filter used by DjangoFilterBackend.
from django_filters import rest_framework as filters
from rest_framework.exceptions import ValidationError

from .models import InternshipRequest


class InternshipRequestFilter(filters.FilterSet):
    status = filters.CharFilter(method="filter_status")

    class Meta:
        model = InternshipRequest
        fields = ["status"]

    def filter_status(self, queryset, name, value):
        """Case-insensitive; an unknown status returns 400."""
        status_value = value.upper()
        if status_value not in InternshipRequest.VALID_STATUSES:
            allowed = ", ".join(sorted(InternshipRequest.VALID_STATUSES))
            raise ValidationError(
                {"status": [f"'{value}' is not a valid status. Choose one of: {allowed}."]}
            )
        return queryset.filter(status=status_value)