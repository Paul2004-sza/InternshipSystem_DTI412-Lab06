"""Create demo users (and optional sample data) for quick API testing.

    python manage.py seed_demo                 # users only (empty API, as in the lab)
    python manage.py seed_demo --with-samples  # + 3 requests with different statuses
"""
from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from internships.models import InternshipRequest, StudentProfile

PASSWORD = "Passw0rd!123"


class Command(BaseCommand):
    help = "Create demo users: student1 and admin (password: Passw0rd!123)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--with-samples",
            action="store_true",
            help="Also create sample internship requests (PENDING / APPROVED / REJECTED).",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        student = self._ensure_user(User, "student1", "student1@example.com", "STUDENT")
        self._ensure_user(User, "admin", "admin@example.com", "ADMIN", is_staff=True, is_superuser=True)
        profile, _ = StudentProfile.objects.get_or_create(
            user=student,
            defaults={"student_id": "65000001", "gpa": "3.25", "major": "Digital Technology"},
        )
        self.stdout.write(f"Student profile id: {profile.id}")

        self.stdout.write(self.style.SUCCESS(f"Demo users ready -> student1 / admin  (password: {PASSWORD})"))

        if options["with_samples"]:
            self._create_samples(profile)

    def _ensure_user(self, User, username, email, role, **extra):
        user, created = User.objects.get_or_create(
            username=username, defaults={"email": email, "role": role, **extra}
        )
        if created:
            user.set_password(PASSWORD)
            user.save()
        return user

    def _create_samples(self, student):
        samples = [
            ("Tech Corp", "Backend Intern", "PENDING"),
            ("Google", "Software Engineer Intern", "APPROVED"),
            ("Local Startup", "QA Intern", "REJECTED"),
        ]
        created = 0
        for company, position, status in samples:
            _, was_created = InternshipRequest.objects.get_or_create(
                student=student,
                company_name=company,
                defaults={
                    "position": position,
                    "status": status,
                    "start_date": date(2026, 6, 1),
                    "end_date": date(2026, 8, 31),
                },
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(f"Sample requests: {created} created"))