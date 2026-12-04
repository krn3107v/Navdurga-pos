from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models.user import User, Role
from app.models.audit import ActivityLog

users_bp = Blueprint('users', __name__)


def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_admin():
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated


@users_bp.route('/')
@login_required
@admin_required
def index():
    users = User.query.order_by(User.full_name).all()
    roles = Role.query.all()
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(50).all()
    return render_template('users/index.html', users=users, roles=roles, logs=logs)


@users_bp.route('/add', methods=['POST'])
@login_required
@admin_required
def add():
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    role_id = request.form.get('role_id', type=int)
    full_name = request.form.get('full_name', '').strip()
    phone = request.form.get('phone', '').strip()

    if User.query.filter_by(username=username).first():
        flash(f'Username "{username}" already exists.', 'danger')
        return redirect(url_for('users.index'))

    if User.query.filter_by(email=email).first():
        flash(f'Email "{email}" already exists.', 'danger')
        return redirect(url_for('users.index'))

    user = User(
        username=username,
        email=email,
        full_name=full_name,
        phone=phone,
        role_id=role_id,
        is_active=True
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    ActivityLog.log(current_user.id, f'Created user: {username}', 'users', user.id)
    flash(f'User "{username}" created!', 'success')
    return redirect(url_for('users.index'))


@users_bp.route('/edit/<int:id>', methods=['POST'])
@login_required
@admin_required
def edit(id):
    user = User.query.get_or_404(id)
    user.full_name = request.form.get('full_name', user.full_name)
    user.email = request.form.get('email', user.email)
    user.phone = request.form.get('phone', user.phone)
    user.role_id = request.form.get('role_id', user.role_id, type=int)
    user.is_active = request.form.get('is_active') == '1'
    db.session.commit()
    ActivityLog.log(current_user.id, f'Updated user: {user.username}', 'users', user.id)
    flash('User updated!', 'success')
    return redirect(url_for('users.index'))


@users_bp.route('/reset-password/<int:id>', methods=['POST'])
@login_required
@admin_required
def reset_password(id):
    user = User.query.get_or_404(id)
    new_password = request.form.get('new_password', '')
    if len(new_password) < 6:
        flash('Password must be at least 6 characters.', 'danger')
        return redirect(url_for('users.index'))
    user.set_password(new_password)
    db.session.commit()
    ActivityLog.log(current_user.id, f'Reset password for: {user.username}', 'users', user.id)
    flash(f'Password reset for {user.username}.', 'success')
    return redirect(url_for('users.index'))


@users_bp.route('/toggle/<int:id>', methods=['POST'])
@login_required
@admin_required
def toggle(id):
    if id == current_user.id:
        flash("You cannot disable your own account.", 'warning')
        return redirect(url_for('users.index'))
    user = User.query.get_or_404(id)
    user.is_active = not user.is_active
    db.session.commit()
    status = 'enabled' if user.is_active else 'disabled'
    flash(f'User {user.username} {status}.', 'success')
    return redirect(url_for('users.index'))


@users_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def delete(id):
    if id == current_user.id:
        flash("You cannot delete your own account.", 'danger')
        return redirect(url_for('users.index'))
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash(f'User deleted.', 'success')
    return redirect(url_for('users.index'))
