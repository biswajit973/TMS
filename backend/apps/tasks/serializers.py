from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.accounts.serializers import UserSummarySerializer

from .models import Label, Sprint, Task


User = get_user_model()


class SprintSerializer(serializers.ModelSerializer):
    project_id = serializers.IntegerField(source="project.id", read_only=True)
    task_count = serializers.SerializerMethodField()

    class Meta:
        model = Sprint
        fields = (
            "id",
            "project_id",
            "name",
            "goal",
            "start_date",
            "end_date",
            "status",
            "task_count",
            "created_at",
            "updated_at",
        )

    def get_task_count(self, obj):
        return obj.tasks.filter(parent_task__isnull=True).count()


class LabelSerializer(serializers.ModelSerializer):
    project_id = serializers.IntegerField(source="project.id", read_only=True)

    class Meta:
        model = Label
        fields = ("id", "project_id", "name", "color", "created_at")


class TaskReadMixin(serializers.ModelSerializer):
    project_id = serializers.IntegerField(source="project.id", read_only=True)
    assignee = UserSummarySerializer(read_only=True)
    reporter = UserSummarySerializer(read_only=True)
    labels = LabelSerializer(many=True, read_only=True)
    sprint = SprintSerializer(read_only=True)
    parent_task = serializers.SerializerMethodField()
    estimated_hours = serializers.FloatField(read_only=True)
    logged_hours = serializers.FloatField(read_only=True)
    remaining_hours = serializers.SerializerMethodField()
    subtask_count = serializers.SerializerMethodField()
    resolved_subtask_count = serializers.SerializerMethodField()

    def get_parent_task(self, obj):
        if obj.parent_task_id is None:
            return None
        return {"id": obj.parent_task_id, "title": obj.parent_task.title}

    def get_remaining_hours(self, obj):
        return float(obj.remaining_hours)

    def get_subtask_count(self, obj):
        return len(getattr(obj, "subtasks_cache", obj.subtasks.all()))

    def get_resolved_subtask_count(self, obj):
        subtasks = getattr(obj, "subtasks_cache", obj.subtasks.all())
        return sum(1 for subtask in subtasks if subtask.status == Task.Status.RESOLVED)


class TaskListSerializer(TaskReadMixin):
    class Meta:
        model = Task
        fields = (
            "id",
            "project_id",
            "title",
            "status",
            "priority",
            "assignee",
            "reporter",
            "sprint",
            "parent_task",
            "due_date",
            "position",
            "estimated_hours",
            "logged_hours",
            "remaining_hours",
            "subtask_count",
            "resolved_subtask_count",
            "labels",
            "created_at",
            "updated_at",
        )


class TaskSubtaskSerializer(TaskReadMixin):
    class Meta:
        model = Task
        fields = TaskListSerializer.Meta.fields + ("description",)


class TaskSerializer(TaskReadMixin):
    assignee_id = serializers.PrimaryKeyRelatedField(
        source="assignee",
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    sprint_id = serializers.PrimaryKeyRelatedField(
        source="sprint",
        queryset=Sprint.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    parent_task_id = serializers.PrimaryKeyRelatedField(
        source="parent_task",
        queryset=Task.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    label_ids = serializers.PrimaryKeyRelatedField(
        source="labels",
        queryset=Label.objects.all(),
        many=True,
        required=False,
        write_only=True,
    )
    create_default_subtasks = serializers.BooleanField(write_only=True, required=False, default=False)
    subtasks = TaskSubtaskSerializer(many=True, read_only=True)
    estimated_hours = serializers.FloatField(required=False, min_value=0)
    logged_hours = serializers.FloatField(required=False, min_value=0)

    class Meta:
        model = Task
        fields = TaskListSerializer.Meta.fields + (
            "description",
            "assignee_id",
            "sprint_id",
            "parent_task_id",
            "estimated_hours",
            "logged_hours",
            "label_ids",
            "create_default_subtasks",
            "subtasks",
        )

    def validate(self, attrs):
        project = self.context.get("project") or getattr(self.instance, "project", None)
        labels = attrs.get("labels")
        sprint = attrs.get("sprint", getattr(self.instance, "sprint", None))
        parent_task = attrs.get("parent_task", getattr(self.instance, "parent_task", None))
        if project and labels:
            invalid_labels = [label.id for label in labels if label.project_id != project.id]
            if invalid_labels:
                raise serializers.ValidationError(
                    {"label_ids": f"Labels must belong to project {project.id}. Invalid IDs: {invalid_labels}"}
                )
        if project and sprint and sprint.project_id != project.id:
            raise serializers.ValidationError({"sprint_id": "Sprint must belong to the same project."})
        if project and parent_task:
            if parent_task.project_id != project.id:
                raise serializers.ValidationError({"parent_task_id": "Parent task must belong to the same project."})
            if parent_task.parent_task_id is not None:
                raise serializers.ValidationError({"parent_task_id": "Nested subtasks deeper than one level are not supported."})
            if self.instance and parent_task.pk == self.instance.pk:
                raise serializers.ValidationError({"parent_task_id": "A task cannot be its own parent."})
        return attrs

    def create(self, validated_data):
        labels = validated_data.pop("labels", [])
        create_default_subtasks = validated_data.pop("create_default_subtasks", False)
        request = self.context["request"]

        task = Task(**validated_data)
        task._actor = request.user
        task.save()
        if labels:
            task.labels.set(labels)

        if create_default_subtasks and task.parent_task_id is None:
            for title in Task.DEFAULT_SUBTASK_TITLES:
                subtask = Task(
                    project=task.project,
                    title=title,
                    description=f"Subtask for {task.title}",
                    status=Task.Status.OPEN,
                    priority=task.priority,
                    reporter=request.user,
                    sprint=task.sprint,
                    due_date=task.due_date,
                    parent_task=task,
                )
                subtask._actor = request.user
                subtask.save()
        return task

    def update(self, instance, validated_data):
        labels = validated_data.pop("labels", None)
        validated_data.pop("create_default_subtasks", None)
        request = self.context["request"]

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance._actor = request.user
        instance.save()

        if labels is not None:
            instance.labels.set(labels)
        return instance


class BoardSerializer(serializers.Serializer):
    open = TaskListSerializer(many=True)
    in_progress = TaskListSerializer(many=True)
    blocked = TaskListSerializer(many=True)
    resolved = TaskListSerializer(many=True)
