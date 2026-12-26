# internships/serializers.py
from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from .models import InternshipRequest, StudentProfile


class StudentProfileSerializer(serializers.ModelSerializer):
    # Write-only: a profile cannot be created without its user.
    user = serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.all(),
        write_only=True,
        validators=[UniqueValidator(
            queryset=StudentProfile.objects.all(),
            message="This user already has a student profile.",
        )],
    )
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = StudentProfile
        fields = ["id", "user", "student_id", "full_name", "email", "gpa", "major"]

    def validate_gpa(self, value):
        """Field-level validation."""
        if value < Decimal("2.00"):
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Write with the ID ("student"), read the full object ("student_detail").
    student = serializers.PrimaryKeyRelatedField(
        queryset=StudentProfile.objects.all(), required=False
    )
    student_detail = StudentProfileSerializer(source="student", read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            "id", "student", "student_detail", "company_name",
            "position", "start_date", "end_date", "status", "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def validate(self, attrs):
        self._validate_dates(attrs)
        self._set_owner(attrs)
        return attrs

    def _validate_dates(self, attrs):
        """end_date must be after start_date (also on PATCH with one date)."""
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))

        if start and end and end <= start:
            # Attach the error to the field the client actually sent.
            field = "start_date" if ("start_date" in attrs and "end_date" not in attrs) else "end_date"
            raise serializers.ValidationError(
                {field: "End date must be strictly after the start date."}
            )

    def _set_owner(self, attrs):
        """Students can only file requests under their own profile."""
        user = self.context["request"].user

        if user.role == user.Role.STUDENT and not user.is_staff:
            attrs.pop("student", None)
            if self.instance is None:
                profile = StudentProfile.objects.filter(user=user).first()
                if profile is None:
                    raise serializers.ValidationError(
                        {"student": "You do not have a student profile yet."}
                    )
                attrs["student"] = profile
        elif self.instance is None and "student" not in attrs:
            raise serializers.ValidationError({"student": "This field is required."})