from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    head_email = models.EmailField(blank=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('faculty', 'Faculty'),
        ('admin', 'Admin'),
        ('staff', 'Staff'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    roll_number = models.CharField(max_length=30, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    avatar_initials = models.CharField(max_length=3, blank=True)

    def save(self, *args, **kwargs):
        if not self.avatar_initials:
            name = self.user.get_full_name() or self.user.username
            parts = name.split()
            self.avatar_initials = ''.join(p[0].upper() for p in parts[:2])
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Grievance(models.Model):
    CATEGORY_CHOICES = [
        ('academic', 'Academic'),
        ('hostel', 'Hostel'),
        ('fee', 'Fee & Finance'),
        ('ragging', 'Anti-Ragging'),
        ('infrastructure', 'Infrastructure'),
        ('examination', 'Examination'),
        ('placement', 'Placement'),
        ('library', 'Library'),
        ('sports', 'Sports & Recreation'),
        ('other', 'Other'),
    ]
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
        ('rejected', 'Rejected'),
    ]

    ticket_id = models.CharField(max_length=12, unique=True, blank=True)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='grievances')
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    is_anonymous = models.BooleanField(default=False)
    attachment = models.FileField(upload_to='grievances/', blank=True, null=True)
    ai_summary = models.TextField(blank=True)
    ai_suggested_priority = models.CharField(max_length=10, blank=True)
    ai_suggested_category = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            import random, string
            self.ticket_id = 'GRV' + ''.join(random.choices(string.digits, k=7))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.ticket_id}] {self.title}"

    @property
    def status_color(self):
        colors = {
            'submitted': 'blue',
            'under_review': 'yellow',
            'in_progress': 'orange',
            'resolved': 'green',
            'closed': 'gray',
            'rejected': 'red',
        }
        return colors.get(self.status, 'gray')


class GrievanceComment(models.Model):
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    is_internal = models.BooleanField(default=False)
    is_ai_response = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment on {self.grievance.ticket_id} by {self.author.username}"


class GrievanceStatusHistory(models.Model):
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='history')
    changed_by = models.ForeignKey(User, on_delete=models.CASCADE)
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['created_at']
