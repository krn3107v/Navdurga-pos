from app.extensions import db
from datetime import datetime


class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    sku = db.Column(db.String(100), unique=True)
    barcode = db.Column(db.String(100))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id', ondelete='SET NULL'))
    brand = db.Column(db.String(100))
    fabric = db.Column(db.String(100))
    size = db.Column(db.String(50))
    color = db.Column(db.String(50))
    purchase_price = db.Column(db.Numeric(10, 2), default=0.00)
    selling_price = db.Column(db.Numeric(10, 2), default=0.00)
    gst_percent = db.Column(db.Numeric(5, 2), default=0.00)
    stock_quantity = db.Column(db.Integer, default=0)
    minimum_stock = db.Column(db.Integer, default=5)
    rack_number = db.Column(db.String(50))
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id', ondelete='SET NULL'))
    image = db.Column(db.String(255))
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def is_low_stock(self):
        return 0 < self.stock_quantity <= self.minimum_stock

    def is_out_of_stock(self):
        return self.stock_quantity == 0

    def profit(self):
        return float(self.selling_price) - float(self.purchase_price)

    def profit_percent(self):
        if float(self.purchase_price) > 0:
            return round((self.profit() / float(self.purchase_price)) * 100, 2)
        return 0

    def stock_status(self):
        if self.stock_quantity == 0:
            return ('Out of Stock', 'danger')
        elif self.stock_quantity <= self.minimum_stock:
            return ('Low Stock', 'warning')
        return ('In Stock', 'success')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'sku': self.sku,
            'barcode': self.barcode,
            'category': self.category.name if self.category else '',
            'selling_price': float(self.selling_price),
            'purchase_price': float(self.purchase_price),
            'gst_percent': float(self.gst_percent),
            'stock_quantity': self.stock_quantity,
            'image': self.image or '',
            'size': self.size or '',
            'color': self.color or '',
            'fabric': self.fabric or '',
        }

    def __repr__(self):
        return f'<Product {self.name}>'
