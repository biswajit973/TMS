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
from django.core.management import call_command
from rest_framework.test import APIClient

from apps.accounts.models import UserProfile


PASSWORD = "TaskFlow@2026"
TEAM = [
    {
        "key": "neha",
        "username": "neha",
        "email": "neha@taskflow.local",
        "first_name": "Neha",
        "last_name": "Sharma",
        "title": "Scrum Master / Project Manager",
        "admin": True,
    },
    {
        "key": "biswajit",
        "username": "biswajit",
        "email": "biswajit@taskflow.local",
        "first_name": "Biswajit",
        "last_name": "Panda",
        "title": "Lead Full Stack Developer",
    },
    {
        "key": "preety",
        "username": "preety",
        "email": "preety@taskflow.local",
        "first_name": "Preety",
        "last_name": "Das",
        "title": "UI Developer",
    },
    {
        "key": "pavan",
        "username": "pavan",
        "email": "pavan@taskflow.local",
        "first_name": "Pavan",
        "last_name": "Reddy",
        "title": "Backend Developer",
    },
    {
        "key": "sourav",
        "username": "sourav",
        "email": "sourav@taskflow.local",
        "first_name": "Sourav",
        "last_name": "Sen",
        "title": "Tester",
    },
    {
        "key": "prince",
        "username": "prince",
        "email": "prince@taskflow.local",
        "first_name": "Prince",
        "last_name": "Singh",
        "title": "DevOps Engineer",
    },
    {
        "key": "pratikshya",
        "username": "pratikshya",
        "email": "pratikshya@taskflow.local",
        "first_name": "Pratikshya",
        "last_name": "Rout",
        "title": "Product Owner",
    },
    {
        "key": "bibhu",
        "username": "bibhu",
        "email": "bibhu@taskflow.local",
        "first_name": "Bibhu",
        "last_name": "Nayak",
        "title": "Junior Tester",
    },
    {
        "key": "sharmistha",
        "username": "sharmistha",
        "email": "sharmistha@taskflow.local",
        "first_name": "Sharmistha",
        "last_name": "Paul",
        "title": "Intern UI Developer",
    },
]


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


def login(email: str, *, label: str):
    public_client = APIClient()
    tokens = api(
        public_client,
        "post",
        "/api/v1/auth/login/",
        data={"email": email, "password": PASSWORD},
        expected=(200,),
        label=label,
    )
    auth_client = APIClient()
    auth_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return auth_client, tokens


