from app.extensions import db
from datetime import datetime


class Customer(db.Model):
    __tablename__ = 'customers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    total_purchases = db.Column(db.Numeric(12, 2), default=0.00)
    loyalty_points = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sales = db.relationship('Sale', backref='customer', lazy='dynamic')
    returns = db.relationship('Return', backref='customer', lazy='dynamic')

    def purchase_count(self):
        return self.sales.filter_by(status='completed').count()

    def __repr__(self):
        return f'<Customer {self.name}>'
