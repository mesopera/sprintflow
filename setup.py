#!/usr/bin/env python
"""
Setup script: runs migrations, creates superuser, and seeds sample data.
Run: python setup.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sprintflow.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Run migrations first
os.system(f"{sys.executable} manage.py migrate --run-syncdb")
os.system(f"{sys.executable} manage.py collectstatic --noinput 2>/dev/null || true")

django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta
from members.models import Project, Sprint, Task, ProjectMembership, UserProfile

print("\n🚀 Setting up SprintFlow demo data...\n")

# Create users
def make_user(username, password, first, last, email, title, color):
    u, created = User.objects.get_or_create(username=username, defaults={
        'first_name': first, 'last_name': last, 'email': email, 'is_staff': True
    })
    if created:
        u.set_password(password)
        u.save()
        print(f"  ✓ Created user: {username}")
    profile, _ = UserProfile.objects.get_or_create(user=u)
    profile.job_title = title
    profile.avatar_color = color
    profile.save()
    return u

admin_user = make_user('admin', 'admin123', 'Alex', 'Torres', 'admin@sprintflow.io', 'Project Admin', '#7c6af7')
admin_user.is_superuser = True
admin_user.save()

alice = make_user('alice', 'alice123', 'Alice', 'Chen', 'alice@sprintflow.io', 'Frontend Engineer', '#34d399')
bob   = make_user('bob',   'bob123',   'Bob',   'Kim',  'bob@sprintflow.io',   'Backend Engineer',  '#60a5fa')
carol = make_user('carol', 'carol123', 'Carol', 'Wu',   'carol@sprintflow.io', 'UX Designer',       '#f472b6')

today = date.today()

# Create Projects
def make_project(name, description, members_roles):
    p, created = Project.objects.get_or_create(name=name, defaults={'description': description, 'status': 'active'})
    if created:
        print(f"  ✓ Created project: {name}")
    for user, role in members_roles:
        ProjectMembership.objects.get_or_create(user=user, project=p, defaults={'role': role})
    return p

p1 = make_project(
    'Phoenix Platform',
    'A next-generation analytics platform with real-time data processing, custom dashboards, and ML-powered insights.',
    [(admin_user, 'admin'), (alice, 'lead'), (bob, 'member'), (carol, 'member')]
)

p2 = make_project(
    'Mobile App v2',
    'Complete redesign of the mobile application with improved UX, offline support, and push notifications.',
    [(admin_user, 'admin'), (alice, 'member'), (carol, 'lead')]
)

# Create Sprints
def make_sprint(project, name, goal, start_offset, end_offset, status):
    s, created = Sprint.objects.get_or_create(
        project=project, name=name,
        defaults={
            'goal': goal,
            'start_date': today + timedelta(days=start_offset),
            'end_date': today + timedelta(days=end_offset),
            'status': status,
        }
    )
    return s

s1 = make_sprint(p1, 'Sprint 7 — Data Pipeline', 'Complete real-time ingestion and stream processing', -10, 4, 'active')
s2 = make_sprint(p1, 'Sprint 8 — Dashboards', 'Build custom dashboard builder with drag-and-drop', 5, 18, 'planning')
s3 = make_sprint(p1, 'Sprint 6 — Auth', 'Implement SSO and role-based access control', -25, -12, 'completed')

s4 = make_sprint(p2, 'Sprint 3 — Redesign', 'New navigation, onboarding flow, and dark mode', -7, 7, 'active')
s5 = make_sprint(p2, 'Sprint 4 — Offline', 'Offline sync, local storage, and conflict resolution', 8, 21, 'planning')

print("  ✓ Created sprints")

# Tasks for p1, s1 (active sprint)
tasks_data = [
    # (project, sprint, title, assignee, priority, status, type, story_points, due_offset)
    (p1, s1, 'Implement Kafka consumer for event stream', bob, 'critical', 'in_progress', 'feature', 8, 2),
    (p1, s1, 'Fix memory leak in data aggregation service', bob, 'critical', 'review', 'bug', 3, 0),
    (p1, s1, 'Design data pipeline architecture diagram', carol, 'high', 'done', 'docs', 2, -2),
    (p1, s1, 'Set up Redis caching layer', bob, 'high', 'todo', 'feature', 5, 3),
    (p1, s1, 'Write unit tests for ingestion module', alice, 'medium', 'in_progress', 'task', 3, 2),
    (p1, s1, 'Update API rate limiting logic', alice, 'high', 'todo', 'improvement', 3, 1),
    (p1, s1, 'SQL query performance tuning', bob, 'medium', 'backlog', 'improvement', 5, 4),

    # Sprint 2 (dashboard)
    (p1, s2, 'Design drag-and-drop widget system', carol, 'high', 'backlog', 'feature', 8, 10),
    (p1, s2, 'Build chart component library', alice, 'high', 'backlog', 'feature', 5, 12),

    # p1 backlog
    (p1, None, 'Implement data export to CSV/Excel', alice, 'medium', 'backlog', 'feature', 3, None),
    (p1, None, 'Add dark mode support', carol, 'low', 'backlog', 'improvement', 2, None),

    # p2 sprint 3 (active)
    (p2, s4, 'Redesign navigation tab bar', carol, 'critical', 'in_progress', 'feature', 5, 3),
    (p2, s4, 'Implement dark mode toggle', alice, 'high', 'in_progress', 'feature', 3, 4),
    (p2, s4, 'Fix crash on iOS 17.2 deep link', alice, 'critical', 'review', 'bug', 2, 0),
    (p2, s4, 'New onboarding flow screens', carol, 'high', 'todo', 'feature', 8, 5),
    (p2, s4, 'Push notification permission flow', alice, 'medium', 'backlog', 'feature', 3, 7),

    # Overdue tasks
    (p1, s1, 'Migrate legacy auth tokens', bob, 'high', 'in_progress', 'task', 3, -3),
    (p2, s4, 'Fix broken deep link on Android', alice, 'critical', 'todo', 'bug', 2, -5),
]

for proj, sprint, title, assignee, priority, status, ttype, pts, due_offset in tasks_data:
    due = (today + timedelta(days=due_offset)) if due_offset is not None else None
    t, created = Task.objects.get_or_create(
        project=proj, title=title,
        defaults={
            'sprint': sprint,
            'assignee': assignee,
            'reporter': admin_user,
            'priority': priority,
            'status': status,
            'task_type': ttype,
            'story_points': pts,
            'due_date': due,
        }
    )

print("  ✓ Created tasks")

print("""
╔══════════════════════════════════════════════════════════╗
║              SprintFlow setup complete! 🎉               ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  Run the server:                                         ║
║    python manage.py runserver                            ║
║                                                          ║
║  Open: http://localhost:8000                             ║
║                                                          ║
║  Demo accounts:                                          ║
║    admin  / admin123  (Admin + Superuser)                ║
║    alice  / alice123  (Frontend Engineer)                ║
║    bob    / bob123    (Backend Engineer)                  ║
║    carol  / carol123  (UX Designer)                      ║
║                                                          ║
║  Django admin: http://localhost:8000/admin/              ║
╚══════════════════════════════════════════════════════════╝
""")