def main() -> None:
    User = get_user_model()
    results: list[str] = []

    # Reset the local database state so the scenario can be replayed safely.
    call_command("flush", interactive=False, verbosity=0)
    results.append("flushed database for a clean rerunnable smoke test")

    neha_spec = TEAM[0]
    neha = User.objects.create_user(
        username=neha_spec["username"],
        email=neha_spec["email"],
        password=PASSWORD,
        first_name=neha_spec["first_name"],
        last_name=neha_spec["last_name"],
    )
    neha_profile, _ = UserProfile.objects.get_or_create(user=neha)
    neha_profile.role = UserProfile.Role.ADMIN
    neha_profile.save(update_fields=["role", "updated_at"])
    results.append("created Neha as bootstrap admin")

    public_client = APIClient()
    users: dict[str, dict] = {
        "neha": {
            "id": neha.id,
            "username": neha.username,
            "email": neha.email,
            "first_name": neha.first_name,
            "last_name": neha.last_name,
            "role": "admin",
        }
    }

    for spec in TEAM[1:]:
        users[spec["key"]] = api(
            public_client,
            "post",
            "/api/v1/auth/register/",
            data={
                "username": spec["username"],
                "email": spec["email"],
                "password": PASSWORD,
                "first_name": spec["first_name"],
                "last_name": spec["last_name"],
            },
            expected=(201,),
            label=f"register {spec['key']}",
        )
    expect(User.objects.count() == len(TEAM), "team user count mismatch after registration")
    results.append("registered ecommerce delivery team")

    neha_client, _ = login("neha@taskflow.local", label="login neha")
    biswajit_client, biswajit_tokens = login("biswajit@taskflow.local", label="login biswajit")
    preety_client, _ = login("preety@taskflow.local", label="login preety")
    pavan_client, _ = login("pavan@taskflow.local", label="login pavan")
    sourav_client, _ = login("sourav@taskflow.local", label="login sourav")
    pratikshya_client, _ = login("pratikshya@taskflow.local", label="login pratikshya")
    results.append("logged in core scenario users")

    refreshed = api(
        public_client,
        "post",
        "/api/v1/auth/refresh/",
        data={"refresh": biswajit_tokens["refresh"]},
        expected=(200,),
        label="refresh biswajit access token",
    )
    expect(bool(refreshed["access"]), "token refresh did not return an access token")

    biswajit_me = api(
        biswajit_client,
        "get",
        "/api/v1/auth/me/",
        expected=(200,),
        label="biswajit me",
    )
    expect(biswajit_me["email"] == "biswajit@taskflow.local", "me endpoint returned wrong user")

    biswajit_me = api(
        biswajit_client,
        "patch",
        "/api/v1/auth/me/",
        data={
            "first_name": "Biswajit",
            "last_name": "Panda",
            "avatar_url": "https://example.com/avatars/biswajit.png",
        },
        expected=(200,),
        label="patch biswajit profile",
    )
    expect(biswajit_me["avatar_url"] == "https://example.com/avatars/biswajit.png", "avatar update did not persist")

    users_list = api(
        neha_client,
        "get",
        "/api/v1/auth/users/?page_size=100",
        expected=(200,),
        label="list users",
    )
    expect(users_list["count"] == len(TEAM), "user management count mismatch")

    pratikshya_updated = api(
        neha_client,
        "patch",
        f"/api/v1/auth/users/{users['pratikshya']['id']}/",
        data={"role": "admin"},
        expected=(200,),
        label="promote pratikshya to admin",
    )
    expect(pratikshya_updated["role"] == "admin", "product owner role update did not persist")
    results.append("verified auth, me, token refresh, and user management")

    ecom_project = api(
        neha_client,
        "post",
        "/api/v1/projects/",
        data={
            "name": "Ecommerce Platform",
            "key": "ECOM",
            "description": "Main storefront and checkout delivery workspace.",
        },
        expected=(201,),
        label="create ecommerce project",
    )
    ops_project = api(
        pratikshya_client,
        "post",
        "/api/v1/projects/",
        data={
            "name": "Release Operations",
            "key": "RELOPS",
            "description": "Release planning, deployment checks, and operational readiness.",
        },
        expected=(201,),
        label="create release ops project",
    )
    ecom_project_id = ecom_project["id"]

    projects_list = api(
        biswajit_client,
        "get",
        "/api/v1/projects/?page_size=100",
        expected=(200,),
        label="list projects",
    )
    expect(projects_list["count"] == 2, "project list count mismatch")

    ecom_detail = api(
        biswajit_client,
        "get",
        f"/api/v1/projects/{ecom_project_id}/",
        expected=(200,),
        label="ecommerce project detail",
    )
    expect(ecom_detail["key"] == "ECOM", "project detail returned wrong project")

    patched_project = api(
        neha_client,
        "patch",
        f"/api/v1/projects/{ecom_project_id}/",
        data={"description": "Sprint delivery workspace for the ecommerce rollout."},
        expected=(200,),
        label="patch ecommerce project",
    )
    expect("Sprint delivery workspace" in patched_project["description"], "project patch did not persist")

    temp_project = api(
        neha_client,
        "post",
        "/api/v1/projects/",
        data={
            "name": "Temporary QA Sandbox",
            "key": "QATMP",
            "description": "Temporary project used to verify delete behavior.",
        },
        expected=(201,),
        label="create temp project",
    )
    api(
        neha_client,
        "delete",
        f"/api/v1/projects/{temp_project['id']}/",
        expected=(204,),
        label="delete temp project",
    )
    results.append("verified project creation, listing, update, and delete")

    labels = {}
    for name, color in (
        ("Frontend", "#2563EB"),
        ("Backend", "#0F766E"),
        ("QA", "#F59E0B"),
        ("DevOps", "#7C3AED"),
        ("Product", "#DB2777"),
    ):
        label = api(
            neha_client,
            "post",
            f"/api/v1/projects/{ecom_project_id}/labels/",
            data={"name": name, "color": color},
            expected=(201,),
            label=f"create {name} label",
        )
        labels[name.lower()] = label

    temp_label = api(
        neha_client,
        "post",
        f"/api/v1/projects/{ecom_project_id}/labels/",
        data={"name": "Temp", "color": "#94A3B8"},
        expected=(201,),
        label="create temp label",
    )
    labels_list = api(
        biswajit_client,
        "get",
        f"/api/v1/projects/{ecom_project_id}/labels/?page_size=100",
        expected=(200,),
        label="list labels",
    )
    expect(labels_list["count"] == 6, "label list count mismatch before temp delete")
    api(
        neha_client,
        "delete",
        f"/api/v1/labels/{temp_label['id']}/",
        expected=(204,),
        label="delete temp label",
    )
    results.append("verified label creation, listing, and delete")

    sprints = {
        "sprint_1": api(
            neha_client,
            "post",
            f"/api/v1/projects/{ecom_project_id}/sprints/",
            data={
                "name": "Sprint 1",
                "goal": "Storefront and checkout baseline",
                "start_date": "2026-04-07",
                "end_date": "2026-04-18",
                "status": "active",
            },
            expected=(201,),
            label="create sprint 1",
        ),
        "sprint_2": api(
            neha_client,
            "post",
            f"/api/v1/projects/{ecom_project_id}/sprints/",
            data={
                "name": "Sprint 2",
                "goal": "Release hardening and QA",
                "start_date": "2026-04-21",
                "end_date": "2026-05-02",
                "status": "planned",
            },
            expected=(201,),
            label="create sprint 2",
        ),
        "sprint_3": api(
            neha_client,
            "post",
            f"/api/v1/projects/{ecom_project_id}/sprints/",
            data={
                "name": "Sprint 3",
                "goal": "Post-launch stabilization",
                "start_date": "2026-05-05",
                "end_date": "2026-05-16",
                "status": "planned",
            },
            expected=(201,),
            label="create sprint 3",
        ),
    }
    results.append("verified sprint creation and planning structure")

    def create_task(client: APIClient, label: str, payload: dict):
        return api(
            client,
            "post",
            f"/api/v1/projects/{ecom_project_id}/tasks/",
            data=payload,
            expected=(201,),
            label=label,
        )

    tasks = {
        "catalog_ui": create_task(
            biswajit_client,
            "create catalog ui task",
            {
                "title": "Build product listing page",
                "description": "Preety will implement the storefront listing page with responsive grid behavior.",
                "status": "open",
                "priority": "high",
                "assignee_id": users["preety"]["id"],
                "sprint_id": sprints["sprint_1"]["id"],
                "due_date": "2026-04-12",
                "estimated_hours": 14,
                "logged_hours": 4,
                "label_ids": [labels["frontend"]["id"]],
                "create_default_subtasks": True,
            },
        ),
        "checkout_api": create_task(
            biswajit_client,
            "create checkout api task",
            {
                "title": "Implement cart and checkout APIs",
                "description": "Pavan owns the order, cart, and payment integration layer.",
                "status": "in_progress",
                "priority": "critical",
                "assignee_id": users["pavan"]["id"],
                "sprint_id": sprints["sprint_1"]["id"],
                "due_date": "2026-04-01",
                "estimated_hours": 18,
                "logged_hours": 9,
                "label_ids": [labels["backend"]["id"]],
                "create_default_subtasks": True,
            },
        ),
        "cicd": create_task(
            biswajit_client,
            "create cicd task",
            {
                "title": "Set up CI/CD for staging",
                "description": "Prince will wire deployment pipelines and rollout checks for staging.",
                "status": "open",
                "priority": "medium",
                "assignee_id": users["prince"]["id"],
                "sprint_id": sprints["sprint_2"]["id"],
                "due_date": "2026-04-15",
                "estimated_hours": 10,
                "logged_hours": 2,
                "label_ids": [labels["devops"]["id"]],
                "create_default_subtasks": True,
            },
        ),
        "backlog": create_task(
            pratikshya_client,
            "create backlog task",
            {
                "title": "Prepare sprint backlog",
                "description": "Neha and Pratikshya will finalize scope for the next sprint.",
                "status": "open",
                "priority": "high",
                "assignee_id": users["neha"]["id"],
                "sprint_id": sprints["sprint_2"]["id"],
                "due_date": "2026-04-09",
                "estimated_hours": 8,
                "logged_hours": 3,
                "label_ids": [labels["product"]["id"]],
                "create_default_subtasks": True,
            },
        ),
        "regression": create_task(
            biswajit_client,
            "create regression task",
            {
                "title": "Regression test checkout flow",
                "description": "Sourav will validate happy path, failure path, and retry flows.",
                "status": "blocked",
                "priority": "high",
                "assignee_id": users["sourav"]["id"],
                "sprint_id": sprints["sprint_2"]["id"],
                "due_date": "2026-04-11",
                "estimated_hours": 12,
                "logged_hours": 5,
                "label_ids": [labels["qa"]["id"]],
                "create_default_subtasks": True,
            },
        ),
        "smoke": create_task(
            sourav_client,
            "create smoke test task",
            {
                "title": "Smoke test release candidate",
                "description": "Bibhu will run regression smoke checks on the latest release candidate.",
                "status": "open",
                "priority": "medium",
                "assignee_id": users["bibhu"]["id"],
                "sprint_id": sprints["sprint_2"]["id"],
                "due_date": "2026-04-13",
                "estimated_hours": 6,
                "logged_hours": 1,
                "label_ids": [labels["qa"]["id"]],
                "create_default_subtasks": True,
            },
        ),
        "ui_refresh": create_task(
            preety_client,
            "create ui refresh task",
            {
                "title": "Refresh PDP hero layout",
                "description": "Sharmistha will assist with the hero section spacing and CTA alignment.",
                "status": "open",
                "priority": "medium",
                "assignee_id": users["sharmistha"]["id"],
                "sprint_id": sprints["sprint_3"]["id"],
                "due_date": "2026-04-14",
                "estimated_hours": 9,
                "logged_hours": 1,
                "label_ids": [labels["frontend"]["id"]],
                "create_default_subtasks": True,
            },
        ),
    }

    tasks_list = api(
        biswajit_client,
        "get",
        f"/api/v1/projects/{ecom_project_id}/tasks/?page_size=100",
        expected=(200,),
        label="list ecommerce tasks",
    )
    expect(tasks_list["count"] == 7, "task list count mismatch")

    checkout_detail = api(
        biswajit_client,
        "get",
        f"/api/v1/tasks/{tasks['checkout_api']['id']}/",
        expected=(200,),
        label="checkout api task detail",
    )
    expect(checkout_detail["priority"] == "critical", "task detail returned wrong priority")
    expect(checkout_detail["labels"][0]["name"] == "Backend", "task detail did not return backend label")
    expect(len(checkout_detail["subtasks"]) == 4, "default subtasks were not generated for checkout task")

    updated_catalog = api(
        preety_client,
        "patch",
        f"/api/v1/tasks/{tasks['catalog_ui']['id']}/",
        data={
            "description": "Responsive listing page implementation has started for tablet and desktop.",
            "status": "in_progress",
            "priority": "high",
            "assignee_id": users["preety"]["id"],
            "sprint_id": sprints["sprint_1"]["id"],
            "due_date": "2026-04-12",
            "estimated_hours": 14,
            "logged_hours": 6,
            "label_ids": [labels["frontend"]["id"]],
        },
        expected=(200,),
        label="patch catalog task",
    )
    expect(updated_catalog["status"] == "in_progress", "catalog task did not move to in_progress")

    updated_checkout = api(
        pavan_client,
        "patch",
        f"/api/v1/tasks/{tasks['checkout_api']['id']}/",
        data={
            "description": "Cart API is complete and payment gateway callbacks are under integration testing.",
            "status": "in_progress",
            "priority": "critical",
            "assignee_id": users["pavan"]["id"],
            "sprint_id": sprints["sprint_1"]["id"],
            "due_date": "2026-04-01",
            "estimated_hours": 18,
            "logged_hours": 11,
            "label_ids": [labels["backend"]["id"]],
        },
        expected=(200,),
        label="patch checkout task",
    )
    expect(updated_checkout["assignee"]["email"] == "pavan@taskflow.local", "checkout task assignee changed unexpectedly")

    reordered_regression = api(
        sourav_client,
        "patch",
        f"/api/v1/tasks/{tasks['regression']['id']}/reorder/",
        data={"status": "resolved", "position": 0},
        expected=(200,),
        label="reorder regression task",
    )
    expect(reordered_regression["status"] == "resolved", "reorder endpoint did not move regression task to resolved")

    board = api(
        biswajit_client,
        "get",
        f"/api/v1/projects/{ecom_project_id}/board/",
        expected=(200,),
        label="project board",
    )
    expect(len(board["open"]) == 4, "board open column count mismatch")
    expect(len(board["in_progress"]) == 2, "board in_progress column count mismatch")
    expect(len(board["blocked"]) == 0, "board blocked column count mismatch")
    expect(len(board["resolved"]) == 1, "board resolved column count mismatch")
    results.append("verified task create, detail, update, reorder, and board workflows")

    sourav_comment = api(
        sourav_client,
        "post",
        f"/api/v1/tasks/{tasks['checkout_api']['id']}/comments/",
        data={"content": "Regression coverage is ready for checkout retry scenarios."},
        expected=(201,),
        label="create sourav comment",
    )
    bibhu_comment = api(
        login("bibhu@taskflow.local", label="login bibhu for comments")[0],
        "post",
        f"/api/v1/tasks/{tasks['smoke']['id']}/comments/",
        data={"content": "I will run the release candidate smoke suite after the next deploy."},
        expected=(201,),
        label="create bibhu comment",
    )

    comments_list = api(
        biswajit_client,
        "get",
        f"/api/v1/tasks/{tasks['checkout_api']['id']}/comments/",
        expected=(200,),
        label="list checkout comments",
    )
    expect(comments_list["count"] == 1, "checkout comments count mismatch")

    updated_comment = api(
        sourav_client,
        "patch",
        f"/api/v1/comments/{sourav_comment['id']}/",
        data={"content": "Regression coverage is ready for checkout retry and payment failure scenarios."},
        expected=(200,),
        label="update sourav comment",
    )
    expect("payment failure" in updated_comment["content"], "comment patch did not persist")

    api(
        neha_client,
        "delete",
        f"/api/v1/comments/{bibhu_comment['id']}/",
        expected=(204,),
        label="admin delete bibhu comment",
    )

    task_activity = api(
        biswajit_client,
        "get",
        f"/api/v1/tasks/{tasks['checkout_api']['id']}/activity/?page_size=100",
        expected=(200,),
        label="checkout task activity",
    )
    expect(task_activity["count"] >= 2, "task activity did not capture scenario events")

    project_activity = api(
        biswajit_client,
        "get",
        f"/api/v1/projects/{ecom_project_id}/activity/?page_size=100",
        expected=(200,),
        label="ecommerce project activity",
    )
    expect(project_activity["count"] >= 8, "project activity feed is smaller than expected")

    global_activity = api(
        neha_client,
        "get",
        "/api/v1/activity/?page_size=100",
        expected=(200,),
        label="global activity",
    )
    expect(global_activity["count"] >= project_activity["count"], "global activity did not include project activity")
    results.append("verified comments and audit activity flows")

    pavan_dashboard = api(
        pavan_client,
        "get",
        "/api/v1/dashboard/stats/",
        expected=(200,),
        label="pavan dashboard stats",
    )
    expect(pavan_dashboard["total_tasks"] == 7, "dashboard total_tasks mismatch")
    expect(pavan_dashboard["overdue_count"] == 1, "dashboard overdue count mismatch")
    expect(pavan_dashboard["my_tasks_count"] == 1, "dashboard my_tasks_count mismatch for Pavan")
    expect(pavan_dashboard["by_status"]["open"] == 4, "dashboard open count mismatch")
    expect(pavan_dashboard["by_status"]["in_progress"] == 2, "dashboard in_progress count mismatch")
    expect(pavan_dashboard["by_status"]["resolved"] == 1, "dashboard resolved count mismatch")
    expect(len(pavan_dashboard["team_time_allocation"]) >= 1, "team time allocation is unexpectedly empty")
    results.append("verified dashboard aggregation for the seeded ecommerce scenario")

    temp_task = create_task(
        biswajit_client,
        "create temp cleanup task",
        {
            "title": "Temporary cleanup task",
            "description": "Used only to verify delete behavior.",
            "status": "open",
            "priority": "low",
            "assignee_id": users["biswajit"]["id"],
            "sprint_id": sprints["sprint_3"]["id"],
            "due_date": "2026-04-16",
            "estimated_hours": 4,
            "logged_hours": 0,
            "label_ids": [labels["backend"]["id"]],
            "create_default_subtasks": False,
        },
    )
    api(
        biswajit_client,
        "delete",
        f"/api/v1/tasks/{temp_task['id']}/",
        expected=(204,),
        label="delete temp task",
    )
    results.append("verified task delete while preserving the main seeded dataset")

    print("Ecommerce team smoke test passed")
    print(f"Users seeded: {len(TEAM)}")
    print("Projects seeded: 2")
    print("Scenario users use password: TaskFlow@2026")
    print("Primary project: ECOM (Ecommerce Platform)")
    for item in results:
        print(f"- {item}")


if __name__ == "__main__":
    main()
