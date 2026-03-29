import json
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.conf import settings
from django.db.models import Count, Q
from .models import Grievance, GrievanceComment, GrievanceStatusHistory, Department, UserProfile


# ─── AI Helper ───────────────────────────────────────────────────────────────

def call_claude(system_prompt, user_message, max_tokens=500):
    """Call Anthropic API via the proxy (no API key needed in artifacts)."""
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": max_tokens,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_message}],
            },
            timeout=30,
        )
        data = response.json()
        if "content" in data and data["content"]:
            return data["content"][0].get("text", "")
        return ""
    except Exception as e:
        return f"AI service unavailable: {str(e)}"


# ─── Public Views ─────────────────────────────────────────────────────────────

def home(request):
    stats = {
        'total': Grievance.objects.count(),
        'resolved': Grievance.objects.filter(status='resolved').count(),
        'pending': Grievance.objects.filter(status__in=['submitted', 'under_review', 'in_progress']).count(),
    }
    stats_list = [
        ('Total Grievances', stats['total'], '📋'),
        ('Resolved', stats['resolved'], '✅'),
        ('In Progress', stats['pending'], '⚡'),
    ]
    features = [
        {'icon': '🤖', 'title': 'AI-Powered Analysis', 'desc': 'Automatic priority detection, smart categorization, and AI-generated summaries for every submission.'},
        {'icon': '📡', 'title': 'Real-Time Tracking', 'desc': 'Track your grievance status at every step with email-like ticket IDs accessible without login.'},
        {'icon': '🔒', 'title': 'Anonymous Submissions', 'desc': 'Submit sensitive grievances anonymously with full protection while still getting resolutions.'},
        {'icon': '💬', 'title': 'AI Chatbot Support', 'desc': 'Get instant guidance from GrievanceBot — available 24/7 to answer your questions.'},
        {'icon': '📊', 'title': 'Admin Analytics', 'desc': 'Powerful dashboards for administrators to track patterns, workloads, and resolution times.'},
        {'icon': '⚡', 'title': 'Fast Resolutions', 'desc': 'AI-suggested routing ensures every grievance reaches the right department instantly.'},
    ]
    categories = [
        {'icon': '📚', 'name': 'Academic'}, {'icon': '🏠', 'name': 'Hostel'},
        {'icon': '💰', 'name': 'Fee & Finance'}, {'icon': '🛡️', 'name': 'Anti-Ragging'},
        {'icon': '🏗️', 'name': 'Infrastructure'}, {'icon': '📝', 'name': 'Examination'},
        {'icon': '💼', 'name': 'Placement'}, {'icon': '📖', 'name': 'Library'},
        {'icon': '⚽', 'name': 'Sports'}, {'icon': '❓', 'name': 'Other'},
    ]
    return render(request, 'grievances/home.html', {
        'stats': stats, 'stats_list': stats_list,
        'features': features, 'categories': categories,
    })


