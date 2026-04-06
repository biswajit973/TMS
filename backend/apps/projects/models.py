from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models

from core.models import BaseTimestampModel


class Project(BaseTimestampModel):
    key_validator = RegexValidator(
        regex=r"^[A-Z0-9]{1,10}$",
        message="Project key must be uppercase and at most 10 characters.",
    )

    name = models.CharField(max_length=255)
    key = models.CharField(max_length=10, unique=True, validators=[key_validator])
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
    )

    class Meta:
        db_table = "project"
        ordering = ["name"]
        indexes = [models.Index(fields=["owner"])]

    def __str__(self) -> str:
        return f"{self.key} - {self.name}"

