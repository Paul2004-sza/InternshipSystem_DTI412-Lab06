"""Lab 07: add StudentProfile and move each request from a User to a profile.

Existing requests are kept. Their owners get a profile with placeholder values
(student_id "TEMP-<user id>", GPA 2.00) that should be edited afterwards.
"""
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def users_to_profiles(apps, schema_editor):
    StudentProfile = apps.get_model("internships", "StudentProfile")
    InternshipRequest = apps.get_model("internships", "InternshipRequest")
    for item in InternshipRequest.objects.all():
        profile, _ = StudentProfile.objects.get_or_create(
            user_id=item.student_id,
            defaults={
                "student_id": f"TEMP-{item.student_id}",
                "gpa": "2.00",
                "major": "Undeclared",
            },
        )
        item.profile = profile
        item.save(update_fields=["profile"])


class Migration(migrations.Migration):
    atomic = False  # schema and data changes run as separate steps

    dependencies = [
        ("internships", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="StudentProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("student_id", models.CharField(max_length=20, unique=True)),
                ("gpa", models.DecimalField(decimal_places=2, max_digits=3)),
                ("major", models.CharField(max_length=100)),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="student_profile", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["id"]},
        ),
        migrations.AddField(
            model_name="internshiprequest",
            name="profile",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="+", to="internships.studentprofile"),
        ),
        migrations.RunPython(users_to_profiles),
        migrations.RemoveField(model_name="internshiprequest", name="student"),
        migrations.RenameField(model_name="internshiprequest", old_name="profile", new_name="student"),
        migrations.AlterField(
            model_name="internshiprequest",
            name="student",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="internship_requests", to="internships.studentprofile"),
        ),
        migrations.AlterField(
            model_name="internshiprequest",
            name="company_name",
            field=models.CharField(max_length=150),
        ),
        migrations.AlterField(
            model_name="internshiprequest",
            name="status",
            field=models.CharField(choices=[("PENDING", "Pending Approval"), ("APPROVED", "Approved"), ("REJECTED", "Rejected")], default="PENDING", max_length=20),
        ),
    ]