def register(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        role = request.POST.get('role', 'student')
        dept_id = request.POST.get('department')
        roll_number = request.POST.get('roll_number', '')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'registration/register.html', {'departments': departments})

        user = User.objects.create_user(
            username=username, email=email, password=password,
            first_name=first_name, last_name=last_name
        )
        dept = Department.objects.filter(id=dept_id).first() if dept_id else None
        UserProfile.objects.create(user=user, role=role, department=dept, roll_number=roll_number)
        login(request, user)
        messages.success(request, 'Welcome! Your account has been created.')
        return redirect('dashboard')
    return render(request, 'registration/register.html', {'departments': departments})


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials.')
    return render(request, 'registration/login.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def track_grievance(request):
    grievance = None
    if request.method == 'POST':
        ticket_id = request.POST.get('ticket_id', '').strip().upper()
        grievance = Grievance.objects.filter(ticket_id=ticket_id).first()
        if not grievance:
            messages.error(request, f'No grievance found with ID: {ticket_id}')
    return render(request, 'grievances/track.html', {'grievance': grievance})


# ─── Auth-Required Views ──────────────────────────────────────────────────────

@login_required
def dashboard(request):
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.role in ('admin', 'faculty')

    if is_admin:
        grievances = Grievance.objects.all().select_related('student', 'department')
        stats = {
            'total': grievances.count(),
            'submitted': grievances.filter(status='submitted').count(),
            'in_progress': grievances.filter(status__in=['under_review', 'in_progress']).count(),
            'resolved': grievances.filter(status='resolved').count(),
            'urgent': grievances.filter(priority='urgent').count(),
        }
    else:
        grievances = Grievance.objects.filter(student=request.user)
        stats = {
            'total': grievances.count(),
            'resolved': grievances.filter(status='resolved').count(),
            'pending': grievances.filter(status__in=['submitted', 'under_review', 'in_progress']).count(),
        }

    category_data = (
        Grievance.objects.values('category')
        .annotate(count=Count('id'))
        .order_by('-count')[:6]
    )

    return render(request, 'grievances/dashboard.html', {
        'grievances': grievances[:20],
        'stats': stats,
        'is_admin': is_admin,
        'category_data': json.dumps(list(category_data)),
    })


@login_required
def submit_grievance(request):
    departments = Department.objects.all()
    if request.method == 'POST':
        grievance = Grievance(
            student=request.user,
            title=request.POST['title'],
            description=request.POST['description'],
            category=request.POST['category'],
            is_anonymous=request.POST.get('is_anonymous') == 'on',
            attachment=request.FILES.get('attachment'),
        )
        dept_id = request.POST.get('department')
        if dept_id:
            grievance.department = Department.objects.filter(id=dept_id).first()

        # AI: analyze priority and generate summary
        ai_system = (
            "You are a college grievance analysis assistant. "
            "Analyze the grievance and respond in JSON with keys: "
            "'priority' (low/medium/high/urgent), 'summary' (1-2 sentences), "
            "'suggested_category' (academic/hostel/fee/ragging/infrastructure/examination/placement/library/sports/other). "
            "Return only valid JSON, no markdown."
        )
        ai_input = f"Title: {grievance.title}\nDescription: {grievance.description}\nCategory: {grievance.category}"
        ai_raw = call_claude(ai_system, ai_input, max_tokens=300)
        try:
            ai_data = json.loads(ai_raw.strip().lstrip('```json').rstrip('```'))
            grievance.ai_summary = ai_data.get('summary', '')
            grievance.ai_suggested_priority = ai_data.get('priority', 'medium')
            grievance.ai_suggested_category = ai_data.get('suggested_category', '')
            grievance.priority = ai_data.get('priority', 'medium')
        except Exception:
            grievance.priority = 'medium'

        grievance.save()
        messages.success(request, f'Grievance submitted! Your ticket ID is {grievance.ticket_id}')
        return redirect('grievance_detail', pk=grievance.pk)

    return render(request, 'grievances/submit.html', {'departments': departments})


@login_required
def grievance_detail(request, pk):
    grievance = get_object_or_404(Grievance, pk=pk)
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.role in ('admin', 'faculty')

    if not is_admin and grievance.student != request.user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    if request.method == 'POST':
        content = request.POST.get('comment', '').strip()
        if content:
            GrievanceComment.objects.create(
                grievance=grievance,
                author=request.user,
                content=content,
                is_internal=request.POST.get('internal') == 'on',
            )
            messages.success(request, 'Comment added.')
            return redirect('grievance_detail', pk=pk)

    comments = grievance.comments.all()
    history = grievance.history.all()
    return render(request, 'grievances/detail.html', {
        'grievance': grievance,
        'comments': comments,
        'history': history,
        'is_admin': is_admin,
    })


@login_required
def admin_panel(request):
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role not in ('admin', 'faculty'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    status_filter = request.GET.get('status', '')
    category_filter = request.GET.get('category', '')
    priority_filter = request.GET.get('priority', '')
    search = request.GET.get('q', '')

    grievances = Grievance.objects.all().select_related('student', 'department')
    if status_filter:
        grievances = grievances.filter(status=status_filter)
    if category_filter:
        grievances = grievances.filter(category=category_filter)
    if priority_filter:
        grievances = grievances.filter(priority=priority_filter)
    if search:
        grievances = grievances.filter(
            Q(title__icontains=search) | Q(ticket_id__icontains=search) | Q(description__icontains=search)
        )

    return render(request, 'grievances/admin_panel.html', {
        'grievances': grievances,
        'status_choices': Grievance.STATUS_CHOICES,
        'category_choices': Grievance.CATEGORY_CHOICES,
        'priority_choices': Grievance.PRIORITY_CHOICES,
        'current_filters': {
            'status': status_filter, 'category': category_filter,
            'priority': priority_filter, 'q': search,
        },
    })


@login_required
def update_grievance_status(request, pk):
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.role not in ('admin', 'faculty'):
        return JsonResponse({'error': 'Access denied'}, status=403)

    grievance = get_object_or_404(Grievance, pk=pk)
    if request.method == 'POST':
        data = json.loads(request.body)
        old_status = grievance.status
        new_status = data.get('status', grievance.status)
        note = data.get('note', '')

        GrievanceStatusHistory.objects.create(
            grievance=grievance, changed_by=request.user,
            old_status=old_status, new_status=new_status, note=note,
        )
        grievance.status = new_status
        if new_status == 'resolved':
            grievance.resolved_at = timezone.now()
        grievance.save()
        return JsonResponse({'success': True, 'status': new_status})

    return JsonResponse({'error': 'Method not allowed'}, status=405)


# ─── AI API Endpoints ─────────────────────────────────────────────────────────

@login_required
def ai_analyze(request):
    """Real-time AI analysis while user types grievance."""
    if request.method == 'POST':
        data = json.loads(request.body)
        title = data.get('title', '')
        description = data.get('description', '')

        if len(title) < 5 and len(description) < 10:
            return JsonResponse({'error': 'Too short'}, status=400)

        ai_system = (
            "You are a helpful college grievance analysis assistant. "
            "Given a grievance title and description, respond ONLY with a JSON object with keys: "
            "'priority' (low/medium/high/urgent), "
            "'summary' (one sentence describing the issue), "
            "'suggestions' (list of 2-3 short actionable tips for the student), "
            "'estimated_resolution' (e.g., '3-5 business days'). "
            "No markdown, no explanation, only JSON."
        )
        ai_input = f"Title: {title}\nDescription: {description}"
        raw = call_claude(ai_system, ai_input, max_tokens=400)
        try:
            result = json.loads(raw.strip().lstrip('```json').rstrip('```'))
            return JsonResponse(result)
        except Exception:
            return JsonResponse({'summary': raw[:200], 'priority': 'medium', 'suggestions': [], 'estimated_resolution': 'Unknown'})

    return JsonResponse({'error': 'POST only'}, status=405)


@login_required
def ai_chat(request):
    """AI chatbot for grievance support."""
    if request.method == 'POST':
        data = json.loads(request.body)
        message = data.get('message', '')
        history = data.get('history', [])

        system = (
            "You are 'GrievanceBot', a friendly AI assistant for a college grievance portal. "
            "Help students understand the grievance process, suggest which category to use, "
            "advise on documentation needed, and provide emotional support. "
            "Be concise (max 3 sentences per reply), empathetic, and helpful. "
            "Do not discuss anything unrelated to college grievances. "
            "If asked about status of a specific grievance, ask for the ticket ID."
        )
        messages_payload = [{"role": m["role"], "content": m["content"]} for m in history[-10:]]
        messages_payload.append({"role": "user", "content": message})

        try:
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={"Content-Type": "application/json"},
                json={
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 300,
                    "system": system,
                    "messages": messages_payload,
                },
                timeout=30,
            )
            result = response.json()
            reply = result["content"][0]["text"] if "content" in result else "Sorry, I'm unavailable right now."
        except Exception as e:
            reply = "I'm having trouble connecting. Please try again."

        return JsonResponse({'reply': reply})

    return JsonResponse({'error': 'POST only'}, status=405)
