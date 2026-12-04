from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.audit import ActivityLog

inventory_bp = Blueprint('inventory', __name__)


@inventory_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    tx_type = request.args.get('type', '')
    product_id = request.args.get('product_id', type=int)

    query = Inventory.query.join(Product)
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))
    if tx_type:
        query = query.filter(Inventory.transaction_type == tx_type)
    if product_id:
        query = query.filter(Inventory.product_id == product_id)

    logs = query.order_by(Inventory.created_at.desc()).paginate(page=page, per_page=30)
    products = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    return render_template('inventory/index.html', logs=logs, products=products, search=search, tx_type=tx_type)


@inventory_bp.route('/stock-in', methods=['POST'])
@login_required
def stock_in():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('inventory.index'))

    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', type=int)
    notes = request.form.get('notes', '')

    product = Product.query.get_or_404(product_id)
    product.stock_quantity += quantity

    inv = Inventory(
        product_id=product_id,
        transaction_type='stock_in',
        quantity=quantity,
        notes=notes,
        user_id=current_user.id
    )
    db.session.add(inv)
    db.session.commit()
    ActivityLog.log(current_user.id, f'Stock In: {product.name} +{quantity}', 'inventory', product_id)
    flash(f'Added {quantity} units to {product.name}.', 'success')
    return redirect(url_for('inventory.index'))


@inventory_bp.route('/stock-out', methods=['POST'])
@login_required
def stock_out():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('inventory.index'))

    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', type=int)
    notes = request.form.get('notes', '')

    product = Product.query.get_or_404(product_id)
    if product.stock_quantity < quantity:
        flash('Insufficient stock.', 'danger')
        return redirect(url_for('inventory.index'))

    product.stock_quantity -= quantity
    inv = Inventory(
        product_id=product_id,
        transaction_type='stock_out',
        quantity=quantity,
        notes=notes,
        user_id=current_user.id
    )
    db.session.add(inv)
    db.session.commit()
    ActivityLog.log(current_user.id, f'Stock Out: {product.name} -{quantity}', 'inventory', product_id)
    flash(f'Removed {quantity} units from {product.name}.', 'success')
    return redirect(url_for('inventory.index'))


@inventory_bp.route('/adjustment', methods=['POST'])
@login_required
def adjustment():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('inventory.index'))

    product_id = request.form.get('product_id', type=int)
    new_quantity = request.form.get('quantity', type=int)
    notes = request.form.get('notes', '')

    product = Product.query.get_or_404(product_id)
    diff = new_quantity - product.stock_quantity
    product.stock_quantity = new_quantity

    inv = Inventory(
        product_id=product_id,
        transaction_type='adjustment',
        quantity=diff,
        notes=f'Adjusted to {new_quantity}. {notes}',
        user_id=current_user.id
    )
    db.session.add(inv)
    db.session.commit()
    flash(f'Stock adjusted for {product.name} to {new_quantity} units.', 'success')
    return redirect(url_for('inventory.index'))


@inventory_bp.route('/damaged', methods=['POST'])
@login_required
def damaged():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('inventory.index'))

    product_id = request.form.get('product_id', type=int)
    quantity = request.form.get('quantity', type=int)
    notes = request.form.get('notes', '')

    product = Product.query.get_or_404(product_id)
    product.stock_quantity = max(0, product.stock_quantity - quantity)

    inv = Inventory(
        product_id=product_id,
        transaction_type='damaged',
        quantity=quantity,
        notes=notes,
        user_id=current_user.id
    )
    db.session.add(inv)
    db.session.commit()
    flash(f'{quantity} damaged units marked for {product.name}.', 'warning')
    return redirect(url_for('inventory.index'))
