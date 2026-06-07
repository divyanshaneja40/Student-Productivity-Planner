from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from models import db, User, Subject, Task, StudyPlan, Note, Goal
from datetime import datetime, date, timedelta
from sqlalchemy import func
import random

main = Blueprint('main', __name__)

MOTIVATIONAL_QUOTES = [
    ("The secret of getting ahead is getting started.", "Mark Twain"),
    ("It always seems impossible until it's done.", "Nelson Mandela"),
    ("Don't watch the clock; do what it does. Keep going.", "Sam Levenson"),
    ("Education is the most powerful weapon you can use to change the world.", "Nelson Mandela"),
    ("Success is the sum of small efforts, repeated day in and day out.", "Robert Collier"),
    ("The expert in anything was once a beginner.", "Helen Hayes"),
    ("Believe you can and you're halfway there.", "Theodore Roosevelt"),
    ("Hard work beats talent when talent doesn't work hard.", "Tim Notke"),
    ("The beautiful thing about learning is that no one can take it from you.", "B.B. King"),
    ("Push yourself, because no one else is going to do it for you.", "Unknown"),
]

# ─── AUTH ────────────────────────────────────────────────────────────────────

@main.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('home.html')


@main.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if not name or not email or not password:
            flash('All fields are required.', 'error')
        elif password != confirm:
            flash('Passwords do not match.', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
        elif User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('main.login'))
    return render_template('register.html')


@main.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            return redirect(url_for('main.dashboard'))
        flash('Invalid email or password.', 'error')
    return render_template('login.html')


@main.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('main.home'))


# ─── DASHBOARD ───────────────────────────────────────────────────────────────

@main.route('/dashboard')
@login_required
def dashboard():
    today = date.today()
    uid = current_user.id

    total_tasks = Task.query.filter_by(user_id=uid).count()
    completed_tasks = Task.query.filter_by(user_id=uid, status='completed').count()
    pending_tasks = Task.query.filter_by(user_id=uid, status='pending').count()

    upcoming_deadlines = (Task.query
        .filter_by(user_id=uid, status='pending')
        .filter(Task.due_date >= today)
        .filter(Task.due_date <= today + timedelta(days=7))
        .order_by(Task.due_date)
        .limit(5).all())

    total_study_hours = db.session.query(func.sum(StudyPlan.study_hours))\
        .filter_by(user_id=uid).scalar() or 0

    total_goals = Goal.query.filter_by(user_id=uid).count()
    completed_goals = Goal.query.filter_by(user_id=uid, status='completed').count()
    goal_pct = round((completed_goals / total_goals * 100) if total_goals else 0)

    recent_notes = (Note.query.filter_by(user_id=uid)
        .order_by(Note.updated_at.desc()).limit(3).all())

    subjects = Subject.query.filter_by(user_id=uid).all()
    subject_hours = []
    for s in subjects:
        hrs = db.session.query(func.sum(StudyPlan.study_hours))\
            .filter_by(user_id=uid, subject_id=s.id).scalar() or 0
        subject_hours.append({'subject': s, 'hours': round(hrs, 1)})

    quote, author = random.choice(MOTIVATIONAL_QUOTES)

    week_start = today - timedelta(days=today.weekday())
    week_plans = (StudyPlan.query
        .filter_by(user_id=uid)
        .filter(StudyPlan.study_date >= week_start)
        .filter(StudyPlan.study_date <= week_start + timedelta(days=6))
        .all())
    week_hours = round(sum(p.study_hours for p in week_plans), 1)

    return render_template('dashboard.html',
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        upcoming_deadlines=upcoming_deadlines,
        total_study_hours=round(total_study_hours, 1),
        week_hours=week_hours,
        goal_pct=goal_pct,
        total_goals=total_goals,
        completed_goals=completed_goals,
        recent_notes=recent_notes,
        subject_hours=subject_hours,
        quote=quote,
        author=author,
        today=today,
    )


# ─── TASKS ───────────────────────────────────────────────────────────────────

