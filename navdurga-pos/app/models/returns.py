from app.extensions import db
from datetime import datetime


class Return(db.Model):
    __tablename__ = 'returns'
    id = db.Column(db.Integer, primary_key=True)
    return_number = db.Column(db.String(50), nullable=False, unique=True)
    sale_id = db.Column(db.Integer, db.ForeignKey('sales.id', ondelete='SET NULL'))
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id', ondelete='SET NULL'))
    customer_name = db.Column(db.String(150))
    return_type = db.Column(
        db.Enum('full_return', 'partial_return', 'exchange', 'defective', 'wrong_size', 'wrong_color'),
        nullable=False
    )
    return_date = db.Column(db.DateTime, default=datetime.utcnow)
    subtotal = db.Column(db.Numeric(12, 2), default=0.00)
    refund_amount = db.Column(db.Numeric(12, 2), default=0.00)
    exchange_amount = db.Column(db.Numeric(12, 2), default=0.00)
    balance_due = db.Column(db.Numeric(12, 2), default=0.00)
    reason = db.Column(db.Text)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', 'completed'), default='pending')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))

    items = db.relationship('ReturnItem', backref='return_order', lazy='dynamic', cascade='all, delete-orphan')
    exchanges = db.relationship('Exchange', backref='return_order', lazy='dynamic', cascade='all, delete-orphan')
    sale = db.relationship('Sale', backref='returns')

    TYPE_LABELS = {
        'full_return': 'Full Return',
        'partial_return': 'Partial Return',
        'exchange': 'Exchange',
        'defective': 'Defective Product',
        'wrong_size': 'Wrong Size',
        'wrong_color': 'Wrong Color',
    }

    def type_label(self):
        return self.TYPE_LABELS.get(self.return_type, self.return_type)

    def status_badge(self):
        colors = {'pending': 'warning', 'approved': 'info', 'rejected': 'danger', 'completed': 'success'}
        return colors.get(self.status, 'secondary')

    def __repr__(self):
        return f'<Return {self.return_number}>'


class ReturnItem(db.Model):
    __tablename__ = 'return_items'
    id = db.Column(db.Integer, primary_key=True)
    return_id = db.Column(db.Integer, db.ForeignKey('returns.id', ondelete='CASCADE'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    refund_amount = db.Column(db.Numeric(10, 2), nullable=False)

    product = db.relationship('Product', backref='return_items')


class Exchange(db.Model):
    __tablename__ = 'exchanges'
    id = db.Column(db.Integer, primary_key=True)
    return_id = db.Column(db.Integer, db.ForeignKey('returns.id', ondelete='CASCADE'), nullable=False)
    original_product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='SET NULL'))
    replacement_product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='SET NULL'))
    original_qty = db.Column(db.Integer, default=1)
    replacement_qty = db.Column(db.Integer, default=1)
    original_price = db.Column(db.Numeric(10, 2), default=0.00)
    replacement_price = db.Column(db.Numeric(10, 2), default=0.00)
    price_difference = db.Column(db.Numeric(10, 2), default=0.00)
