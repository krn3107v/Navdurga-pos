from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from datetime import datetime
from app.extensions import db
from app.models.user import User, Role
from app.models.audit import ActivityLog

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()

        if user and user.check_password(password):
            if not user.is_active:
                flash('Your account has been disabled. Contact admin.', 'danger')
                return render_template('auth/login.html')

            user.last_login = datetime.utcnow()
            user.login_attempts = 0
            db.session.commit()

            login_user(user, remember=remember)
            ActivityLog.log(user.id, 'User logged in', 'auth', ip=request.remote_addr)

            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.index'))
        else:
            if user:
                user.login_attempts = (user.login_attempts or 0) + 1
                db.session.commit()
            flash('Invalid username or password.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    ActivityLog.log(current_user.id, 'User logged out', 'auth', ip=request.remote_addr)
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Password reset instructions sent to your email (feature requires email config).', 'info')
        else:
            flash('No account found with that email.', 'danger')
    return render_template('auth/forgot_password.html')


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        current_pw = request.form.get('current_password', '')
        new_pw = request.form.get('new_password', '')
        confirm_pw = request.form.get('confirm_password', '')

        if not current_user.check_password(current_pw):
            flash('Current password is incorrect.', 'danger')
        elif new_pw != confirm_pw:
            flash('New passwords do not match.', 'danger')
        elif len(new_pw) < 8:
            flash('Password must be at least 8 characters.', 'danger')
        else:
            current_user.set_password(new_pw)
            db.session.commit()
            ActivityLog.log(current_user.id, 'Password changed', 'auth', ip=request.remote_addr)
            flash('Password changed successfully!', 'success')
            return redirect(url_for('dashboard.index'))

    return render_template('auth/change_password.html')
