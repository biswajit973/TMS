from __future__ import annotations

import os
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django


django.setup()

from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.accounts.models import UserProfile


class SmokeTestFailure(Exception):
    pass


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SmokeTestFailure(message)


def api(client: APIClient, method: str, path: str, *, data=None, expected=(200,), label: str):
    response = getattr(client, method)(path, data=data, format="json")
    if response.status_code not in expected:
        raise SmokeTestFailure(
            f"{label} failed: expected {expected}, got {response.status_code}, body={response.data!r}"
        )
    return response.data


def login(email: str, password: str, *, label: str):
    login_client = APIClient()
    tokens = api(
        login_client,
        "post",
        "/api/v1/auth/login/",
        data={"email": email, "password": password},
        expected=(200,),
        label=label,
    )
    auth_client = APIClient()
    auth_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return auth_client, tokens


def main() -> None:
    results: list[str] = []
    User = get_user_model()

    admin = User.objects.create_user(
        username="smoke_admin",
        email="smoke.admin@taskflow.local",
        password="Admin@12345",
        first_name="Smoke",
        last_name="Admin",
    )
    admin.is_staff = True
    admin.is_superuser = True
    admin.save(update_fields=["is_staff", "is_superuser"])
    admin.profile.role = UserProfile.Role.ADMIN
    admin.profile.save(update_fields=["role", "updated_at"])
    results.append("created admin user")

    public_client = APIClient()

    member = api(
        public_client,
        "post",
        "/api/v1/auth/register/",
        data={
            "username": "smoke_member",
            "email": "smoke.member@taskflow.local",
            "password": "Member@12345",
            "first_name": "Smoke",
            "last_name": "Member",
        },
        expected=(201,),
        label="register member",
    )
    teammate = api(
        public_client,
        "post",
        "/api/v1/auth/register/",
        data={
            "username": "smoke_teammate",
            "email": "smoke.teammate@taskflow.local",
            "password": "Mate@12345",
            "first_name": "Smoke",
            "last_name": "Teammate",
        },
        expected=(201,),
        label="register teammate",
    )
    results.append("registered member and teammate")

    member_client, member_tokens = login(
        "smoke.member@taskflow.local",
        "Member@12345",
        label="member login",
    )
    admin_client, _ = login(
        "smoke.admin@taskflow.local",
        "Admin@12345",
        label="admin login",
    )
    results.append("logged in member and admin")

    refresh = api(
        public_client,
        "post",
        "/api/v1/auth/refresh/",
        data={"refresh": member_tokens["refresh"]},
        expected=(200,),
        label="refresh token",
    )
    expect(bool(refresh["access"]), "refresh token response did not include access token")

    me = api(member_client, "get", "/api/v1/auth/me/", expected=(200,), label="get me")
    expect(me["email"] == "smoke.member@taskflow.local", "me endpoint returned the wrong user")

    me_updated = api(
        member_client,
        "patch",
        "/api/v1/auth/me/",
        data={"first_name": "Member", "last_name": "Updated"},
        expected=(200,),
        label="patch me",
    )
    expect(me_updated["first_name"] == "Member", "me patch did not persist")
    results.append("verified auth endpoints")

    users_list = api(
        member_client,
        "get",
        "/api/v1/auth/users/?page_size=100",
        expected=(200,),
        label="list users",
    )
    expect(users_list["count"] == 3, "user list count mismatch")

    patched_user = api(
        admin_client,
        "patch",
        f"/api/v1/auth/users/{teammate['id']}/",
        data={"role": "admin"},
        expected=(200,),
        label="patch user role",
    )
    expect(patched_user["role"] == "admin", "admin user patch did not update the role")
    results.append("verified user management endpoints")

    project = api(
        admin_client,
        "post",
        "/api/v1/projects/",
        data={"name": "Smoke Project", "key": "SMOKE", "description": "API smoke test project"},
        expected=(201,),
        label="create project",
    )
    project_id = project["id"]

    api(member_client, "get", "/api/v1/projects/", expected=(200,), label="list projects")
    project_detail = api(
        member_client,
        "get",
        f"/api/v1/projects/{project_id}/",
        expected=(200,),
        label="project detail",
    )
    expect(project_detail["key"] == "SMOKE", "project detail returned wrong key")

    updated_project = api(
        admin_client,
        "patch",
        f"/api/v1/projects/{project_id}/",
        data={"description": "Updated by smoke test"},
        expected=(200,),
        label="patch project",
    )
    expect(updated_project["description"] == "Updated by smoke test", "project patch did not persist")

    temp_project = api(
        admin_client,
        "post",
        "/api/v1/projects/",
        data={"name": "Temp Project", "key": "TMPDEL", "description": "Delete me"},
        expected=(201,),
        label="create temp project",
    )
    api(
        admin_client,
        "delete",
        f"/api/v1/projects/{temp_project['id']}/",
        expected=(204,),
        label="delete temp project",
    )
    results.append("verified project endpoints")

    label_one = api(
        admin_client,
        "post",
        f"/api/v1/projects/{project_id}/labels/",
        data={"name": "API", "color": "#2563EB"},
        expected=(201,),
        label="create label one",
    )
    label_two = api(
        admin_client,
        "post",
        f"/api/v1/projects/{project_id}/labels/",
        data={"name": "QA", "color": "#F59E0B"},
        expected=(201,),
        label="create label two",
    )
    labels_list = api(
        member_client,
        "get",
        f"/api/v1/projects/{project_id}/labels/",
        expected=(200,),
        label="list labels",
    )
    expect(labels_list["count"] == 2, "label count mismatch")

    api(
        admin_client,
        "delete",
        f"/api/v1/labels/{label_two['id']}/",
        expected=(204,),
        label="delete label",
    )
    results.append("verified label endpoints")

    task = api(
        member_client,
        "post",
        f"/api/v1/projects/{project_id}/tasks/",
        data={
            "title": "Smoke Task",
            "description": "Created during smoke test",
            "status": "open",
            "priority": "high",
            "assignee_id": teammate["id"],
            "due_date": "2026-04-10",
            "label_ids": [label_one["id"]],
        },
        expected=(201,),
        label="create task",
    )
    task_id = task["id"]

    tasks_list = api(
        member_client,
        "get",
        f"/api/v1/projects/{project_id}/tasks/?page_size=100",
        expected=(200,),
        label="list tasks",
    )
    expect(tasks_list["count"] == 1, "task list count mismatch")

    task_detail = api(
        member_client,
        "get",
        f"/api/v1/tasks/{task_id}/",
        expected=(200,),
        label="task detail",
    )
    expect(task_detail["labels"][0]["id"] == label_one["id"], "task detail missing assigned label")

    patched_task = api(
        member_client,
        "patch",
        f"/api/v1/tasks/{task_id}/",
        data={
            "title": "Smoke Task Updated",
            "description": "Updated in smoke test",
            "status": "blocked",
            "priority": "critical",
            "assignee_id": None,
            "due_date": "2026-04-11",
            "label_ids": [label_one["id"]],
        },
        expected=(200,),
        label="patch task",
    )
    expect(patched_task["priority"] == "critical", "task patch did not persist")

    reordered_task = api(
        member_client,
        "patch",
        f"/api/v1/tasks/{task_id}/reorder/",
        data={"status": "in_progress", "position": 0},
        expected=(200,),
        label="reorder task",
    )
    expect(reordered_task["status"] == "in_progress", "task reorder did not move status")

    board = api(
        member_client,
        "get",
        f"/api/v1/projects/{project_id}/board/",
        expected=(200,),
        label="project board",
    )
    expect(len(board["in_progress"]) == 1, "board view did not include reordered task")

    dashboard = api(
        member_client,
        "get",
        "/api/v1/dashboard/stats/",
        expected=(200,),
        label="dashboard stats",
    )
    expect(dashboard["total_tasks"] >= 1, "dashboard stats did not reflect task creation")
    results.append("verified task and dashboard endpoints")

    comment = api(
        member_client,
        "post",
        f"/api/v1/tasks/{task_id}/comments/",
        data={"content": "Smoke comment"},
        expected=(201,),
        label="create comment",
    )
    comment_id = comment["id"]

    comments_list = api(
        member_client,
        "get",
        f"/api/v1/tasks/{task_id}/comments/",
        expected=(200,),
        label="list comments",
    )
    expect(comments_list["count"] == 1, "comment list count mismatch")

    updated_comment = api(
        member_client,
        "patch",
        f"/api/v1/comments/{comment_id}/",
        data={"content": "Updated smoke comment"},
        expected=(200,),
        label="patch comment",
    )
    expect(updated_comment["content"] == "Updated smoke comment", "comment patch did not persist")

    task_activity = api(
        member_client,
        "get",
        f"/api/v1/tasks/{task_id}/activity/",
        expected=(200,),
        label="task activity",
    )
    expect(task_activity["count"] >= 1, "task activity was empty")

    project_activity = api(
        member_client,
        "get",
        f"/api/v1/projects/{project_id}/activity/",
        expected=(200,),
        label="project activity",
    )
    expect(project_activity["count"] >= 1, "project activity was empty")

    global_activity = api(
        admin_client,
        "get",
        "/api/v1/activity/?page_size=100",
        expected=(200,),
        label="global activity",
    )
    expect(global_activity["count"] >= 1, "global activity was empty")

    api(
        admin_client,
        "delete",
        f"/api/v1/comments/{comment_id}/",
        expected=(204,),
        label="delete comment",
    )
    api(
        member_client,
        "delete",
        f"/api/v1/tasks/{task_id}/",
        expected=(204,),
        label="delete task",
    )
    results.append("verified comment and activity endpoints")

    print("Smoke test passed")
    for item in results:
        print(f"- {item}")


if __name__ == "__main__":
    main()
