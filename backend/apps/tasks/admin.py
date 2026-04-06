from django.contrib import admin

from .models import Label, Sprint, Task, TaskLabel


@admin.register(Sprint)
class SprintAdmin(admin.ModelAdmin):
    list_display = ("name", "project", "status", "start_date", "end_date")
    list_filter = ("status", "project")
    search_fields = ("name", "goal", "project__name", "project__key")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "status", "priority", "assignee", "sprint", "parent_task", "position")
    list_filter = ("status", "priority", "project", "sprint")
    search_fields = ("title", "description", "project__name")


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ("name", "project", "color", "created_at")
    search_fields = ("name", "project__name")


@admin.register(TaskLabel)
class TaskLabelAdmin(admin.ModelAdmin):
    list_display = ("task", "label")
