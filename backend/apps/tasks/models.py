from decimal import Decimal

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

from apps.projects.models import Project
from core.models import BaseTimestampModel


class Sprint(BaseTimestampModel):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planned"
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="sprints")
    name = models.CharField(max_length=100)
    goal = models.TextField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)

    class Meta:
        db_table = "sprint"
        ordering = ["start_date", "name"]
        constraints = [
            models.UniqueConstraint(fields=["project", "name"], name="unique_project_sprint_name")
        ]

    def __str__(self) -> str:
        return f"{self.project.key} / {self.name}"


class Task(BaseTimestampModel):
    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        BLOCKED = "blocked", "Blocked"
        RESOLVED = "resolved", "Resolved"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    DEFAULT_SUBTASK_TITLES = (
        "Update UI",
        "Update REST API",
        "Team Review / Code Review",
        "Testing",
    )

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="assigned_tasks",
        blank=True,
        null=True,
    )
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reported_tasks",
    )
    sprint = models.ForeignKey(
        Sprint,
        on_delete=models.SET_NULL,
        related_name="tasks",
        blank=True,
        null=True,
    )
    parent_task = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="subtasks",
        blank=True,
        null=True,
    )
    due_date = models.DateField(blank=True, null=True)
    position = models.IntegerField(default=0)
    estimated_hours = models.DecimalField(max_digits=7, decimal_places=1, default=0)
    logged_hours = models.DecimalField(max_digits=7, decimal_places=1, default=0)

    class Meta:
        db_table = "task"
        ordering = ["parent_task_id", "status", "position", "-created_at"]
        indexes = [
            models.Index(fields=["project", "status"]),
            models.Index(fields=["assignee"]),
            models.Index(fields=["status", "priority"]),
            models.Index(fields=["project", "position"]),
            models.Index(fields=["project", "parent_task"]),
        ]

    @property
    def remaining_hours(self) -> Decimal:
        return max(self.estimated_hours - self.logged_hours, Decimal("0"))

    def __str__(self) -> str:
        return self.title


class Label(models.Model):
    color_validator = RegexValidator(
        regex=r"^#[0-9A-Fa-f]{6}$",
        message="Color must be a valid hex value like #FF5733.",
    )

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="labels")
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, validators=[color_validator])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "label"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["project", "name"], name="unique_project_label_name")
        ]

    def __str__(self) -> str:
        return self.name


class TaskLabel(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    label = models.ForeignKey(Label, on_delete=models.CASCADE)

    class Meta:
        db_table = "task_label"
        constraints = [
            models.UniqueConstraint(fields=["task", "label"], name="unique_task_label_pair")
        ]


Task.add_to_class(
    "labels",
    models.ManyToManyField(Label, through=TaskLabel, related_name="tasks", blank=True),
)
