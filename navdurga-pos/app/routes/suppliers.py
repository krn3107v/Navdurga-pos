from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import date
from app.extensions import db
from app.models.supplier import Supplier, SupplierPayment
from app.models.purchase import Purchase
from app.models.audit import ActivityLog

suppliers_bp = Blueprint('suppliers', __name__)


@suppliers_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    query = Supplier.query.filter_by(is_active=True)
    if search:
        query = query.filter(
            (Supplier.name.ilike(f'%{search}%')) |
            (Supplier.phone.ilike(f'%{search}%')) |
            (Supplier.company.ilike(f'%{search}%'))
        )
    suppliers = query.order_by(Supplier.name).paginate(page=page, per_page=20)
    return render_template('suppliers/index.html', suppliers=suppliers, search=search)


@suppliers_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('suppliers.index'))

    if request.method == 'POST':
        supplier = Supplier(
            name=request.form['name'],
            company=request.form.get('company'),
            phone=request.form.get('phone'),
            email=request.form.get('email'),
            gst_number=request.form.get('gst_number'),
            address=request.form.get('address'),
            city=request.form.get('city'),
            state=request.form.get('state'),
            pincode=request.form.get('pincode'),
        )
        db.session.add(supplier)
        db.session.commit()
        ActivityLog.log(current_user.id, f'Added supplier: {supplier.name}', 'suppliers', supplier.id)
        flash(f'Supplier "{supplier.name}" added!', 'success')
        return redirect(url_for('suppliers.index'))

    return render_template('suppliers/form.html', supplier=None)


@suppliers_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('suppliers.index'))

    supplier = Supplier.query.get_or_404(id)
    if request.method == 'POST':
        supplier.name = request.form['name']
        supplier.company = request.form.get('company')
        supplier.phone = request.form.get('phone')
        supplier.email = request.form.get('email')
        supplier.gst_number = request.form.get('gst_number')
        supplier.address = request.form.get('address')
        supplier.city = request.form.get('city')
        supplier.state = request.form.get('state')
        supplier.pincode = request.form.get('pincode')
        db.session.commit()
        flash('Supplier updated!', 'success')
        return redirect(url_for('suppliers.index'))

    return render_template('suppliers/form.html', supplier=supplier)


@suppliers_bp.route('/view/<int:id>')
@login_required
def view(id):
    supplier = Supplier.query.get_or_404(id)
    purchases = Purchase.query.filter_by(supplier_id=id).order_by(Purchase.purchase_date.desc()).limit(20).all()
    payments = SupplierPayment.query.filter_by(supplier_id=id).order_by(SupplierPayment.payment_date.desc()).all()
    return render_template('suppliers/view.html', supplier=supplier, purchases=purchases, payments=payments)


@suppliers_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_admin():
        flash('Only admin can delete suppliers.', 'danger')
        return redirect(url_for('suppliers.index'))

    supplier = Supplier.query.get_or_404(id)
    supplier.is_active = False
    db.session.commit()
    flash(f'Supplier "{supplier.name}" deleted.', 'success')
    return redirect(url_for('suppliers.index'))


@suppliers_bp.route('/add-payment', methods=['POST'])
@login_required
def add_payment():
    supplier_id = request.form.get('supplier_id', type=int)
    supplier = Supplier.query.get_or_404(supplier_id)

    amount = float(request.form.get('amount', 0))
    payment = SupplierPayment(
        supplier_id=supplier_id,
        amount=amount,
        payment_method=request.form.get('payment_method', 'cash'),
        payment_date=date.today(),
        notes=request.form.get('notes'),
        user_id=current_user.id
    )
    supplier.balance = max(0, float(supplier.balance) - amount)
    db.session.add(payment)
    db.session.commit()
    flash(f'Payment of ₹{amount:.2f} recorded.', 'success')
    return redirect(url_for('suppliers.view', id=supplier_id))
