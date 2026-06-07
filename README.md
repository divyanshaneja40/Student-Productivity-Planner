# 📚 StudyFlow — Student Productivity Planner

A modern, full-stack student productivity web application built with **Python (Flask)**, **Jinja2**, **MySQL**, and pure **HTML/CSS** (no JavaScript). Designed as a portfolio-grade project demonstrating full-stack development skills.

---

## ✨ Features

| Module | Capabilities |
|---|---|
| 🔐 **Authentication** | Register, Login, Logout, bcrypt password hashing, session management |
| 🏠 **Dashboard** | Welcome banner, stat cards, upcoming deadlines, productivity overview, motivational quotes |
| 📅 **Study Planner** | Add subjects, schedule sessions, daily/weekly/monthly views, subject-wise hour tracking |
| ✅ **Task Manager** | Create/edit/delete tasks, priorities (high/medium/low), due dates, categories, completion toggle |
| 📝 **Notes** | Create/edit/delete notes, subject-wise organisation, multi-line content |
| 🎯 **Goal Tracker** | Daily/weekly/monthly goals, completion toggle, progress percentage, target dates |
| 📊 **Progress Tracking** | Study hours, task completion rates, goal achievement %, subject performance charts |
| 👤 **User Profile** | Update personal/academic info, change password, study history table |

---

## 🛠 Tech Stack

- **Backend:** Python 3.10+, Flask 3.0, Flask-Login, Flask-SQLAlchemy, Werkzeug
- **Frontend:** HTML5, CSS3 (Glassmorphism + Dark Academia theme), Jinja2 Templates
- **Database:** MySQL 8.0+ (via PyMySQL driver)
- **No JavaScript** — all interactions handled server-side via Flask routes and HTML forms

---

## 📁 Project Structure

```
Student-Productivity-Planner/
├── static/
│   └── css/
│       └── style.css          # Complete design system (~1300 lines)
├── templates/
│   ├── base.html              # Sidebar layout, flash messages
│   ├── home.html              # Landing page
│   ├── login.html             # Sign in
│   ├── register.html          # Create account
│   ├── dashboard.html         # Main overview
│   ├── tasks.html             # Task manager
│   ├── planner.html           # Study planner
│   ├── notes.html             # Notes section
│   ├── goals.html             # Goal tracker
│   └── profile.html          # User profile & history
├── app.py                     # Flask factory, LoginManager
├── models.py                  # SQLAlchemy models (User, Subject, Task, StudyPlan, Note, Goal)
├── routes.py                  # All Blueprint routes (~300 lines)
├── config.py                  # Configuration (DB URI, secret key)
├── database.sql               # MySQL schema + indexes
├── requirements.txt           # Python dependencies
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Set Up Environment

```bash
git clone <your-repo-url>
cd Student-Productivity-Planner

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure MySQL

```bash
# Log into MySQL
mysql -u root -p

# Run the schema script
source database.sql
```

### 3. Set Environment Variables

```bash
# Linux / macOS
export MYSQL_USER=root
export MYSQL_PASSWORD=your_mysql_password
export MYSQL_HOST=localhost
export MYSQL_DB=student_planner
export SECRET_KEY=change-this-to-a-random-secret

# Windows PowerShell
$env:MYSQL_PASSWORD="your_mysql_password"
# ... etc.
```

Or edit `config.py` directly for local development:

```python
MYSQL_PASSWORD = 'your_password'
SECRET_KEY = 'your-secret-key'
```

### 4. Run the Application

```bash
python app.py
```

Visit **http://localhost:5000** in your browser.

---

## 🗄 Database Schema

```
users          id, name, email, password, institution, course, year, created_at
subjects       id, user_id, subject_name, color, created_at
tasks          id, user_id, title, description, priority, due_date, status, category, created_at
study_plans    id, user_id, subject_id, study_date, study_hours, notes, completed, created_at
notes          id, user_id, subject_id, title, content, created_at, updated_at
goals          id, user_id, goal_title, goal_type, status, target_date, created_at
```

All tables cascade on user deletion. Foreign keys enforced at DB level.

---

## 🎨 Design System

- **Aesthetic:** Dark Academia × Modern SaaS
- **Fonts:** Playfair Display (headings) + DM Sans (body) via Google Fonts
- **Colors:** Deep navy background, purple/teal accent gradient, glassmorphism cards
- **Effects:** CSS-only hover animations, fade-in-up entry animations, sticky sidebar, responsive grid
- **Responsive:** Works on desktop, tablet, and mobile (sidebar collapses on small screens)

---

## 🔐 Security

- Passwords hashed with **Werkzeug's `generate_password_hash`** (PBKDF2-SHA256)
- Sessions managed by **Flask-Login** with `SESSION_COOKIE_HTTPONLY = True`
- All data queries scoped to `current_user.id` — no cross-user data leakage
- CSRF protection via Flask's secret key signed sessions
- SQL injection prevented by SQLAlchemy's parameterised queries

---

## 📦 Dependencies

```
Flask==3.0.0
Flask-Login==0.6.3
Flask-SQLAlchemy==3.1.1
Werkzeug==3.0.1
PyMySQL==1.1.0
cryptography==41.0.7
```

---

## 💡 Extending the Project

Ideas to take this further:
- Add **file uploads** for note attachments (Flask file storage)
- Implement a **Pomodoro timer** using CSS animations
- Add **email reminders** with Flask-Mail
- Export study stats as **PDF reports** with WeasyPrint
- Deploy to **Heroku / Railway / Render** with a free MySQL tier

---

## 👨‍💻 Author

Built as a portfolio project demonstrating:
- Full-stack Python/Flask architecture
- Relational database design with SQLAlchemy ORM
- Server-side rendering with Jinja2
- Professional UI/UX design with pure CSS
- Secure authentication patterns

---

*Made with ❤️ for serious students and developers*
