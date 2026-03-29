from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('submit/', views.submit_grievance, name='submit_grievance'),
    path('grievance/<int:pk>/', views.grievance_detail, name='grievance_detail'),
    path('track/', views.track_grievance, name='track_grievance'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/grievance/<int:pk>/update/', views.update_grievance_status, name='update_status'),
    path('api/ai-analyze/', views.ai_analyze, name='ai_analyze'),
    path('api/ai-chat/', views.ai_chat, name='ai_chat'),
]
