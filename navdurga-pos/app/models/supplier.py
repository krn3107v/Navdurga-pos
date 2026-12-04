from app.extensions import db
from datetime import datetime


class Supplier(db.Model):
    __tablename__ = 'suppliers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    gst_number = db.Column(db.String(30))
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(10))
    balance = db.Column(db.Numeric(12, 2), default=0.00)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    products = db.relationship('Product', backref='supplier', lazy='dynamic')
    purchases = db.relationship('Purchase', backref='supplier', lazy='dynamic')
    payments = db.relationship('SupplierPayment', backref='supplier', lazy='dynamic')

    def total_purchase_amount(self):
        return sum(p.total_amount for p in self.purchases) or 0

    def total_paid(self):
        return sum(p.amount for p in self.payments) or 0

    def __repr__(self):
        return f'<Supplier {self.name}>'


class SupplierPayment(db.Model):
    __tablename__ = 'supplier_payments'
    id = db.Column(db.Integer, primary_key=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id', ondelete='CASCADE'), nullable=False)
    purchase_id = db.Column(db.Integer, db.ForeignKey('purchases.id', ondelete='SET NULL'))
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    payment_method = db.Column(db.String(50))
    payment_date = db.Column(db.Date, nullable=False)
    notes = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
