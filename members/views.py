from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
from .models import Project, Sprint, Task, UserProfile
from django.contrib.auth.models import User


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid credentials. Please try again.')

    return render(request, 'members/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    today = timezone.now().date()

    # Ensure profile exists
    UserProfile.objects.get_or_create(user=user)

    # Projects for this user
    user_projects = Project.objects.filter(members=user, status='active')

    # Urgent tasks: high/critical priority, not done, assigned to user
    urgent_tasks = Task.objects.filter(
        assignee=user,
        status__in=['todo', 'in_progress', 'review'],
        priority__in=['critical', 'high']
    ).select_related('project', 'sprint')[:8]

    # Overdue tasks
    overdue_tasks = Task.objects.filter(
        assignee=user,
        due_date__lt=today,
        status__in=['todo', 'in_progress', 'review', 'backlog']
    ).select_related('project')[:5]

    # Active sprints across user's projects
    active_sprints = Sprint.objects.filter(
        project__in=user_projects,
        status='active'
    ).select_related('project')[:4]

    # My tasks in progress
    in_progress_tasks = Task.objects.filter(
        assignee=user,
        status='in_progress'
    ).select_related('project', 'sprint')[:6]

    # Stats
    total_tasks = Task.objects.filter(assignee=user).count()
    done_tasks = Task.objects.filter(assignee=user, status='done').count()
    active_projects_count = user_projects.count()

    # Recent activity (tasks updated recently in user's projects)
    recent_tasks = Task.objects.filter(
        project__in=user_projects
    ).order_by('-updated_at').select_related('project', 'assignee')[:5]

    context = {
        'user_projects': user_projects,
        'urgent_tasks': urgent_tasks,
        'overdue_tasks': overdue_tasks,
        'active_sprints': active_sprints,
        'in_progress_tasks': in_progress_tasks,
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
        'active_projects_count': active_projects_count,
        'recent_tasks': recent_tasks,
        'today': today,
    }
    return render(request, 'members/dashboard.html', context)


@login_required
def my_tasks(request):
    user = request.user
    today = timezone.now().date()

    status_filter = request.GET.get('status', 'all')
    priority_filter = request.GET.get('priority', 'all')
    project_filter = request.GET.get('project', 'all')

    tasks = Task.objects.filter(assignee=user).select_related('project', 'sprint')

    if status_filter != 'all':
        tasks = tasks.filter(status=status_filter)
    if priority_filter != 'all':
        tasks = tasks.filter(priority=priority_filter)
    if project_filter != 'all':
        tasks = tasks.filter(project_id=project_filter)

    tasks = tasks.order_by('status', '-priority', 'due_date')

    user_projects = Project.objects.filter(members=user)

    context = {
        'tasks': tasks,
        'user_projects': user_projects,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'project_filter': project_filter,
        'today': today,
    }
    return render(request, 'members/my_tasks.html', context)


@login_required
def project_detail(request, project_id):
    project = get_object_or_404(Project, id=project_id, members=request.user)
    today = timezone.now().date()

    sprints = project.sprints.all().order_by('-start_date')
    active_sprint = sprints.filter(status='active').first()

    # Kanban board for active sprint or all tasks
    sprint_id = request.GET.get('sprint', None)
    if sprint_id:
        sprint = get_object_or_404(Sprint, id=sprint_id, project=project)
        board_tasks = sprint.tasks.all().select_related('assignee', 'sprint')
    elif active_sprint:
        sprint = active_sprint
        board_tasks = active_sprint.tasks.all().select_related('assignee', 'sprint')
    else:
        sprint = None
        board_tasks = project.tasks.filter(sprint__isnull=True).select_related('assignee')

    # Group tasks by status
    kanban = {
        'backlog': board_tasks.filter(status='backlog'),
        'todo': board_tasks.filter(status='todo'),
        'in_progress': board_tasks.filter(status='in_progress'),
        'review': board_tasks.filter(status='review'),
        'done': board_tasks.filter(status='done'),
    }

    team_members = project.members.all().select_related('profile')

    context = {
        'project': project,
        'sprints': sprints,
        'active_sprint': active_sprint,
        'current_sprint': sprint,
        'kanban': kanban,
        'team_members': team_members,
        'today': today,
    }
    return render(request, 'members/project_detail.html', context)


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id, project__members=request.user)
    return render(request, 'members/task_detail.html', {'task': task})
