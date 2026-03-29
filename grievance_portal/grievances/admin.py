from django.contrib import admin
from .models import Grievance, GrievanceComment, GrievanceStatusHistory, Department, UserProfile

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'head_email']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'department', 'roll_number']

@admin.register(Grievance)
class GrievanceAdmin(admin.ModelAdmin):
    list_display = ['ticket_id', 'title', 'student', 'category', 'priority', 'status', 'created_at']
    list_filter = ['status', 'category', 'priority']
    search_fields = ['ticket_id', 'title', 'description']

@admin.register(GrievanceComment)
class GrievanceCommentAdmin(admin.ModelAdmin):
    list_display = ['grievance', 'author', 'is_internal', 'is_ai_response', 'created_at']

@admin.register(GrievanceStatusHistory)
class GrievanceStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['grievance', 'changed_by', 'old_status', 'new_status', 'created_at']
