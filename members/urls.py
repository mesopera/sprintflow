from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('tasks/', views.my_tasks, name='my_tasks'),
    path('projects/<int:project_id>/', views.project_detail, name='project_detail'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
]
