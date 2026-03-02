# SprintFlow — Project Management App

A Django-based project management tool with sprint planning, kanban boards, and member dashboards.

## Quick Start

```bash
# 1. Install Django
pip install -r requirements.txt

# 2. Run setup (migrations + demo data)
python setup.py

# 3. Start the server
python manage.py runserver
```

Then open http://localhost:8000

## Demo Accounts

| Username | Password   | Role              |
|----------|-----------|-------------------|
| admin    | admin123  | Admin + Superuser |
| alice    | alice123  | Frontend Engineer |
| bob      | bob123    | Backend Engineer  |
| carol    | carol123  | UX Designer       |

Admin panel: http://localhost:8000/admin/

## Structure

```
sprintflow/
├── manage.py
├── setup.py            # One-shot setup + seed
├── requirements.txt
├── sprintflow/         # Project config
│   ├── settings.py
│   └── urls.py
└── members/            # Main app
    ├── models.py       # Project, Sprint, Task, UserProfile
    ├── views.py        # Dashboard, Tasks, Project detail
    ├── urls.py
    ├── admin.py
    └── templates/
        └── members/
            ├── base.html
            ├── login.html
            ├── dashboard.html
            ├── my_tasks.html
            ├── project_detail.html
            └── task_detail.html
```

## Pages (Member UI)

- `/login/` — Sign in page
- `/dashboard/` — Overview with urgent tasks, active sprints, stats
- `/tasks/` — Full task list with filters (status, priority, project)
- `/projects/<id>/` — Kanban board per sprint + team view
- `/tasks/<id>/` — Task detail view

## Admin Panel

Use `/admin/` to:
- Create projects and assign members
- Create sprints with date ranges
- Create tasks and assign to sprint/member
- Set priorities, story points, due dates

## What's Next (Phase 2)

- Admin UI for requirements → sprint planning
- AI-powered workload distribution
- Task comments and file attachments
- Notifications and mentions
- Burndown charts and velocity tracking
