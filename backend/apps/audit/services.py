from __future__ import annotations

from apps.projects.models import Project
from apps.tasks.models import Task

from .models import ActivityLog


def log_activity(
    user,
    action: str,
    task: Task | None = None,
    project: Project | None = None,
    field_changed: str | None = None,
    old_value: str | None = None,
    new_value: str | None = None,
) -> ActivityLog:
    return ActivityLog.objects.create(
        user=user,
        action=action,
        task=task,
        project=project or getattr(task, "project", None),
        field_changed=field_changed,
        old_value=None if old_value is None else str(old_value),
        new_value=None if new_value is None else str(new_value),
    )

