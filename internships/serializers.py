# internships/serializers.py
from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest


class StudentSerializer(serializers.ModelSerializer):
    """Challenge A - the public, read-only view of a student."""

    class Meta:
        model = get_user_model()
        fields = ["username", "email", "role"]
        read_only_fields = fields


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Challenge A: nested student object instead of the raw student ID.
    # Read-only: the view sets the owner from request.user (perform_create).
    student = StudentSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "status", "created_at"]

    def validate(self, attrs):
        """Challenge C - start_date must be strictly earlier than end_date.

        On PATCH only one of the dates may be sent, so the missing one is
        taken from the existing object.
        """
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))

        if start and end and start >= end:
            # Attach the error to the field the client actually sent.
            field = "start_date" if ("start_date" in attrs and "end_date" not in attrs) else "end_date"
            raise serializers.ValidationError(
                {field: "start_date must be strictly earlier than end_date."}
            )
        return attrs
