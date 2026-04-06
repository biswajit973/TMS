from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "key", "owner", "created_at", "updated_at")
    search_fields = ("name", "key", "owner__username")
    list_filter = ("created_at",)

