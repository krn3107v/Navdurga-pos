from flask import Blueprint, render_template, request, make_response
from flask_login import login_required, current_user
from sqlalchemy import func, extract
from datetime import date, timedelta
from app.extensions import db
from app.models.sale import Sale, SaleItem
from app.models.product import Product
from app.models.customer import Customer
from app.models.purchase import Purchase
from app.models.returns import Return
import io

reports_bp = Blueprint('reports', __name__)


def get_date_range():
    from_date = request.args.get('from_date', str(date.today() - timedelta(days=30)))
    to_date = request.args.get('to_date', str(date.today()))
    try:
        from_date = date.fromisoformat(from_date)
        to_date = date.fromisoformat(to_date)
    except ValueError:
        from_date = date.today() - timedelta(days=30)
        to_date = date.today()
    return from_date, to_date


@reports_bp.route('/')
@login_required
def index():
    return render_template('reports/index.html')


@reports_bp.route('/sales')
@login_required
def sales_report():
    from_date, to_date = get_date_range()
    sales = Sale.query.filter(
        func.date(Sale.sale_date) >= from_date,
        func.date(Sale.sale_date) <= to_date,
        Sale.status == 'completed'
    ).order_by(Sale.sale_date.desc()).all()

    total_revenue = sum(float(s.grand_total) for s in sales)
    total_discount = sum(float(s.product_discount) + float(s.bill_discount) for s in sales)
    total_gst = sum(float(s.gst_amount) for s in sales)

    return render_template('reports/sales.html',
        sales=sales,
        from_date=from_date,
        to_date=to_date,
        total_revenue=total_revenue,
        total_discount=total_discount,
        total_gst=total_gst,
        report_type='sales'
    )


@reports_bp.route('/stock')
@login_required
def stock_report():
    products = Product.query.filter_by(is_active=True).order_by(Product.name).all()
    total_value = sum(float(p.stock_quantity) * float(p.selling_price) for p in products)
    total_cost = sum(float(p.stock_quantity) * float(p.purchase_price) for p in products)
    return render_template('reports/stock.html',
        products=products,
        total_value=total_value,
        total_cost=total_cost
    )


@reports_bp.route('/profit-loss')
@login_required
def profit_loss():
    if not current_user.is_manager():
        from flask import flash, redirect, url_for
        flash('Access denied.', 'danger')
        return redirect(url_for('reports.index'))

    from_date, to_date = get_date_range()

    sales = Sale.query.filter(
        func.date(Sale.sale_date) >= from_date,
        func.date(Sale.sale_date) <= to_date,
        Sale.status == 'completed'
    ).all()

    revenue = sum(float(s.grand_total) for s in sales)

    # Estimate cost from sale items
    cost = 0
    for s in sales:
        for si in s.items:
            if si.product:
                cost += float(si.product.purchase_price) * si.quantity

    profit = revenue - cost
    margin = (profit / revenue * 100) if revenue > 0 else 0

    purchases = Purchase.query.filter(
        func.date(Purchase.purchase_date) >= from_date,
        func.date(Purchase.purchase_date) <= to_date
    ).all()
    total_purchase = sum(float(p.total_amount) for p in purchases)

    return render_template('reports/profit_loss.html',
        from_date=from_date,
        to_date=to_date,
        revenue=revenue,
        cost=cost,
        profit=profit,
        margin=margin,
        total_purchase=total_purchase
    )


@reports_bp.route('/gst')
@login_required
def gst_report():
    if not current_user.is_manager():
        from flask import flash, redirect, url_for
        flash('Access denied.', 'danger')
        return redirect(url_for('reports.index'))

    from_date, to_date = get_date_range()
    sales = Sale.query.filter(
        func.date(Sale.sale_date) >= from_date,
        func.date(Sale.sale_date) <= to_date,
        Sale.status == 'completed'
    ).all()

    total_cgst = sum(float(s.cgst) for s in sales)
    total_sgst = sum(float(s.sgst) for s in sales)
    total_gst = total_cgst + total_sgst

    return render_template('reports/gst.html',
        sales=sales,
        from_date=from_date,
        to_date=to_date,
        total_cgst=total_cgst,
        total_sgst=total_sgst,
        total_gst=total_gst
    )


@reports_bp.route('/returns')
@login_required
def returns_report():
    from_date, to_date = get_date_range()
    returns = Return.query.filter(
        func.date(Return.return_date) >= from_date,
        func.date(Return.return_date) <= to_date
    ).all()
    total_refund = sum(float(r.refund_amount) for r in returns)
    return render_template('reports/returns.html',
        returns=returns,
        from_date=from_date,
        to_date=to_date,
        total_refund=total_refund
    )


@reports_bp.route('/export/sales/excel')
@login_required
def export_sales_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    from_date, to_date = get_date_range()
    sales = Sale.query.filter(
        func.date(Sale.sale_date) >= from_date,
        func.date(Sale.sale_date) <= to_date,
        Sale.status == 'completed'
    ).order_by(Sale.sale_date.desc()).all()

    wb = Workbook()
    ws = wb.active
    ws.title = 'Sales Report'

    headers = ['Invoice No', 'Date', 'Customer', 'Phone', 'Subtotal', 'Discount', 'GST', 'Grand Total', 'Payment']
    header_fill = PatternFill(start_color='4F46E5', end_color='4F46E5', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True)

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    for row, sale in enumerate(sales, 2):
        ws.cell(row=row, column=1, value=sale.invoice_number)
        ws.cell(row=row, column=2, value=sale.sale_date.strftime('%d-%m-%Y %H:%M'))
        ws.cell(row=row, column=3, value=sale.customer_name)
        ws.cell(row=row, column=4, value=sale.customer_phone)
        ws.cell(row=row, column=5, value=float(sale.subtotal))
        ws.cell(row=row, column=6, value=float(sale.product_discount) + float(sale.bill_discount))
        ws.cell(row=row, column=7, value=float(sale.gst_amount))
        ws.cell(row=row, column=8, value=float(sale.grand_total))
        ws.cell(row=row, column=9, value=sale.payment_method)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    response.headers['Content-Disposition'] = f'attachment; filename=sales_report_{from_date}_to_{to_date}.xlsx'
    return response
