from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models.category import Category
import re

categories_bp = Blueprint('categories', __name__)


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'[^\w-]', '', text)
    return text


@categories_bp.route('/')
@login_required
def index():
    categories = Category.query.order_by(Category.name).all()
    return render_template('categories/index.html', categories=categories)


@categories_bp.route('/add', methods=['POST'])
@login_required
def add():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('categories.index'))

    name = request.form.get('name', '').strip()
    if not name:
        flash('Category name is required.', 'danger')
        return redirect(url_for('categories.index'))

    slug = slugify(name)
    existing = Category.query.filter_by(slug=slug).first()
    if existing:
        flash(f'Category "{name}" already exists.', 'warning')
        return redirect(url_for('categories.index'))

    cat = Category(
        name=name,
        slug=slug,
        description=request.form.get('description')
    )
    db.session.add(cat)
    db.session.commit()
    flash(f'Category "{name}" added!', 'success')
    return redirect(url_for('categories.index'))


@categories_bp.route('/edit/<int:id>', methods=['POST'])
@login_required
def edit(id):
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('categories.index'))

    cat = Category.query.get_or_404(id)
    cat.name = request.form.get('name', cat.name).strip()
    cat.description = request.form.get('description', cat.description)
    db.session.commit()
    flash('Category updated!', 'success')
    return redirect(url_for('categories.index'))


@categories_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_admin():
        flash('Only admin can delete categories.', 'danger')
        return redirect(url_for('categories.index'))

    cat = Category.query.get_or_404(id)
    if cat.products.count() > 0:
        cat.is_active = False
        db.session.commit()
        flash(f'Category "{cat.name}" deactivated (has products).', 'warning')
    else:
        db.session.delete(cat)
        db.session.commit()
        flash(f'Category "{cat.name}" deleted.', 'success')
    return redirect(url_for('categories.index'))