@main.route('/tasks', methods=['GET', 'POST'])
@login_required
def tasks():
    uid = current_user.id
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'create':
            title = request.form.get('title', '').strip()
            if title:
                due_raw = request.form.get('due_date')
                due = datetime.strptime(due_raw, '%Y-%m-%d').date() if due_raw else None
                task = Task(
                    user_id=uid,
                    title=title,
                    description=request.form.get('description', ''),
                    priority=request.form.get('priority', 'medium'),
                    category=request.form.get('category', 'general'),
                    due_date=due,
                )
                db.session.add(task)
                db.session.commit()
                flash('Task created!', 'success')
        elif action == 'toggle':
            task_id = request.form.get('task_id')
            task = Task.query.filter_by(id=task_id, user_id=uid).first()
            if task:
                task.status = 'completed' if task.status == 'pending' else 'pending'
                db.session.commit()
        elif action == 'delete':
            task_id = request.form.get('task_id')
            task = Task.query.filter_by(id=task_id, user_id=uid).first()
            if task:
                db.session.delete(task)
                db.session.commit()
                flash('Task deleted.', 'success')
        elif action == 'edit':
            task_id = request.form.get('task_id')
            task = Task.query.filter_by(id=task_id, user_id=uid).first()
            if task:
                task.title = request.form.get('title', task.title).strip()
                task.description = request.form.get('description', task.description)
                task.priority = request.form.get('priority', task.priority)
                task.category = request.form.get('category', task.category)
                due_raw = request.form.get('due_date')
                task.due_date = datetime.strptime(due_raw, '%Y-%m-%d').date() if due_raw else None
                db.session.commit()
                flash('Task updated!', 'success')
        return redirect(url_for('main.tasks'))

    filter_status = request.args.get('status', 'all')
    filter_priority = request.args.get('priority', 'all')
    query = Task.query.filter_by(user_id=uid)
    if filter_status != 'all':
        query = query.filter_by(status=filter_status)
    if filter_priority != 'all':
        query = query.filter_by(priority=filter_priority)
    all_tasks = query.order_by(Task.created_at.desc()).all()

    return render_template('tasks.html',
        tasks=all_tasks,
        filter_status=filter_status,
        filter_priority=filter_priority,
        today=date.today(),
    )


# ─── PLANNER ─────────────────────────────────────────────────────────────────

@main.route('/planner', methods=['GET', 'POST'])
@login_required
def planner():
    uid = current_user.id
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add_subject':
            name = request.form.get('subject_name', '').strip()
            color = request.form.get('color', '#6366f1')
            if name:
                sub = Subject(user_id=uid, subject_name=name, color=color)
                db.session.add(sub)
                db.session.commit()
                flash('Subject added!', 'success')
        elif action == 'delete_subject':
            sid = request.form.get('subject_id')
            sub = Subject.query.filter_by(id=sid, user_id=uid).first()
            if sub:
                db.session.delete(sub)
                db.session.commit()
                flash('Subject deleted.', 'success')
        elif action == 'add_plan':
            sid = request.form.get('subject_id')
            date_raw = request.form.get('study_date')
            hours = float(request.form.get('study_hours', 1.0))
            if sid and date_raw:
                plan = StudyPlan(
                    user_id=uid,
                    subject_id=int(sid),
                    study_date=datetime.strptime(date_raw, '%Y-%m-%d').date(),
                    study_hours=hours,
                    notes=request.form.get('notes', ''),
                )
                db.session.add(plan)
                db.session.commit()
                flash('Study session scheduled!', 'success')
        elif action == 'toggle_plan':
            pid = request.form.get('plan_id')
            plan = StudyPlan.query.filter_by(id=pid, user_id=uid).first()
            if plan:
                plan.completed = not plan.completed
                db.session.commit()
        elif action == 'delete_plan':
            pid = request.form.get('plan_id')
            plan = StudyPlan.query.filter_by(id=pid, user_id=uid).first()
            if plan:
                db.session.delete(plan)
                db.session.commit()
                flash('Session removed.', 'success')
        return redirect(url_for('main.planner'))

    view = request.args.get('view', 'week')
    today = date.today()
    subjects = Subject.query.filter_by(user_id=uid).all()

    if view == 'day':
        start = today
        end = today
    elif view == 'month':
        start = today.replace(day=1)
        import calendar
        last_day = calendar.monthrange(today.year, today.month)[1]
        end = today.replace(day=last_day)
    else:  # week
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)

    plans = (StudyPlan.query
        .filter_by(user_id=uid)
        .filter(StudyPlan.study_date >= start)
        .filter(StudyPlan.study_date <= end)
        .order_by(StudyPlan.study_date)
        .all())

    subject_stats = []
    for s in subjects:
        total = db.session.query(func.sum(StudyPlan.study_hours))\
            .filter_by(user_id=uid, subject_id=s.id).scalar() or 0
        subject_stats.append({'subject': s, 'total_hours': round(total, 1)})

    return render_template('planner.html',
        subjects=subjects,
        plans=plans,
        subject_stats=subject_stats,
        view=view,
        today=today,
        start=start,
        end=end,
    )


# ─── NOTES ───────────────────────────────────────────────────────────────────

