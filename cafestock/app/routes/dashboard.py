from flask import Blueprint, render_template, session, redirect, url_for

from app.models import Item, StockTransaction, WasteRecord

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    low_stock_items = Item.query.filter(
        Item.current_stock <= Item.minimum_stock
    ).order_by(Item.item_name.asc()).all()
    return render_template(
        "dashboard.html",
        item_count=Item.query.count(),
        stock_transaction_count=StockTransaction.query.count(),
        waste_record_count=WasteRecord.query.count(),
        low_stock_items=low_stock_items,
        low_stock_count=Item.query.filter(
            Item.current_stock <= Item.minimum_stock
        ).count(),
    )