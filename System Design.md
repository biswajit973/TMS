# System Design & Architecture

This document explains how TaskFlow is built, including its architecture, tech stack, database, and system security.

## 1. High-Level Architecture

TaskFlow uses a standard client-server model:
*   **Frontend:** Built with Angular (version 17+). It connects to the backend through REST API calls.
*   **Backend:** A Django REST Framework API that handles business logic and talks to the database.
*   **Database:** A single SQLite3 database, which makes local development and deployment easy.
*   **Authentication:** We use JSON Web Tokens (JWT) to secure user sessions.

## 2. Technology Stack

### Frontend
- **Framework:** Angular 17+
- **Styling:** SCSS, Angular CDK
- **HTTP:** Angular HttpClient

### Backend
- **Framework:** Django 5.x
- **API Engine:** Django REST Framework (DRF)
- **Authentication:** djangorestframework-simplejwt 
- **Database:** SQLite3

## 3. Database Schema

The database relies on Django's built-in models with foreign keys linking related tables. 

**Main Models:**
*   **User & Profile:** Stores user details and whether they are an `admin` or a regular `user`.
*   **Project:** Contains sprints and tasks.
*   **Sprint:** Useful for grouping tasks by time status (`planned`, `active`, `completed`).
*   **Task:** The main work item. Tasks have a `status` (open, in progress, resolved), priority, due date, and can have parent-child subtask relationships.
*   **Comment & ActivityLog:** Used for adding discussion threads to tasks and tracking what changes were made.

## 4. Backend Details

The Django backend is split into multiple apps so the code stays organized:

1.  `accounts`: Handles login, JWT generation, and user roles.
2.  `projects`: Manages projects, sprints, and labels.
3.  `tasks`: Handles standard task CRUD.
4.  `comments`: Adds comments to specific tasks.
5.  `audit`: Uses Django signals (`pre_save` and `post_save`) to automatically log whenever a model changes without cluttering up our views.

## 5. Frontend Details

The Angular app uses standalone components to load quickly and keep the codebase easy to read.

**Main Routes:**
*   **Dashboard (`/dashboard`):** Shows charts and summary data from the API about over-due tasks and team workload.
*   **Kanban Board (`/projects/:id/board`):** Uses `@angular/cdk/drag-drop` to visually move tasks between lists. When a task is dropped, the app sends a PATCH request to update the database.
*   **Task Detail:** A popup component that slides in over the board so users can edit tasks without navigating to a new page.
*   **Project Settings:** A place to manage the project's sprints and labels. 

**Services:**
*   **AuthService**: Manages the JWT tokens (including refreshing them) and handles login behavior.
*   **ApiService**: A wrapper for standard HTTP requests.
*   **NotificationService / ConfirmDialogService**: Custom services that display success/error popups and confirmation modals when a user tries to delete something.

## 6. Security

TaskFlow is secured by Role-Based Access Control (RBAC):
*   **Admins:** Can create and delete projects, and manage all users.
*   **Regular Users:** Can only edit tasks assigned to them, and can only delete their own comments.
*   **Token Security:** JWT access tokens expire quickly, while longer-lived refresh tokens keep users logged in.
