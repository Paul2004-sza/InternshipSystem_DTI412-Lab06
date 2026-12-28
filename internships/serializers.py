# internships/serializers.py
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import transaction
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


class NestedStudentProfileSerializer(StudentProfileSerializer):
    """Challenge A: the profile as written inside a request payload.

    Every field is optional here, because the same object is used to create a
    profile or to change only part of one. The parent serializer checks the rest.
    """

    user = serializers.PrimaryKeyRelatedField(
        queryset=get_user_model().objects.all(), write_only=True, required=False
    )
    student_id = serializers.CharField(max_length=20, required=False)

    class Meta(StudentProfileSerializer.Meta):
        extra_kwargs = {"gpa": {"required": False}, "major": {"required": False}}


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Send "student" (an ID) to use a profile, or "student_detail" (an object)
    # to create or update a profile in the same request.
    student = serializers.PrimaryKeyRelatedField(
        queryset=StudentProfile.objects.all(), required=False
    )
    student_detail = NestedStudentProfileSerializer(source="student", required=False)

    class Meta:
        model = InternshipRequest
        fields = [
            "id", "student", "student_detail", "company_name",
            "position", "start_date", "end_date", "status", "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def to_internal_value(self, data):
        attrs = super().to_internal_value(data)
        # "student" and "student_detail" share one source, so keep them apart.
        nested = self.fields["student_detail"]
        raw = data.get("student_detail")
        if raw is not None:
            details = nested.run_validation(raw)
            attrs.pop("student", None)
            attrs["student_data"] = details
            if data.get("student") not in (None, ""):
                attrs["student"] = self.fields["student"].run_validation(data["student"])
        return attrs

    def validate(self, attrs):
        self._validate_dates(attrs)
        self._set_owner(attrs)
        if "student_data" in attrs:
            self._validate_student_data(attrs)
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
                if profile:
                    attrs["student"] = profile
                elif "student_data" not in attrs:
                    raise serializers.ValidationError(
                        {"student": "You do not have a student profile yet."}
                    )
                else:
                    attrs["student_data"]["user"] = user
        elif self.instance is None and "student" not in attrs and "student_data" not in attrs:
            raise serializers.ValidationError({"student": "This field is required."})

    def _validate_student_data(self, attrs):
        data = attrs["student_data"]
        profile = attrs.get("student") or getattr(self.instance, "student", None)
        errors = {}

        if profile:
            # An existing profile cannot be moved to another user.
            if "user" in data and data["user"] != profile.user:
                errors["user"] = ["The user of a profile cannot be changed."]
        else:
            for field in ("user", "student_id", "gpa", "major"):
                if field not in data:
                    errors[field] = ["This field is required to create a profile."]
            if "user" in data and StudentProfile.objects.filter(user=data["user"]).exists():
                errors["user"] = ['This user already has a profile. Send its ID in "student".']

        if "student_id" in data:
            taken = StudentProfile.objects.filter(student_id=data["student_id"])
            if profile:
                taken = taken.exclude(pk=profile.pk)
            if taken.exists():
                errors["student_id"] = ["This student ID is already in use."]

        if errors:
            raise serializers.ValidationError({"student_detail": errors})

    def _save_profile(self, profile, data):
        if profile is None:
            return StudentProfile.objects.create(**data)
        data.pop("user", None)
        for field, value in data.items():
            setattr(profile, field, value)
        profile.save()
        return profile

    @transaction.atomic
    def create(self, validated_data):
        data = validated_data.pop("student_data", None)
        if data is not None:
            validated_data["student"] = self._save_profile(validated_data.get("student"), data)
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        data = validated_data.pop("student_data", None)
        if data is not None:
            profile = validated_data.get("student", instance.student)
            validated_data["student"] = self._save_profile(profile, data)
        return super().update(instance, validated_data)