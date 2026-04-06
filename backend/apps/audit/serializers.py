from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer

from .models import ActivityLog


class ActivityLogSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)
    task_id = serializers.IntegerField(source="task.id", read_only=True, default=None)
    task_title = serializers.CharField(source="task.title", read_only=True, default=None)
    project_id = serializers.IntegerField(source="project.id", read_only=True, default=None)
    project_name = serializers.CharField(source="project.name", read_only=True, default=None)
    project_key = serializers.CharField(source="project.key", read_only=True, default=None)

    class Meta:
        model = ActivityLog
        fields = (
            "id",
            "task_id",
            "task_title",
            "project_id",
            "project_name",
            "project_key",
            "user",
            "action",
            "field_changed",
            "old_value",
            "new_value",
            "created_at",
        )
