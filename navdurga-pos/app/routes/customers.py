from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.models.customer import Customer
from app.models.sale import Sale

customers_bp = Blueprint('customers', __name__)


@customers_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    query = Customer.query.filter_by(is_active=True)
    if search:
        query = query.filter(
            (Customer.name.ilike(f'%{search}%')) |
            (Customer.phone.ilike(f'%{search}%'))
        )
    customers = query.order_by(Customer.name).paginate(page=page, per_page=20)
    return render_template('customers/index.html', customers=customers, search=search)


@customers_bp.route('/add', methods=['POST'])
@login_required
def add():
    customer = Customer(
        name=request.form['name'],
        phone=request.form.get('phone'),
        email=request.form.get('email'),
        address=request.form.get('address'),
        city=request.form.get('city'),
    )
    db.session.add(customer)
    db.session.commit()
    return jsonify({'success': True, 'id': customer.id, 'name': customer.name, 'phone': customer.phone})


@customers_bp.route('/view/<int:id>')
@login_required
def view(id):
    customer = Customer.query.get_or_404(id)
    sales = Sale.query.filter_by(customer_id=id, status='completed').order_by(Sale.sale_date.desc()).all()
    return render_template('customers/view.html', customer=customer, sales=sales)


@customers_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    customer = Customer.query.get_or_404(id)
    if request.method == 'POST':
        customer.name = request.form['name']
        customer.phone = request.form.get('phone')
        customer.email = request.form.get('email')
        customer.address = request.form.get('address')
        customer.city = request.form.get('city')
        db.session.commit()
        flash('Customer updated!', 'success')
        return redirect(url_for('customers.index'))
    return render_template('customers/form.html', customer=customer)


@customers_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('customers.index'))
    customer = Customer.query.get_or_404(id)
    customer.is_active = False
    db.session.commit()
    flash('Customer deleted.', 'success')
    return redirect(url_for('customers.index'))


@customers_bp.route('/api/search')
@login_required
def api_search():
    q = request.args.get('q', '')
    customers = Customer.query.filter(
        Customer.is_active == True,
        (Customer.name.ilike(f'%{q}%')) | (Customer.phone.ilike(f'%{q}%'))
    ).limit(10).all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'phone': c.phone or '',
        'total_purchases': float(c.total_purchases)
    } for c in customers])
