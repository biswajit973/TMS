from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.accounts.models import UserProfile
from apps.projects.models import Project

from .models import Sprint, Task


class TaskWorkflowApiTest(APITestCase):
    def setUp(self):
        user_model = get_user_model()

        self.admin = user_model.objects.create_user(
            username="lead",
            email="lead@taskflow.local",
            password="TaskFlow@2026",
            first_name="Lead",
            last_name="Dev",
        )
        self.admin.profile.role = UserProfile.Role.ADMIN
        self.admin.profile.save(update_fields=["role", "updated_at"])

        self.alice = user_model.objects.create_user(
            username="alice",
            email="alice@taskflow.local",
            password="TaskFlow@2026",
            first_name="Alice",
            last_name="Tester",
        )
        self.bob = user_model.objects.create_user(
            username="bob",
            email="bob@taskflow.local",
            password="TaskFlow@2026",
            first_name="Bob",
            last_name="Developer",
        )
        self.charlie = user_model.objects.create_user(
            username="charlie",
            email="charlie@taskflow.local",
            password="TaskFlow@2026",
            first_name="Charlie",
            last_name="Ops",
        )

        self.project = Project.objects.create(
            name="Ecommerce Platform",
            key="ECOM",
            description="Test project",
            owner=self.admin,
        )
        self.sprint = Sprint.objects.create(
            project=self.project,
            name="Sprint 1",
            goal="Checkout launch",
            status=Sprint.Status.ACTIVE,
        )

        Task.objects.create(
            project=self.project,
            title="Gamma task",
            status=Task.Status.OPEN,
            priority=Task.Priority.MEDIUM,
            assignee=self.charlie,
            reporter=self.admin,
            sprint=self.sprint,
            position=0,
        )
        Task.objects.create(
            project=self.project,
            title="Alpha task",
            status=Task.Status.IN_PROGRESS,
            priority=Task.Priority.HIGH,
            assignee=self.alice,
            reporter=self.admin,
            sprint=self.sprint,
            position=1,
        )
        Task.objects.create(
            project=self.project,
            title="Beta task",
            status=Task.Status.RESOLVED,
            priority=Task.Priority.LOW,
            assignee=self.bob,
            reporter=self.admin,
            position=2,
        )

        self.client.force_authenticate(self.admin)

    def test_task_list_filters_by_assignee(self):
        response = self.client.get(
            f"/api/v1/projects/{self.project.id}/tasks/",
            {"assignee_id": self.alice.id, "page_size": 100},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Alpha task")

    def test_task_list_filters_by_sprint(self):
        response = self.client.get(
            f"/api/v1/projects/{self.project.id}/tasks/",
            {"sprint_id": self.sprint.id, "page_size": 100},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)

    def test_task_list_orders_by_title_and_assignee_username(self):
        title_response = self.client.get(
            f"/api/v1/projects/{self.project.id}/tasks/",
            {"ordering": "title", "page_size": 100},
        )
        assignee_response = self.client.get(
            f"/api/v1/projects/{self.project.id}/tasks/",
            {"ordering": "assignee__username", "page_size": 100},
        )

        self.assertEqual(title_response.status_code, 200)
        self.assertEqual(
            [task["title"] for task in title_response.data["results"]],
            ["Alpha task", "Beta task", "Gamma task"],
        )
        self.assertEqual(assignee_response.status_code, 200)
        self.assertEqual(
            [task["title"] for task in assignee_response.data["results"]],
            ["Alpha task", "Beta task", "Gamma task"],
        )

    def test_creating_parent_task_can_generate_default_subtasks(self):
        response = self.client.post(
            f"/api/v1/projects/{self.project.id}/tasks/",
            {
                "title": "Checkout rollout",
                "description": "Parent ticket for the release",
                "status": "open",
                "priority": "critical",
                "assignee_id": self.bob.id,
                "sprint_id": self.sprint.id,
                "due_date": "2026-04-20",
                "estimated_hours": 12,
                "logged_hours": 3,
                "label_ids": [],
                "create_default_subtasks": True,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        created_task_id = response.data["id"]

        task_detail = self.client.get(f"/api/v1/tasks/{created_task_id}/")
        self.assertEqual(task_detail.status_code, 200)
        self.assertEqual(len(task_detail.data["subtasks"]), 4)
        self.assertEqual(
            sorted(subtask["title"] for subtask in task_detail.data["subtasks"]),
            sorted(Task.DEFAULT_SUBTASK_TITLES),
        )

        board_response = self.client.get(f"/api/v1/projects/{self.project.id}/board/")
        self.assertEqual(board_response.status_code, 200)
        self.assertEqual(len(board_response.data["open"]), 2)
        self.assertEqual(Task.objects.filter(parent_task_id=created_task_id).count(), 4)
