import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app.extensions import db
from app.models.settings import Setting

settings_bp = Blueprint('settings', __name__)


@settings_bp.route('/')
@login_required
def index():
    if not current_user.is_admin():
        flash('Admin access required.', 'danger')
        return redirect(url_for('dashboard.index'))
    settings = Setting.get_all_as_dict()
    return render_template('settings/index.html', settings=settings)


@settings_bp.route('/update', methods=['POST'])
@login_required
def update():
    if not current_user.is_admin():
        flash('Admin access required.', 'danger')
        return redirect(url_for('dashboard.index'))

    keys = [
        'shop_name', 'shop_tagline', 'shop_address', 'shop_phone', 'shop_email',
        'shop_gst', 'currency_symbol', 'invoice_footer', 'tax_cgst', 'tax_sgst',
        'cashier_max_discount', 'manager_max_discount', 'low_stock_threshold',
        'invoice_prefix', 'purchase_prefix', 'return_prefix', 'theme'
    ]

    for key in keys:
        val = request.form.get(key)
        if val is not None:
            Setting.set(key, val)

    # Handle logo upload
    logo_file = request.files.get('shop_logo')
    if logo_file and logo_file.filename:
        ext = logo_file.filename.rsplit('.', 1)[-1].lower()
        filename = f"logo_{uuid.uuid4().hex}.{ext}"
        logo_path = os.path.join(current_app.root_path, 'static', 'uploads', 'logos')
        os.makedirs(logo_path, exist_ok=True)
        logo_file.save(os.path.join(logo_path, filename))
        Setting.set('shop_logo', filename)

    flash('Settings updated successfully!', 'success')
    return redirect(url_for('settings.index'))


@settings_bp.route('/backup', methods=['POST'])
@login_required
def backup():
    if not current_user.is_admin():
        flash('Admin access required.', 'danger')
        return redirect(url_for('settings.index'))

    try:
        import subprocess
        from datetime import datetime
        backup_dir = 'backups'
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"backup_{timestamp}.sql"
        filepath = os.path.join(backup_dir, filename)

        # Basic mysqldump (requires mysqldump in PATH)
        db_url = current_app.config['SQLALCHEMY_DATABASE_URI']
        flash(f'Backup feature: run `mysqldump navdurga_pos > {filepath}` from command line.', 'info')
    except Exception as e:
        flash(f'Backup failed: {str(e)}', 'danger')

    return redirect(url_for('settings.index'))
