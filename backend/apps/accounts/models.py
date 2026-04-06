from django.conf import settings
from django.db import models

from core.models import BaseTimestampModel


class UserProfile(BaseTimestampModel):
    class Role(models.TextChoices):
        ADMIN = "admin", "Admin"
        USER = "user", "User"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    avatar_url = models.URLField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = "user_profile"

    def __str__(self) -> str:
        return f"{self.user.username} profile"

