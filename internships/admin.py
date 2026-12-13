from django.contrib import admin

from .models import InternshipRequest


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "company_name", "position", "student", "status", "start_date", "end_date")
    list_filter = ("status",)
    search_fields = ("company_name", "position", "student__username")
