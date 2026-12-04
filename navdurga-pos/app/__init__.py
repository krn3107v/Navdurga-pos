import os
from flask import Flask
from app.extensions import db, login_manager, csrf
from app.config import config


def create_app(config_name=None):
    """Flask application factory."""
    if config_name is None:
        config_name = os.getenv('FLASK_CONFIG', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please login to access this page.'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.products import products_bp
    from app.routes.categories import categories_bp
    from app.routes.suppliers import suppliers_bp
    from app.routes.customers import customers_bp
    from app.routes.purchases import purchases_bp
    from app.routes.inventory import inventory_bp
    from app.routes.pos import pos_bp
    from app.routes.returns import returns_bp
    from app.routes.reports import reports_bp
    from app.routes.users import users_bp
    from app.routes.settings import settings_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/')
    app.register_blueprint(products_bp, url_prefix='/products')
    app.register_blueprint(categories_bp, url_prefix='/categories')
    app.register_blueprint(suppliers_bp, url_prefix='/suppliers')
    app.register_blueprint(customers_bp, url_prefix='/customers')
    app.register_blueprint(purchases_bp, url_prefix='/purchases')
    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(pos_bp, url_prefix='/pos')
    app.register_blueprint(returns_bp, url_prefix='/returns')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(users_bp, url_prefix='/users')
    app.register_blueprint(settings_bp, url_prefix='/settings')

    # Create upload directories
    _create_directories(app)

    # Register context processors
    @app.context_processor
    def inject_globals():
        from app.models.settings import Setting
        from app.models.product import Product
        from datetime import date
        try:
            shop_settings = Setting.get_all_as_dict()
            low_stock_count = Product.query.filter(
                Product.stock_quantity <= Product.minimum_stock,
                Product.is_active == True
            ).count()
            out_of_stock_count = Product.query.filter(
                Product.stock_quantity == 0,
                Product.is_active == True
            ).count()
        except Exception:
            shop_settings = {}
            low_stock_count = 0
            out_of_stock_count = 0
        return dict(
            shop_settings=shop_settings,
            low_stock_count=low_stock_count,
            out_of_stock_count=out_of_stock_count,
            today=date.today()
        )

    return app


def _create_directories(app):
    """Create required upload/static directories."""
    dirs = [
        os.path.join(app.root_path, 'static', 'uploads', 'products'),
        os.path.join(app.root_path, 'static', 'uploads', 'logos'),
        os.path.join(app.root_path, 'static', 'uploads', 'avatars'),
        'backups',
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
