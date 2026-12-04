from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import date
from app.extensions import db
from app.models.purchase import Purchase, PurchaseItem
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.inventory import Inventory
from app.models.audit import ActivityLog
from app.models.settings import Setting

purchases_bp = Blueprint('purchases', __name__)


def generate_purchase_number():
    prefix = Setting.get('purchase_prefix', 'PO')
    last = Purchase.query.order_by(Purchase.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f"{prefix}-{date.today().year}-{num:05d}"


@purchases_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    query = Purchase.query
    if search:
        query = query.filter(Purchase.purchase_number.ilike(f'%{search}%'))
    if status:
        query = query.filter_by(payment_status=status)
    purchases = query.order_by(Purchase.created_at.desc()).paginate(page=page, per_page=20)
    suppliers = Supplier.query.filter_by(is_active=True).all()
    return render_template('purchases/index.html', purchases=purchases, suppliers=suppliers, search=search, status=status)


@purchases_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('purchases.index'))

    suppliers = Supplier.query.filter_by(is_active=True).all()
    products = Product.query.filter_by(is_active=True).all()

    if request.method == 'POST':
        supplier_id = request.form.get('supplier_id') or None
        product_ids = request.form.getlist('product_id[]')
        quantities = request.form.getlist('quantity[]')
        prices = request.form.getlist('purchase_price[]')
        gst_percents = request.form.getlist('gst_percent[]')

        if not product_ids:
            flash('Add at least one product.', 'danger')
            return render_template('purchases/form.html', suppliers=suppliers, products=products)

        subtotal = 0
        gst_total = 0
        items_data = []

        for pid, qty, price, gst in zip(product_ids, quantities, prices, gst_percents):
            qty = int(qty)
            price = float(price)
            gst = float(gst)
            line_total = qty * price
            gst_amount = line_total * gst / 100
            items_data.append({
                'product_id': int(pid),
                'quantity': qty,
                'purchase_price': price,
                'gst_percent': gst,
                'gst_amount': gst_amount,
                'total_amount': line_total + gst_amount
            })
            subtotal += line_total
            gst_total += gst_amount

        total = subtotal + gst_total
        paid = float(request.form.get('paid_amount', 0))

        purchase = Purchase(
            purchase_number=generate_purchase_number(),
            supplier_id=supplier_id,
            invoice_number=request.form.get('invoice_number'),
            purchase_date=date.fromisoformat(request.form.get('purchase_date', str(date.today()))),
            subtotal=subtotal,
            gst_amount=gst_total,
            total_amount=total,
            paid_amount=paid,
            balance=total - paid,
            payment_status='paid' if paid >= total else ('partial' if paid > 0 else 'unpaid'),
            payment_method=request.form.get('payment_method', 'cash'),
            notes=request.form.get('notes'),
            user_id=current_user.id
        )
        db.session.add(purchase)
        db.session.flush()

        for item in items_data:
            pi = PurchaseItem(purchase_id=purchase.id, **item)
            db.session.add(pi)

            # Update product stock
            product = Product.query.get(item['product_id'])
            product.stock_quantity += item['quantity']

            # Log inventory
            inv = Inventory(
                product_id=item['product_id'],
                transaction_type='purchase',
                quantity=item['quantity'],
                reference_type='purchase',
                reference_id=purchase.id,
                user_id=current_user.id
            )
            db.session.add(inv)

        # Update supplier balance
        if supplier_id:
            supplier = Supplier.query.get(supplier_id)
            if supplier:
                supplier.balance = float(supplier.balance) + total - paid

        db.session.commit()
        ActivityLog.log(current_user.id, f'Created purchase: {purchase.purchase_number}', 'purchases', purchase.id)
        flash(f'Purchase {purchase.purchase_number} recorded!', 'success')
        return redirect(url_for('purchases.index'))

    return render_template('purchases/form.html', suppliers=suppliers, products=products)


@purchases_bp.route('/view/<int:id>')
@login_required
def view(id):
    purchase = Purchase.query.get_or_404(id)
    return render_template('purchases/view.html', purchase=purchase)
