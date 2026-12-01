from flask import Blueprint, render_template, redirect, url_for, session

from app.models import StockTransaction

suppliers_bp = Blueprint("suppliers", __name__)


@suppliers_bp.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    suppliers = (
        StockTransaction.query
        .with_entities(StockTransaction.supplier)
        .filter(StockTransaction.supplier.isnot(None))
        .filter(StockTransaction.supplier != "")
        .distinct()
        .order_by(StockTransaction.supplier.asc())
        .all()
    )

    return render_template(
        "suppliers.html",
        suppliers=[row[0] for row in suppliers],
    )