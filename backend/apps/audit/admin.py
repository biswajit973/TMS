from django.contrib import admin

from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ("action", "user", "task", "project", "field_changed", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("user__username", "task__title", "project__name", "field_changed")

