from app.extensions import db
from datetime import datetime


class Sale(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), nullable=False, unique=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id', ondelete='SET NULL'))
    customer_name = db.Column(db.String(150))
    customer_phone = db.Column(db.String(20))
    sale_date = db.Column(db.DateTime, default=datetime.utcnow)
    subtotal = db.Column(db.Numeric(12, 2), default=0.00)
    product_discount = db.Column(db.Numeric(10, 2), default=0.00)
    bill_discount = db.Column(db.Numeric(10, 2), default=0.00)
    discount_type = db.Column(db.String(20), default='fixed')
    discount_reason = db.Column(db.String(200))
    gst_amount = db.Column(db.Numeric(10, 2), default=0.00)
    cgst = db.Column(db.Numeric(10, 2), default=0.00)
    sgst = db.Column(db.Numeric(10, 2), default=0.00)
    grand_total = db.Column(db.Numeric(12, 2), default=0.00)
    paid_amount = db.Column(db.Numeric(12, 2), default=0.00)
    change_amount = db.Column(db.Numeric(10, 2), default=0.00)
    payment_method = db.Column(db.Enum('cash', 'upi', 'card', 'split'), default='cash')
    cash_amount = db.Column(db.Numeric(12, 2), default=0.00)
    upi_amount = db.Column(db.Numeric(12, 2), default=0.00)
    card_amount = db.Column(db.Numeric(12, 2), default=0.00)
    status = db.Column(db.Enum('completed', 'cancelled', 'returned'), default='completed')
    notes = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))

    items = db.relationship('SaleItem', backref='sale', lazy='dynamic', cascade='all, delete-orphan')

    def status_badge(self):
        colors = {'completed': 'success', 'cancelled': 'danger', 'returned': 'warning'}
        return colors.get(self.status, 'secondary')

    def __repr__(self):
        return f'<Sale {self.invoice_number}>'


class SaleItem(db.Model):
    __tablename__ = 'sale_items'
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sales.id', ondelete='CASCADE'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    product_name = db.Column(db.String(200))
    quantity = db.Column(db.Integer, nullable=False)
    selling_price = db.Column(db.Numeric(10, 2), nullable=False)
    discount = db.Column(db.Numeric(10, 2), default=0.00)
    discount_type = db.Column(db.String(20), default='fixed')
    gst_percent = db.Column(db.Numeric(5, 2), default=0.00)
    gst_amount = db.Column(db.Numeric(10, 2), default=0.00)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)

    product = db.relationship('Product', backref='sale_items')
