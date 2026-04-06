from __future__ import annotations

from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from apps.audit.services import log_activity

from .models import Task


TRACKED_FIELDS = {
    "status": "status_changed",
    "priority": "priority_changed",
    "assignee_id": "assigned",
    "title": "updated",
    "due_date": "updated",
    "sprint_id": "updated",
    "estimated_hours": "updated",
    "logged_hours": "updated",
    "parent_task_id": "updated",
}


@receiver(pre_save, sender=Task)
def capture_task_diffs(sender, instance, **kwargs):
    if not instance.pk:
        return

    previous = Task.objects.filter(pk=instance.pk).first()
    if previous is None:
        return

    diffs = []
    for field_name, action in TRACKED_FIELDS.items():
        old_value = getattr(previous, field_name)
        new_value = getattr(instance, field_name)
        if old_value != new_value:
            diffs.append(
                {
                    "action": action,
                    "field_changed": field_name,
                    "old_value": old_value,
                    "new_value": new_value,
                }
            )
    instance._audit_diffs = diffs


@receiver(post_save, sender=Task)
def log_task_save(sender, instance, created, **kwargs):
    actor = getattr(instance, "_actor", None)
    if actor is None:
        return

    if created:
        log_activity(
            user=actor,
            action="created",
            task=instance,
            project=instance.project,
        )
        return

    for diff in getattr(instance, "_audit_diffs", []):
        log_activity(
            user=actor,
            action=diff["action"],
            task=instance,
            project=instance.project,
            field_changed=diff["field_changed"],
            old_value=diff["old_value"],
            new_value=diff["new_value"],
        )


@receiver(post_delete, sender=Task)
def log_task_delete(sender, instance, **kwargs):
    actor = getattr(instance, "_actor", None)
    if actor is None:
        return
    log_activity(
        user=actor,
        action="deleted",
        task=None,
        project=instance.project,
        field_changed="title",
        old_value=instance.title,
    )
