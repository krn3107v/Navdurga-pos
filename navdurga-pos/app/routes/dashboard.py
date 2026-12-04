from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func, extract
from datetime import datetime, date, timedelta
from app.extensions import db
from app.models.sale import Sale, SaleItem
from app.models.product import Product
from app.models.customer import Customer
from app.models.supplier import Supplier
from app.models.purchase import Purchase
from app.models.returns import Return

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    today = date.today()
    month_start = today.replace(day=1)

    # KPI Stats
    today_sales = db.session.query(func.coalesce(func.sum(Sale.grand_total), 0)).filter(
        func.date(Sale.sale_date) == today,
        Sale.status == 'completed'
    ).scalar()

    monthly_sales = db.session.query(func.coalesce(func.sum(Sale.grand_total), 0)).filter(
        func.date(Sale.sale_date) >= month_start,
        Sale.status == 'completed'
    ).scalar()

    total_products = Product.query.filter_by(is_active=True).count()
    total_customers = Customer.query.filter_by(is_active=True).count()
    total_suppliers = Supplier.query.filter_by(is_active=True).count()

    total_purchase = db.session.query(func.coalesce(func.sum(Purchase.total_amount), 0)).scalar()

    today_revenue = float(today_sales)
    today_cost = db.session.query(func.coalesce(
        func.sum(SaleItem.quantity * func.cast(SaleItem.selling_price, db.Float)), 0
    )).join(Sale).filter(
        func.date(Sale.sale_date) == today,
        Sale.status == 'completed'
    ).scalar() or 0

    low_stock = Product.query.filter(
        Product.stock_quantity > 0,
        Product.stock_quantity <= Product.minimum_stock,
        Product.is_active == True
    ).all()

    out_of_stock = Product.query.filter(
        Product.stock_quantity == 0,
        Product.is_active == True
    ).all()

    # Recent Sales
    recent_sales = Sale.query.filter_by(status='completed').order_by(
        Sale.sale_date.desc()
    ).limit(10).all()

    # Top selling products (last 30 days)
    top_products = db.session.query(
        Product.name,
        func.sum(SaleItem.quantity).label('total_qty'),
        func.sum(SaleItem.total_amount).label('total_revenue')
    ).join(SaleItem, Product.id == SaleItem.product_id)\
     .join(Sale, SaleItem.sale_id == Sale.id)\
     .filter(
        Sale.status == 'completed',
        func.date(Sale.sale_date) >= today - timedelta(days=30)
     ).group_by(Product.id, Product.name)\
      .order_by(func.sum(SaleItem.quantity).desc())\
      .limit(5).all()

    # Monthly sales chart data (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        d = today.replace(day=1) - timedelta(days=i * 30)
        month_total = db.session.query(func.coalesce(func.sum(Sale.grand_total), 0)).filter(
            extract('month', Sale.sale_date) == d.month,
            extract('year', Sale.sale_date) == d.year,
            Sale.status == 'completed'
        ).scalar()
        monthly_data.append({
            'month': d.strftime('%b %Y'),
            'total': float(month_total)
        })

    stats = {
        'today_sales': float(today_sales),
        'monthly_sales': float(monthly_sales),
        'total_products': total_products,
        'total_customers': total_customers,
        'total_suppliers': total_suppliers,
        'total_purchase': float(total_purchase),
        'low_stock_count': len(low_stock),
        'out_of_stock_count': len(out_of_stock),
    }

    return render_template('dashboard/index.html',
        stats=stats,
        recent_sales=recent_sales,
        top_products=top_products,
        low_stock=low_stock,
        out_of_stock=out_of_stock,
        monthly_data=monthly_data
    )


@dashboard_bp.route('/api/chart/daily-sales')
@login_required
def chart_daily_sales():
    """API endpoint for daily sales chart (last 7 days)."""
    today = date.today()
    labels = []
    data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        total = db.session.query(func.coalesce(func.sum(Sale.grand_total), 0)).filter(
            func.date(Sale.sale_date) == d,
            Sale.status == 'completed'
        ).scalar()
        labels.append(d.strftime('%a %d'))
        data.append(float(total))
    return jsonify({'labels': labels, 'data': data})
