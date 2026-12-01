from flask import Blueprint, render_template, redirect, url_for, session, request

from app.extensions import db
from app.models import Item, StockTransaction

stock_bp = Blueprint("stock", __name__)


@stock_bp.route("/", methods=["GET", "POST"])
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    error = None
    items = Item.query.order_by(Item.item_name.asc()).all()

    if request.method == "POST":
        try:
            item_id = int(request.form.get("item_id", ""))
            quantity = float(request.form.get("quantity_received", ""))
            supplier = request.form.get("supplier", "").strip()
            notes = request.form.get("notes", "").strip()

            item = db.session.get(Item, item_id)

            if item is None:
                error = "Please select a valid item."
            elif quantity <= 0:
                error = "Quantity received must be greater than zero."
            else:
                transaction = StockTransaction(
                    item_id=item.item_id,
                    quantity_received=quantity,
                    supplier=supplier or None,
                    notes=notes or None,
                    recorded_by=session["user_id"],
                )
                item.current_stock += quantity
                db.session.add(transaction)
                db.session.commit()
                return redirect(url_for("stock.index"))

        except (ValueError, TypeError):
            error = "Please enter a valid item and quantity."

    transactions = StockTransaction.query.order_by(
        StockTransaction.date_received.desc()
    ).all()

    return render_template(
        "stock.html",
        items=items,
        transactions=transactions,
        error=error,
    )