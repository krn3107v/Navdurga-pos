from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app.extensions import db
from app.models.returns import Return, ReturnItem, Exchange
from app.models.sale import Sale, SaleItem
from app.models.product import Product
from app.models.inventory import Inventory
from app.models.settings import Setting
from app.models.audit import ActivityLog

returns_bp = Blueprint('returns', __name__)


def generate_return_number():
    prefix = Setting.get('return_prefix', 'RET')
    from datetime import date
    last = Return.query.order_by(Return.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f"{prefix}-{date.today().strftime('%Y%m%d')}-{num:04d}"


@returns_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    return_type = request.args.get('return_type', '')
    query = Return.query
    if search:
        query = query.filter(
            (Return.return_number.ilike(f'%{search}%')) |
            (Return.customer_name.ilike(f'%{search}%'))
        )
    if return_type:
        query = query.filter_by(return_type=return_type)
    returns = query.order_by(Return.return_date.desc()).paginate(page=page, per_page=20)
    products = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    return render_template('returns/index.html', returns=returns, search=search, return_type=return_type, products=products)


@returns_bp.route('/search-invoice', methods=['POST'])
@login_required
def search_invoice():
    q = request.form.get('q', '').strip()
    sale = Sale.query.filter(
        (Sale.invoice_number == q) |
        (Sale.customer_phone == q) |
        (Sale.customer_name.ilike(f'%{q}%'))
    ).filter_by(status='completed').first()

    if not sale:
        return jsonify({'error': 'Invoice not found'}), 404

    items = []
    for si in sale.items:
        items.append({
            'id': si.id,
            'product_id': si.product_id,
            'product_name': si.product_name,
            'quantity': si.quantity,
            'price': float(si.selling_price),
            'total': float(si.total_amount)
        })

    return jsonify({
        'sale_id': sale.id,
        'invoice_number': sale.invoice_number,
        'customer_name': sale.customer_name,
        'customer_phone': sale.customer_phone,
        'grand_total': float(sale.grand_total),
        'sale_date': sale.sale_date.strftime('%d-%m-%Y'),
        'items': items
    })


@returns_bp.route('/process', methods=['POST'])
@login_required
def process():
    data = request.get_json()
    try:
        sale_id = data.get('sale_id')
        return_type = data.get('return_type', 'full_return')
        items_data = data.get('items', [])
        reason = data.get('reason', '')

        sale = Sale.query.get(sale_id) if sale_id else None

        refund_total = 0
        ret = Return(
            return_number=generate_return_number(),
            sale_id=sale_id,
            customer_id=sale.customer_id if sale else None,
            customer_name=sale.customer_name if sale else data.get('customer_name'),
            return_type=return_type,
            reason=reason,
            status='completed',
            user_id=current_user.id
        )
        db.session.add(ret)
        db.session.flush()

        for item in items_data:
            product = Product.query.get(item['product_id'])
            qty = int(item['quantity'])
            price = float(item['price'])
            refund = qty * price

            ri = ReturnItem(
                return_id=ret.id,
                product_id=item['product_id'],
                quantity=qty,
                price=price,
                refund_amount=refund
            )
            db.session.add(ri)

            # Add stock back
            product.stock_quantity += qty
            inv = Inventory(
                product_id=item['product_id'],
                transaction_type='return',
                quantity=qty,
                reference_type='return',
                reference_id=ret.id,
                user_id=current_user.id
            )
            db.session.add(inv)
            refund_total += refund

        ret.refund_amount = refund_total
        ret.subtotal = refund_total

        # Handle Exchange replacement item
        if return_type == 'exchange' and data.get('replacement_product_id'):
            rep_id = int(data['replacement_product_id'])
            rep_qty = int(data.get('replacement_qty', 1))
            rep_product = Product.query.get(rep_id)

            if rep_product:
                if rep_product.stock_quantity < rep_qty:
                    return jsonify({'error': f'Insufficient stock for replacement product {rep_product.name}'}), 400

                rep_price = float(rep_product.selling_price)
                diff = (rep_price * rep_qty) - refund_total

                # Create Exchange Record
                exch = Exchange(
                    return_id=ret.id,
                    original_product_id=items_data[0]['product_id'] if items_data else None,
                    replacement_product_id=rep_id,
                    original_qty=items_data[0]['quantity'] if items_data else 1,
                    replacement_qty=rep_qty,
                    original_price=items_data[0]['price'] if items_data else 0,
                    replacement_price=rep_price,
                    price_difference=diff
                )
                db.session.add(exch)

                # Deduct replacement stock
                rep_product.stock_quantity -= rep_qty
                inv_out = Inventory(
                    product_id=rep_id,
                    transaction_type='stock_out',
                    quantity=rep_qty,
                    reference_type='exchange',
                    reference_id=ret.id,
                    notes=f'Replacement item for return {ret.return_number}',
                    user_id=current_user.id
                )
                db.session.add(inv_out)

                ret.exchange_amount = rep_price * rep_qty
                ret.balance_due = diff

        if sale:
            sale.status = 'returned'

        db.session.commit()
        return jsonify({
            'success': True,
            'return_number': ret.return_number,
            'refund_amount': refund_total,
            'balance_due': float(ret.balance_due) if ret.balance_due else 0.0
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

