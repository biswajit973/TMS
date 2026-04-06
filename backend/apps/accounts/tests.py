from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import UserProfile

User = get_user_model()


class AccountsAPITest(APITestCase):
    def setUp(self):
        self.user_password = "password123!"
        self.user = User.objects.create_user(
            username="testuser", email="test@example.com", password=self.user_password
        )
        self.admin_user = User.objects.create_user(
            username="adminuser", email="admin@example.com", password=self.user_password
        )
        # Assuming permissions rely on the 'role' field in UserProfile
        self.admin_user.profile.role = UserProfile.Role.ADMIN
        self.admin_user.profile.save()

        self.login_url = "/api/v1/auth/login/"
        self.register_url = "/api/v1/auth/register/"
        self.me_url = "/api/v1/auth/me/"
        self.users_url = "/api/v1/auth/users/"

    def test_register_success(self):
        data = {
            "username": "newuser",
            "email": "new@example.com",
            "password": "strongPassword1!",
            "first_name": "New",
            "last_name": "User",
        }
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["username"], "newuser")
        self.assertEqual(response.data["email"], "new@example.com")
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_register_duplicate_email(self):
        data = {
            "username": "anotheruser",
            "email": "test@example.com",  # Already exists
            "password": "strongPassword1!",
        }
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        data = {"email": "test@example.com", "password": self.user_password}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_invalid_credentials(self):
        data = {"email": "test@example.com", "password": "wrongpassword"}
        response = self.client.post(self.login_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_me_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], self.user.username)

    def test_patch_me(self):
        self.client.force_authenticate(user=self.user)
        data = {"first_name": "Updated", "last_name": "Name"}
        response = self.client.patch(self.me_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "Updated")

    def test_user_list_authenticated(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.users_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 2)

    def test_user_list_unauthenticated(self):
        response = self.client.get(self.users_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patch_user_role_as_admin(self):
        self.client.force_authenticate(user=self.admin_user)
        url = f"{self.users_url}{self.user.id}/"
        data = {"role": UserProfile.Role.ADMIN}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.role, UserProfile.Role.ADMIN)

    def test_patch_user_role_as_regular_user_denied(self):
        self.client.force_authenticate(user=self.user)
        url = f"{self.users_url}{self.user.id}/"
        data = {"role": UserProfile.Role.ADMIN}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
