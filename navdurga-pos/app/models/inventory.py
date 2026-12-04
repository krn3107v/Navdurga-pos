from app.extensions import db
from datetime import datetime


class Inventory(db.Model):
    __tablename__ = 'inventory'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False)
    transaction_type = db.Column(
        db.Enum('stock_in', 'stock_out', 'adjustment', 'damaged', 'sale', 'purchase', 'return'),
        nullable=False
    )
    quantity = db.Column(db.Integer, nullable=False)
    reference_type = db.Column(db.String(50))
    reference_id = db.Column(db.Integer)
    notes = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    product = db.relationship('Product', backref='inventory_logs')
    user = db.relationship('User', backref='inventory_actions')

    TYPE_BADGES = {
        'stock_in': ('Stock In', 'success'),
        'stock_out': ('Stock Out', 'danger'),
        'adjustment': ('Adjustment', 'info'),
        'damaged': ('Damaged', 'warning'),
        'sale': ('Sale', 'primary'),
        'purchase': ('Purchase', 'success'),
        'return': ('Return', 'secondary'),
    }

    def get_type_badge(self):
        return self.TYPE_BADGES.get(self.transaction_type, (self.transaction_type, 'secondary'))

    def __repr__(self):
        return f'<Inventory {self.transaction_type} {self.quantity}>'
