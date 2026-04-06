from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import UserProfile
from apps.projects.models import Project
from apps.tasks.models import Task
from .dashboard import DashboardStatsView

User = get_user_model()


class DashboardAPITest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", email="user1@test.com", password="pwd")
        self.user2 = User.objects.create_user(username="user2", email="user2@test.com", password="pwd")
        
        self.project = Project.objects.create(name="Dashboard Project", key="DASH", owner=self.user1)

        # Create tasks to populate stats
        self.task_open = Task.objects.create(
            project=self.project,
            reporter=self.user1,
            assignee=self.user1,
            title="Open Task",
            status=Task.Status.OPEN,
            estimated_hours=Decimal("5.0"),
            logged_hours=Decimal("2.0"),
        )
        self.task_in_progress = Task.objects.create(
            project=self.project,
            reporter=self.user1,
            assignee=self.user2,
            title="In Progress Task",
            status=Task.Status.IN_PROGRESS,
            estimated_hours=Decimal("8.0"),
            logged_hours=Decimal("4.0"),
        )
        
        # Overdue resolved task (should not be counted in overdue)
        self.task_resolved = Task.objects.create(
            project=self.project,
            reporter=self.user1,
            title="Resolved Task",
            status=Task.Status.RESOLVED,
            due_date=timezone.localdate() - timedelta(days=2)
        )

        # Overdue blocked task (should be counted in overdue)
        self.task_blocked = Task.objects.create(
            project=self.project,
            reporter=self.user2,
            title="Blocked Task",
            status=Task.Status.BLOCKED,
            due_date=timezone.localdate() - timedelta(days=5)
        )

        # Subtask (should not be counted towards top_level_tasks)
        self.subtask = Task.objects.create(
            project=self.project,
            parent_task=self.task_open,
            title="Subtask",
            reporter=self.user1,
        )

        self.url = "/api/v1/dashboard/stats/"

    def test_get_dashboard_stats(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        data = response.data
        
        # total_tasks shouldn't count subtask
        self.assertEqual(data["total_tasks"], 4)
        
        # by_status should reflect the setup
        self.assertEqual(data["by_status"]["open"], 1)
        self.assertEqual(data["by_status"]["in_progress"], 1)
        self.assertEqual(data["by_status"]["resolved"], 1)
        self.assertEqual(data["by_status"]["blocked"], 1)

        # task_resolved is in the past, but status is resolved
        # task_blocked is in the past, so should be 1
        self.assertEqual(data["overdue_count"], 1)

        # my_tasks (assigned to user1 - task_open has assignee=user1)
        self.assertEqual(data["my_tasks_count"], 1)
        self.assertEqual(len(data["my_tasks"]), 1)
        self.assertEqual(data["my_tasks"][0]["title"], "Open Task")

        # team_time_allocation should have 2 users
        allocations = data["team_time_allocation"]
        self.assertEqual(len(allocations), 2)
        
        # Verify user time allocations
        user2_alloc = next(a for a in allocations if a["user"]["username"] == "user2")
        self.assertEqual(user2_alloc["estimated_hours"], 8.0)
        self.assertEqual(user2_alloc["logged_hours"], 4.0)
        self.assertEqual(user2_alloc["remaining_hours"], 4.0)
        self.assertEqual(len(user2_alloc["tasks"]), 1)

    def test_dashboard_unauthenticated(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