@main.route('/notes', methods=['GET', 'POST'])
@login_required
def notes():
    uid = current_user.id
    subjects = Subject.query.filter_by(user_id=uid).all()

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'create':
            title = request.form.get('title', '').strip()
            if title:
                sid = request.form.get('subject_id') or None
                note = Note(
                    user_id=uid,
                    subject_id=int(sid) if sid else None,
                    title=title,
                    content=request.form.get('content', ''),
                )
                db.session.add(note)
                db.session.commit()
                flash('Note saved!', 'success')
        elif action == 'edit':
            nid = request.form.get('note_id')
            note = Note.query.filter_by(id=nid, user_id=uid).first()
            if note:
                note.title = request.form.get('title', note.title).strip()
                note.content = request.form.get('content', note.content)
                sid = request.form.get('subject_id') or None
                note.subject_id = int(sid) if sid else None
                note.updated_at = datetime.utcnow()
                db.session.commit()
                flash('Note updated!', 'success')
        elif action == 'delete':
            nid = request.form.get('note_id')
            note = Note.query.filter_by(id=nid, user_id=uid).first()
            if note:
                db.session.delete(note)
                db.session.commit()
                flash('Note deleted.', 'success')
        return redirect(url_for('main.notes'))

    filter_subject = request.args.get('subject_id', 'all')
    query = Note.query.filter_by(user_id=uid)
    if filter_subject != 'all':
        query = query.filter_by(subject_id=int(filter_subject))
    all_notes = query.order_by(Note.updated_at.desc()).all()

    return render_template('notes.html',
        notes=all_notes,
        subjects=subjects,
        filter_subject=filter_subject,
    )


# ─── GOALS ───────────────────────────────────────────────────────────────────

@main.route('/goals', methods=['GET', 'POST'])
@login_required
def goals():
    uid = current_user.id
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'create':
            title = request.form.get('goal_title', '').strip()
            if title:
                date_raw = request.form.get('target_date')
                goal = Goal(
                    user_id=uid,
                    goal_title=title,
                    goal_type=request.form.get('goal_type', 'daily'),
                    target_date=datetime.strptime(date_raw, '%Y-%m-%d').date() if date_raw else None,
                )
                db.session.add(goal)
                db.session.commit()
                flash('Goal added!', 'success')
        elif action == 'toggle':
            gid = request.form.get('goal_id')
            goal = Goal.query.filter_by(id=gid, user_id=uid).first()
            if goal:
                goal.status = 'completed' if goal.status == 'in_progress' else 'in_progress'
                db.session.commit()
        elif action == 'delete':
            gid = request.form.get('goal_id')
            goal = Goal.query.filter_by(id=gid, user_id=uid).first()
            if goal:
                db.session.delete(goal)
                db.session.commit()
                flash('Goal removed.', 'success')
        return redirect(url_for('main.goals'))

    filter_type = request.args.get('type', 'all')
    query = Goal.query.filter_by(user_id=uid)
    if filter_type != 'all':
        query = query.filter_by(goal_type=filter_type)
    all_goals = query.order_by(Goal.created_at.desc()).all()

    stats = {
        'total': Goal.query.filter_by(user_id=uid).count(),
        'completed': Goal.query.filter_by(user_id=uid, status='completed').count(),
        'daily': Goal.query.filter_by(user_id=uid, goal_type='daily').count(),
        'weekly': Goal.query.filter_by(user_id=uid, goal_type='weekly').count(),
        'monthly': Goal.query.filter_by(user_id=uid, goal_type='monthly').count(),
    }
    stats['pct'] = round(stats['completed'] / stats['total'] * 100) if stats['total'] else 0

    return render_template('goals.html',
        goals=all_goals,
        stats=stats,
        filter_type=filter_type,
        today=date.today(),
    )


# ─── PROFILE ─────────────────────────────────────────────────────────────────

@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    uid = current_user.id
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_profile':
            current_user.name = request.form.get('name', current_user.name).strip()
            current_user.institution = request.form.get('institution', '').strip()
            current_user.course = request.form.get('course', '').strip()
            current_user.year = request.form.get('year', '').strip()
            db.session.commit()
            flash('Profile updated!', 'success')
        elif action == 'change_password':
            old = request.form.get('old_password', '')
            new = request.form.get('new_password', '')
            confirm = request.form.get('confirm_password', '')
            if not current_user.check_password(old):
                flash('Current password is incorrect.', 'error')
            elif new != confirm:
                flash('New passwords do not match.', 'error')
            elif len(new) < 6:
                flash('Password must be at least 6 characters.', 'error')
            else:
                current_user.set_password(new)
                db.session.commit()
                flash('Password changed successfully!', 'success')
        return redirect(url_for('main.profile'))

    # Study stats
    total_study = db.session.query(func.sum(StudyPlan.study_hours))\
        .filter_by(user_id=uid).scalar() or 0
    total_tasks = Task.query.filter_by(user_id=uid).count()
    completed_tasks = Task.query.filter_by(user_id=uid, status='completed').count()
    total_goals = Goal.query.filter_by(user_id=uid).count()
    completed_goals = Goal.query.filter_by(user_id=uid, status='completed').count()
    total_notes = Note.query.filter_by(user_id=uid).count()
    total_subjects = Subject.query.filter_by(user_id=uid).count()

    # Recent study history
    history = (StudyPlan.query.filter_by(user_id=uid)
        .order_by(StudyPlan.study_date.desc()).limit(10).all())

    return render_template('profile.html',
        total_study=round(total_study, 1),
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        total_goals=total_goals,
        completed_goals=completed_goals,
        total_notes=total_notes,
        total_subjects=total_subjects,
        history=history,
    )
