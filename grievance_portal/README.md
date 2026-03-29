# 🎓 GrievanceHub — AI-Powered College Grievance Portal

A full-featured Django web application for managing college grievances with integrated AI (Anthropic Claude) for smart analysis, priority detection, and 24/7 chatbot support.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Auto-Analysis** | Claude analyzes each grievance on submission — detects priority, summarizes, suggests category |
| 💬 **AI Chatbot (GrievanceBot)** | Floating chatbot widget powered by Claude for instant student support |
| 🔍 **Real-time AI Feedback** | Live AI analysis while the student types their grievance |
| 📋 **Ticket System** | Unique ticket IDs (e.g. `GRV1234567`) for tracking without login |
| 🔒 **Anonymous Submissions** | Students can submit sensitive issues anonymously |
| 📊 **Admin Dashboard** | Filter, search, and manage all grievances with status updates |
| 🕒 **Status Timeline** | Full audit trail of every status change with notes |
| 👥 **Role-Based Access** | Student / Faculty / Admin / Staff roles |
| 🏛️ **Department Routing** | Grievances routed to relevant departments |
| 📎 **File Attachments** | Students can attach supporting documents |

---

## 🚀 Setup Instructions

### 1. Clone / Download the Project

```bash
cd grievance_portal
```

### 2. Create & Activate Virtual Environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Your Anthropic API Key

**Option A — Environment variable (recommended):**
```bash
# macOS/Linux:
export ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Windows CMD:
set ANTHROPIC_API_KEY=sk-ant-your-key-here

# Windows PowerShell:
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

**Option B — Edit settings directly** (not for production):
Open `grievance_portal/settings.py` and replace:
```python
ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')
```
with:
```python
ANTHROPIC_API_KEY = 'sk-ant-your-actual-key'
```

> Get your API key at: https://console.anthropic.com

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Seed Initial Departments

```bash
python manage.py seed_data
```

### 7. Create Admin Superuser

```bash
python manage.py createsuperuser
```

Then assign the admin role:
- Go to `/admin/` → UserProfile → find your user → set role to `admin`

### 8. Run the Development Server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🗂️ Project Structure

```
grievance_portal/
├── manage.py
├── requirements.txt
├── grievance_portal/          # Project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── grievances/                # Main app
│   ├── models.py              # DB models
│   ├── views.py               # All views + AI endpoints
│   ├── urls.py                # URL routing
│   ├── admin.py               # Django admin
│   └── management/
│       └── commands/
│           └── seed_data.py   # Department seeder
├── templates/
│   ├── base.html              # Layout + Navbar + AI Chatbot
│   ├── grievances/
│   │   ├── home.html          # Landing page
│   │   ├── dashboard.html     # User/Admin dashboard
│   │   ├── submit.html        # Submit form with live AI
│   │   ├── detail.html        # Grievance detail + timeline
│   │   ├── track.html         # Public tracking page
│   │   └── admin_panel.html   # Admin management panel
│   └── registration/
│       ├── login.html
│       └── register.html
└── static/                    # Static files (CSS/JS)
```

---

## 🤖 AI Integration Points

### 1. Auto-Analysis on Submission (`/api/ai-analyze/`)
- Called when student types their grievance (debounced 1.2s)
- Returns: priority level, 1-sentence summary, category suggestion, estimated resolution time, actionable tips

### 2. Final Analysis on Submit (`views.py → submit_grievance`)
- Full Claude analysis saved to the database
- Sets `ai_summary`, `ai_suggested_priority`, `ai_suggested_category` fields

### 3. GrievanceBot Chatbot (`/api/ai-chat/`)
- Floating chat widget available on all authenticated pages
- Maintains conversation history (last 10 messages)
- Guides students on process, documentation, categories

---

## 👥 User Roles

| Role | Capabilities |
|---|---|
| **Student** | Submit, view own grievances, track, comment |
| **Faculty** | View all grievances, update status, add internal notes |
| **Admin** | Full access — all of the above + admin panel |
| **Staff** | Same as Faculty |

### Setting Admin Role
After creating a superuser and logging in:
1. Go to `http://localhost:8000/admin/`
2. Click **User profiles**
3. Find your user → set **Role** to `admin`
4. Now you can access `/admin-panel/`

---

## 🔧 Customization

### Add New Department
```bash
python manage.py shell
>>> from grievances.models import Department
>>> Department.objects.create(name="Data Science", code="DS")
```

### Change AI Model
In `views.py`, update `call_claude()`:
```python
"model": "claude-opus-4-20250514",  # for more powerful analysis
```

### Production Deployment Checklist
- [ ] Set `DEBUG = False` in settings.py
- [ ] Set a strong `SECRET_KEY` via environment variable
- [ ] Configure a proper database (PostgreSQL recommended)
- [ ] Set `ALLOWED_HOSTS` to your domain
- [ ] Run `python manage.py collectstatic`
- [ ] Use gunicorn + nginx

---

## 📸 Pages Overview

| URL | Page |
|---|---|
| `/` | Landing page with stats & features |
| `/register/` | Student/Faculty registration |
| `/login/` | Login |
| `/dashboard/` | Personal or admin dashboard |
| `/submit/` | Submit new grievance (with live AI) |
| `/grievance/<id>/` | Grievance detail + comments + timeline |
| `/track/` | Public ticket tracker (no login needed) |
| `/admin-panel/` | Admin management panel (admin/faculty only) |
| `/admin/` | Django admin panel |

---

## 🛠️ Tech Stack

- **Backend**: Django 4.2
- **Frontend**: Tailwind CSS (CDN), Vanilla JS
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **AI**: Anthropic Claude (`claude-sonnet-4-20250514`)
- **Fonts**: Sora + DM Mono (Google Fonts)

---

*Built with ❤️ for colleges that care about student voices.*
