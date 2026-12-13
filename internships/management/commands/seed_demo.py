"""Create demo users so you can log in to the API quickly.

    python manage.py seed_demo
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create demo users: student1 and admin (password: Passw0rd!123)"

    def handle(self, *args, **options):
        User = get_user_model()
        password = "Passw0rd!123"

        student, created = User.objects.get_or_create(
            username="student1",
            defaults={"email": "student1@example.com", "role": "STUDENT"},
        )
        if created:
            student.set_password(password)
            student.save()

        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com", "role": "ADMIN",
                      "is_staff": True, "is_superuser": True},
        )
        if created:
            admin.set_password(password)
            admin.save()

        self.stdout.write(self.style.SUCCESS(
            "Demo users ready -> student1 / admin  (password: Passw0rd!123)"))
