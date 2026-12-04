import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models.product import Product
from app.models.category import Category
from app.models.supplier import Supplier
from app.models.inventory import Inventory
from app.models.audit import ActivityLog

products_bp = Blueprint('products', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        upload_path = os.path.join(current_app.root_path, 'static', 'uploads', 'products')
        os.makedirs(upload_path, exist_ok=True)
        file.save(os.path.join(upload_path, filename))
        return filename
    return None


@products_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category_id = request.args.get('category_id', type=int)
    supplier_id = request.args.get('supplier_id', type=int)
    stock_filter = request.args.get('stock_filter', '')

    query = Product.query.filter_by(is_active=True)

    if search:
        query = query.filter(
            (Product.name.ilike(f'%{search}%')) |
            (Product.sku.ilike(f'%{search}%')) |
            (Product.barcode.ilike(f'%{search}%'))
        )
    if category_id:
        query = query.filter_by(category_id=category_id)
    if supplier_id:
        query = query.filter_by(supplier_id=supplier_id)
    if stock_filter == 'low':
        query = query.filter(Product.stock_quantity > 0, Product.stock_quantity <= Product.minimum_stock)
    elif stock_filter == 'out':
        query = query.filter(Product.stock_quantity == 0)

    products = query.order_by(Product.name).paginate(page=page, per_page=20)
    categories = Category.query.filter_by(is_active=True).all()
    suppliers = Supplier.query.filter_by(is_active=True).all()

    return render_template('products/index.html',
        products=products,
        categories=categories,
        suppliers=suppliers,
        search=search,
        category_id=category_id,
        supplier_id=supplier_id,
        stock_filter=stock_filter
    )


@products_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('products.index'))

    categories = Category.query.filter_by(is_active=True).all()
    suppliers = Supplier.query.filter_by(is_active=True).all()

    if request.method == 'POST':
        image_file = request.files.get('image')
        image_filename = save_image(image_file)

        product = Product(
            name=request.form['name'],
            sku=request.form.get('sku') or None,
            barcode=request.form.get('barcode') or None,
            category_id=request.form.get('category_id') or None,
            brand=request.form.get('brand'),
            fabric=request.form.get('fabric'),
            size=request.form.get('size'),
            color=request.form.get('color'),
            purchase_price=float(request.form.get('purchase_price', 0)),
            selling_price=float(request.form.get('selling_price', 0)),
            gst_percent=float(request.form.get('gst_percent', 0)),
            stock_quantity=int(request.form.get('stock_quantity', 0)),
            minimum_stock=int(request.form.get('minimum_stock', 5)),
            rack_number=request.form.get('rack_number'),
            supplier_id=request.form.get('supplier_id') or None,
            image=image_filename,
            description=request.form.get('description'),
            is_active=True
        )
        db.session.add(product)
        db.session.flush()

        # Log initial stock
        if product.stock_quantity > 0:
            inv = Inventory(
                product_id=product.id,
                transaction_type='stock_in',
                quantity=product.stock_quantity,
                reference_type='initial',
                notes='Initial stock entry',
                user_id=current_user.id
            )
            db.session.add(inv)

        db.session.commit()
        ActivityLog.log(current_user.id, f'Added product: {product.name}', 'products', product.id)
        flash(f'Product "{product.name}" added successfully!', 'success')
        return redirect(url_for('products.index'))

    return render_template('products/form.html', product=None, categories=categories, suppliers=suppliers)


@products_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    if not current_user.is_manager():
        flash('Access denied.', 'danger')
        return redirect(url_for('products.index'))

    product = Product.query.get_or_404(id)
    categories = Category.query.filter_by(is_active=True).all()
    suppliers = Supplier.query.filter_by(is_active=True).all()

    if request.method == 'POST':
        image_file = request.files.get('image')
        if image_file and image_file.filename:
            product.image = save_image(image_file)

        product.name = request.form['name']
        product.sku = request.form.get('sku') or None
        product.barcode = request.form.get('barcode') or None
        product.category_id = request.form.get('category_id') or None
        product.brand = request.form.get('brand')
        product.fabric = request.form.get('fabric')
        product.size = request.form.get('size')
        product.color = request.form.get('color')
        product.purchase_price = float(request.form.get('purchase_price', 0))
        product.selling_price = float(request.form.get('selling_price', 0))
        product.gst_percent = float(request.form.get('gst_percent', 0))
        product.minimum_stock = int(request.form.get('minimum_stock', 5))
        product.rack_number = request.form.get('rack_number')
        product.supplier_id = request.form.get('supplier_id') or None
        product.description = request.form.get('description')

        db.session.commit()
        ActivityLog.log(current_user.id, f'Updated product: {product.name}', 'products', product.id)
        flash(f'Product "{product.name}" updated successfully!', 'success')
        return redirect(url_for('products.index'))

    return render_template('products/form.html', product=product, categories=categories, suppliers=suppliers)


@products_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    if not current_user.is_admin():
        flash('Only admin can delete products.', 'danger')
        return redirect(url_for('products.index'))

    product = Product.query.get_or_404(id)
    product.is_active = False
    db.session.commit()
    ActivityLog.log(current_user.id, f'Deleted product: {product.name}', 'products', product.id)
    flash(f'Product "{product.name}" deleted.', 'success')
    return redirect(url_for('products.index'))


@products_bp.route('/api/search')
@login_required
def api_search():
    """JSON search for POS barcode/name lookup."""
    q = request.args.get('q', '')
    products = Product.query.filter(
        Product.is_active == True,
        (Product.name.ilike(f'%{q}%')) |
        (Product.sku.ilike(f'%{q}%')) |
        (Product.barcode == q)
    ).limit(20).all()
    return jsonify([p.to_dict() for p in products])


@products_bp.route('/api/barcode/<barcode>')
@login_required
def api_by_barcode(barcode):
    product = Product.query.filter_by(barcode=barcode, is_active=True).first()
    if product:
        return jsonify(product.to_dict())
    return jsonify({'error': 'Product not found'}), 404
