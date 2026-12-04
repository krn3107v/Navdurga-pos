from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, make_response
from flask_login import login_required, current_user
from datetime import datetime
from app.extensions import db
from app.models.sale import Sale, SaleItem
from app.models.product import Product
from app.models.customer import Customer
from app.models.category import Category
from app.models.inventory import Inventory
from app.models.settings import Setting
from app.models.audit import ActivityLog

pos_bp = Blueprint('pos', __name__)


def generate_invoice_number():
    prefix = Setting.get('invoice_prefix', 'INV')
    from datetime import date
    last = Sale.query.order_by(Sale.id.desc()).first()
    num = (last.id + 1) if last else 1
    return f"{prefix}-{date.today().strftime('%Y%m%d')}-{num:04d}"


@pos_bp.route('/')
@login_required
def index():
    categories = Category.query.filter_by(is_active=True).all()
    products = Product.query.filter(
        Product.is_active == True,
        Product.stock_quantity > 0
    ).order_by(Product.name).all()
    settings = Setting.get_all_as_dict()
    return render_template('pos/index.html', categories=categories, products=products, settings=settings)


@pos_bp.route('/create-sale', methods=['POST'])
@login_required
def create_sale():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    try:
        customer_id = data.get('customer_id')
        customer_name = data.get('customer_name', 'Walk-in Customer')
        customer_phone = data.get('customer_phone', '')
        items = data.get('items', [])
        payment_method = data.get('payment_method', 'cash')
        bill_discount = float(data.get('bill_discount', 0))
        discount_type = data.get('discount_type', 'fixed')
        discount_reason = data.get('discount_reason', '')
        paid_amount = float(data.get('paid_amount', 0))
        cash_amount = float(data.get('cash_amount', 0))
        upi_amount = float(data.get('upi_amount', 0))
        card_amount = float(data.get('card_amount', 0))

        if not items:
            return jsonify({'error': 'Cart is empty'}), 400

        subtotal = 0
        product_discount_total = 0
        gst_total = 0
        sale_items = []

        for item in items:
            product = Product.query.get(item['product_id'])
            if not product:
                return jsonify({'error': f'Product not found: {item["product_id"]}'}), 400

            qty = int(item['quantity'])
            if product.stock_quantity < qty:
                return jsonify({'error': f'Insufficient stock for {product.name}. Available: {product.stock_quantity}'}), 400

            price = float(item.get('price', product.selling_price))
            item_discount = float(item.get('discount', 0))
            item_discount_type = item.get('discount_type', 'fixed')
            gst = float(item.get('gst_percent', product.gst_percent))

            if item_discount_type == 'percent':
                item_discount_amt = price * qty * item_discount / 100
            else:
                item_discount_amt = item_discount

            line_base = price * qty - item_discount_amt
            gst_amt = line_base * gst / 100
            line_total = line_base + gst_amt

            subtotal += price * qty
            product_discount_total += item_discount_amt
            gst_total += gst_amt

            sale_items.append({
                'product': product,
                'quantity': qty,
                'selling_price': price,
                'discount': item_discount,
                'discount_type': item_discount_type,
                'gst_percent': gst,
                'gst_amount': gst_amt,
                'total_amount': line_total
            })

        # Bill-level discount
        if discount_type == 'percent':
            bill_discount_amt = (subtotal - product_discount_total) * bill_discount / 100
        else:
            bill_discount_amt = bill_discount

        cgst = gst_total / 2
        sgst = gst_total / 2
        grand_total = subtotal - product_discount_total - bill_discount_amt + gst_total
        change_amount = max(0, paid_amount - grand_total)

        # Create sale
        sale = Sale(
            invoice_number=generate_invoice_number(),
            customer_id=customer_id,
            customer_name=customer_name,
            customer_phone=customer_phone,
            subtotal=subtotal,
            product_discount=product_discount_total,
            bill_discount=bill_discount_amt,
            discount_type=discount_type,
            discount_reason=discount_reason,
            gst_amount=gst_total,
            cgst=cgst,
            sgst=sgst,
            grand_total=grand_total,
            paid_amount=paid_amount,
            change_amount=change_amount,
            payment_method=payment_method,
            cash_amount=cash_amount,
            upi_amount=upi_amount,
            card_amount=card_amount,
            user_id=current_user.id,
            status='completed'
        )
        db.session.add(sale)
        db.session.flush()

        for item_data in sale_items:
            product = item_data.pop('product')
            si = SaleItem(sale_id=sale.id, product_id=product.id,
                          product_name=product.name, **item_data)
            db.session.add(si)

            # Deduct stock
            product.stock_quantity -= item_data['quantity']

            # Log inventory
            inv = Inventory(
                product_id=product.id,
                transaction_type='sale',
                quantity=item_data['quantity'],
                reference_type='sale',
                reference_id=sale.id,
                user_id=current_user.id
            )
            db.session.add(inv)

        # Update customer total purchases
        if customer_id:
            customer = Customer.query.get(customer_id)
            if customer:
                customer.total_purchases = float(customer.total_purchases) + grand_total

        db.session.commit()
        ActivityLog.log(current_user.id, f'Created sale: {sale.invoice_number}', 'pos', sale.id)

        return jsonify({
            'success': True,
            'invoice_number': sale.invoice_number,
            'grand_total': float(grand_total),
            'change_amount': float(change_amount),
            'sale_id': sale.id
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@pos_bp.route('/invoice/<int:sale_id>')
@login_required
def invoice(sale_id):
    sale = Sale.query.get_or_404(sale_id)
    settings = Setting.get_all_as_dict()
    return render_template('pos/invoice.html', sale=sale, settings=settings)


@pos_bp.route('/sales')
@login_required
def sales_list():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    query = Sale.query
    if not current_user.is_manager():
        query = query.filter_by(user_id=current_user.id)
    if search:
        query = query.filter(
            (Sale.invoice_number.ilike(f'%{search}%')) |
            (Sale.customer_name.ilike(f'%{search}%')) |
            (Sale.customer_phone.ilike(f'%{search}%'))
        )
    sales = query.order_by(Sale.sale_date.desc()).paginate(page=page, per_page=20)
    return render_template('pos/sales_list.html', sales=sales, search=search)
