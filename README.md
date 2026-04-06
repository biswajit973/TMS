# TaskFlow

TaskFlow is a lightweight task and workflow management system for small-to-mid teams.

- Frontend: Angular 17+
- Backend: Django 5.x + Django REST Framework
- Database: SQLite3
- Auth: JWT with SimpleJWT

## Workspace Layout

```text
TMS/
  backend/   # Django API
  frontend/  # Angular Application
  docs/      # API usage documentation
```

## Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Frontend Setup

```bash
cd frontend
npm install
npm start
```
