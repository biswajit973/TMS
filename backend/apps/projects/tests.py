from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import UserProfile
from .models import Project

User = get_user_model()


class ProjectsAPITest(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(username="admin", email="admin@test.com", password="pwd")
        self.admin.profile.role = UserProfile.Role.ADMIN
        self.admin.profile.save()

        self.owner = User.objects.create_user(username="owner", email="owner@test.com", password="pwd")
        
        self.other_user = User.objects.create_user(username="other", email="other@test.com", password="pwd")

        self.project = Project.objects.create(name="Alpha", key="ALPH", owner=self.owner)
        self.list_url = "/api/v1/projects/"
        self.detail_url = f"/api/v1/projects/{self.project.id}/"

    def test_list_projects_authenticated(self):
        self.client.force_authenticate(self.other_user)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_list_projects_unauthenticated(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_project_admin(self):
        self.client.force_authenticate(self.admin)
        data = {"name": "Beta", "key": "BETA"}
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Project.objects.filter(key="BETA").exists())

    def test_create_project_non_admin_denied(self):
        self.client.force_authenticate(self.owner)
        data = {"name": "Gamma", "key": "GAM"}
        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_update_project_by_owner(self):
        self.client.force_authenticate(self.owner)
        response = self.client.patch(self.detail_url, {"name": "Alpha V2"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.project.refresh_from_db()
        self.assertEqual(self.project.name, "Alpha V2")

    def test_update_project_by_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.patch(self.detail_url, {"name": "Alpha Admin"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.project.refresh_from_db()
        self.assertEqual(self.project.name, "Alpha Admin")

    def test_update_project_by_other_denied(self):
        self.client.force_authenticate(self.other_user)
        response = self.client.patch(self.detail_url, {"name": "Hacked"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_project_by_admin(self):
        self.client.force_authenticate(self.admin)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Project.objects.filter(id=self.project.id).exists())

    def test_delete_project_by_owner_denied(self):
        self.client.force_authenticate(self.owner)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


