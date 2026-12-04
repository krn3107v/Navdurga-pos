from app.extensions import db
from datetime import datetime


class Purchase(db.Model):
    __tablename__ = 'purchases'
    id = db.Column(db.Integer, primary_key=True)
    purchase_number = db.Column(db.String(50), nullable=False, unique=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id', ondelete='SET NULL'))
    invoice_number = db.Column(db.String(100))
    purchase_date = db.Column(db.Date, nullable=False)
    subtotal = db.Column(db.Numeric(12, 2), default=0.00)
    discount = db.Column(db.Numeric(10, 2), default=0.00)
    gst_amount = db.Column(db.Numeric(10, 2), default=0.00)
    total_amount = db.Column(db.Numeric(12, 2), default=0.00)
    paid_amount = db.Column(db.Numeric(12, 2), default=0.00)
    balance = db.Column(db.Numeric(12, 2), default=0.00)
    payment_status = db.Column(db.Enum('paid', 'partial', 'unpaid'), default='unpaid')
    payment_method = db.Column(db.String(50))
    notes = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = db.relationship('PurchaseItem', backref='purchase', lazy='dynamic', cascade='all, delete-orphan')

    def status_badge(self):
        colors = {'paid': 'success', 'partial': 'warning', 'unpaid': 'danger'}
        return colors.get(self.payment_status, 'secondary')

    def __repr__(self):
        return f'<Purchase {self.purchase_number}>'


class PurchaseItem(db.Model):
    __tablename__ = 'purchase_items'
    id = db.Column(db.Integer, primary_key=True)
    purchase_id = db.Column(db.Integer, db.ForeignKey('purchases.id', ondelete='CASCADE'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    purchase_price = db.Column(db.Numeric(10, 2), nullable=False)
    gst_percent = db.Column(db.Numeric(5, 2), default=0.00)
    gst_amount = db.Column(db.Numeric(10, 2), default=0.00)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)

    product = db.relationship('Product', backref='purchase_items')
