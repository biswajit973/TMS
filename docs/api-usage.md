# API Documentation

This outlines the REST API endpoints for the TaskFlow backend. The API is built with Django REST Framework and uses JSON for all request and response bodies. We use JWT (JSON Web Tokens) for authentication.

## Base URL
Local Development: `http://127.0.0.1:8000/api/v1/`

---

## 1. Authentication (`/auth/`)

The API requires a Bearer token in the `Authorization` header for all protected routes:
`Authorization: Bearer <access_token>`

### Endpoints
- **`POST /auth/register/`** — Register a new account.
- **`POST /auth/login/`** — Obtain JWT access and refresh tokens.
  - _Payload:_ `{ "email": "user@example.com", "password": "password" }`
  - _Returns:_ `{ "access": "...", "refresh": "..." }`
- **`GET /auth/me/`** — Retrieve the authenticated user's profile.
- **`PATCH /auth/me/`** — Update the authenticated user's profile (e.g. `first_name`).
- **`GET /auth/users/`** — List all system users (Admin or regular auth depending on access).
- **`PATCH /auth/users/<id>/`** — Update a user's role (Admin only).

---

## 2. Projects (`/projects/`)

Projects represent a Workspace containing tasks, sprints, and labels.

### Endpoints
- **`GET /projects/`** — List all projects.
- **`POST /projects/`** — Create a new project (Admin only).
- **`GET /projects/<id>/`** — Retrieve a specific project.
- **`PATCH /projects/<id>/`** — Update project details (Owner or Admin).
- **`DELETE /projects/<id>/`** — Permanently delete a project and all its contents (Admin only).

---

## 3. Tasks & Kanban Board (`/projects/<id>/tasks/` & `/tasks/`)

Tasks are scoped to projects but support standalone endpoints for drag-and-drop operations and detailed views.

### Common Task Fields
`title`, `description`, `status` (OPEN, IN_PROGRESS, BLOCKED, RESOLVED), `priority` (LOW, MEDIUM, HIGH, URGENT), `assignee`, `sprint`, `labels`, `estimated_hours`, `parent_task` (for subtasks).

### Endpoints
- **`GET /projects/<project_id>/tasks/`** — List top-level tasks for a project. Supports filters: `?assignee=1`, `?status=OPEN`, `?sprint=2`.
- **`POST /projects/<project_id>/tasks/`** — Create a task in a project. Automatically generates default subtasks unless `generate_subtasks=False` is provided.
- **`GET /tasks/<id>/`** — Retrieve a specific task (includes subtasks and relationships).
- **`PATCH /tasks/<id>/`** — Update task details.
- **`POST /tasks/<id>/reorder/`** — Specific endpoint for Kanban drag-and-drop.
  - _Payload:_ `{ "status": "IN_PROGRESS", "insert_before_id": 42 }`

---

## 4. Labels & Sprints (`/projects/<id>/labels/` & `/projects/<id>/sprints/`)

- **`GET /projects/<project_id>/labels/`** — List labels for a project.
- **`POST /projects/<project_id>/labels/`** — Create a new label (Admin only).
- **`DELETE /labels/<id>/`** — Delete a label (Admin only).
- **`GET /projects/<project_id>/sprints/`** — List sprints for a project.
- **`POST /projects/<project_id>/sprints/`** — Create a new sprint (Owner/Admin).
- **`DELETE /sprints/<id>/`** — Delete a sprint (Owner/Admin).

---

## 5. Comments (`/tasks/<id>/comments/`)

- **`GET /tasks/<task_id>/comments/`** — View comments on a task.
- **`POST /tasks/<task_id>/comments/`** — Post a comment on a task.
- **`PATCH /comments/<id>/`** — Edit your own comment.
- **`DELETE /comments/<id>/`** — Delete your own comment (or deleted by Admin).

---

## 6. Audit Logging (`/activity/`)

The system automatically logs business actions via Django Signals.

- **`GET /tasks/<task_id>/activity/`** — View activity history for a specific task.
- **`GET /projects/<project_id>/activity/`** — View activity history for a specific project.
- **`GET /activity/`** — View global system activity (Admin only).

---

## 7. Dashboard (`/dashboard/stats/`)

Aggregated statistics for the authenticated user's workspace overview.

- **`GET /dashboard/stats/`** — Returns aggregated data:
  - `total_tasks`: Count of top-level tasks.
  - `by_status`: Count distribution across all statuses.
  - `overdue_count`: Number of unresolved tasks past their `due_date`.
  - `my_tasks`: List of the top 5 urgent tasks assigned to the user.
  - `team_time_allocation`: Hours estimated/logged per assignee.
  - `recent_activity`: 10 most recent global activity events.
