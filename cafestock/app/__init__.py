from flask import Flask
from app.routes.items import items_bp
from config import Config
from app.extensions import db
from app.routes.stock import stock_bp
from app.routes.waste import waste_bp
from app.routes.reports import reports_bp
from app.routes.suppliers import suppliers_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Load model definitions.
    from app import models  # noqa: F401

    # Register routes.
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(items_bp, url_prefix="/items")
    app.register_blueprint(stock_bp, url_prefix="/stock")
    app.register_blueprint(waste_bp, url_prefix="/waste")
    app.register_blueprint(reports_bp, url_prefix="/reports")
    app.register_blueprint(suppliers_bp, url_prefix="/suppliers")



    @app.route("/")
    def index():
        from flask import redirect, url_for, session

        if "user_id" in session:
            return redirect(url_for("dashboard.index"))
        return redirect(url_for("auth.login"))

    return app