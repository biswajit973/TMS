from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import UserProfile
from apps.projects.models import Project
from apps.tasks.models import Task
from .services import log_activity

User = get_user_model()


class AuditAPITest(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", email="admin@test.com", password="pwd")
        self.admin.profile.role = UserProfile.Role.ADMIN
        self.admin.profile.save()

        self.user = User.objects.create_user(username="user", email="user@test.com", password="pwd")

        self.project = Project.objects.create(name="Test Project", key="TP", owner=self.admin)
        self.task = Task.objects.create(
            project=self.project,
            title="Test Task",
            reporter=self.admin,
        )

        log_activity(
            user=self.admin,
            action="created",
            task=self.task,
            project=self.project,
            old_value=None,
            new_value="Test Task",
        )

        self.task_activity_url = f"/api/v1/tasks/{self.task.id}/activity/"
        self.project_activity_url = f"/api/v1/projects/{self.project.id}/activity/"
        self.global_activity_url = "/api/v1/activity/"

    def test_get_task_activity(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(self.task_activity_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # 1 log from setUp
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["action"], "created")

    def test_get_project_activity(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(self.project_activity_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_global_activity_as_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.get(self.global_activity_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)

    def test_global_activity_as_user_denied(self):
        self.client.force_authenticate(self.user)
        response = self.client.get(self.global_activity_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

