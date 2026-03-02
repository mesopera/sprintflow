from django.contrib import admin
from .models import Project, ProjectMembership, Sprint, Task, UserProfile


class ProjectMembershipInline(admin.TabularInline):
    model = ProjectMembership
    extra = 1


class SprintInline(admin.TabularInline):
    model = Sprint
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['name']
    inlines = [ProjectMembershipInline, SprintInline]


@admin.register(Sprint)
class SprintAdmin(admin.ModelAdmin):
    list_display = ['name', 'project', 'status', 'start_date', 'end_date']
    list_filter = ['status', 'project']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'sprint', 'assignee', 'priority', 'status', 'due_date']
    list_filter = ['status', 'priority', 'task_type', 'project']
    search_fields = ['title', 'description']
    raw_id_fields = ['assignee', 'reporter']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'job_title', 'timezone']
