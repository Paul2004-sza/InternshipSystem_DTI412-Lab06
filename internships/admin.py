from django.contrib import admin

from .models import InternshipRequest, StudentProfile


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "company_name", "position", "student", "status", "start_date", "end_date")
    list_filter = ("status",)
    search_fields = ("company_name", "position", "student__user__username")


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "student_id", "user", "major", "gpa")
    search_fields = ("student_id", "user__username", "major")