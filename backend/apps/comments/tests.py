from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import UserProfile
from apps.projects.models import Project
from apps.tasks.models import Task
from .models import Comment

User = get_user_model()


class CommentsAPITest(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", email="admin@test.com", password="pwd")
        self.admin.profile.role = UserProfile.Role.ADMIN
        self.admin.profile.save()

        self.user1 = User.objects.create_user(username="user1", email="user1@test.com", password="pwd")
        self.user2 = User.objects.create_user(username="user2", email="user2@test.com", password="pwd")

        self.project = Project.objects.create(name="Test Project", key="TP", owner=self.admin)
        self.task = Task.objects.create(
            project=self.project,
            title="Test Task",
            reporter=self.admin,
        )

        self.comment1 = Comment.objects.create(task=self.task, author=self.user1, content="First comment")
        
        self.task_comments_url = f"/api/v1/tasks/{self.task.id}/comments/"
        self.comment_detail_url = f"/api/v1/comments/{self.comment1.id}/"

    def test_list_comments(self):
        self.client.force_authenticate(self.user1)
        response = self.client.get(self.task_comments_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["content"], "First comment")

    def test_create_comment(self):
        self.client.force_authenticate(self.user2)
        response = self.client.post(self.task_comments_url, {"content": "Second comment"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.filter(task=self.task).count(), 2)
        # Verify action was logged
        self.assertTrue(self.task.project.activity_logs.filter(action="commented").exists())

    def test_update_own_comment(self):
        self.client.force_authenticate(self.user1)
        response = self.client.patch(self.comment_detail_url, {"content": "Updated content"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.comment1.refresh_from_db()
        self.assertEqual(self.comment1.content, "Updated content")

    def test_update_others_comment_denied(self):
        self.client.force_authenticate(self.user2)
        response = self.client.patch(self.comment_detail_url, {"content": "Hacked"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_own_comment(self):
        self.client.force_authenticate(self.user1)
        response = self.client.delete(self.comment_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=self.comment1.id).exists())

    def test_delete_others_comment_by_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.delete(self.comment_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=self.comment1.id).exists())

    def test_delete_others_comment_by_regular_user_denied(self):
        self.client.force_authenticate(self.user2)
        response = self.client.delete(self.comment_detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

