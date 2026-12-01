from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session,
    request,
    make_response,
    flash,
)
from sqlalchemy import or_
import csv
from io import StringIO

from app.extensions import db
from app.models import Item, StockTransaction, WasteRecord

items_bp = Blueprint("items", __name__)


@items_bp.route("/", methods=["GET", "POST"])
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    error = None

    # Add a new inventory item
    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        unit = request.form.get("unit", "").strip()

        try:
            current_stock = float(request.form.get("current_stock", 0))
            minimum_stock = float(request.form.get("minimum_stock", 0))
            unit_cost = float(request.form.get("unit_cost", 0))

            if not item_name or not category or not unit:
                error = "Please fill in the item name, category, and unit."
            elif min(current_stock, minimum_stock, unit_cost) < 0:
                error = "Stock values and unit cost cannot be negative."
            else:
                item = Item(
                    item_name=item_name,
                    category=category,
                    unit=unit,
                    current_stock=current_stock,
                    minimum_stock=minimum_stock,
                    unit_cost=unit_cost,
                )

                db.session.add(item)
                db.session.commit()

                return redirect(url_for("items.index"))

        except ValueError:
            error = "Please enter valid numbers for stock and unit cost."

    # Search and low-stock filtering
    search_query = request.args.get("q", "").strip()
    low_stock_only = request.args.get("low_stock") == "1"

    items_query = Item.query

    if search_query:
        items_query = items_query.filter(
            or_(
                Item.item_name.ilike(f"%{search_query}%"),
                Item.category.ilike(f"%{search_query}%"),
            )
        )

    if low_stock_only:
        items_query = items_query.filter(
            Item.current_stock <= Item.minimum_stock
        )

    items = items_query.order_by(Item.item_name.asc()).all()

    return render_template(
        "items.html",
        items=items,
        error=error,
        search_query=search_query,
        low_stock_only=low_stock_only,
    )


@items_bp.route("/export")
def export_items():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    items = Item.query.order_by(Item.item_name.asc()).all()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Item",
        "Category",
        "Unit",
        "Current Stock",
        "Minimum Stock",
        "Unit Cost",
    ])

    for item in items:
        writer.writerow([
            item.item_name,
            item.category,
            item.unit,
            item.current_stock,
            item.minimum_stock,
            item.unit_cost,
        ])

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = (
        "attachment; filename=inventory_items.csv"
    )
    response.headers["Content-Type"] = "text/csv; charset=utf-8"

    return response


@items_bp.route("/<int:item_id>/edit", methods=["GET", "POST"])
def edit(item_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    item = db.session.get(Item, item_id)

    if item is None:
        return redirect(url_for("items.index"))

    error = None

    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        category = request.form.get("category", "").strip()
        unit = request.form.get("unit", "").strip()

        try:
            minimum_stock = float(request.form.get("minimum_stock", ""))
            unit_cost = float(request.form.get("unit_cost", ""))

            if not item_name or not category or not unit:
                error = "Item name, category, and unit are required."
            elif minimum_stock < 0 or unit_cost < 0:
                error = "Minimum stock and unit cost cannot be negative."
            else:
                item.item_name = item_name
                item.category = category
                item.unit = unit
                item.minimum_stock = minimum_stock
                item.unit_cost = unit_cost

                db.session.commit()

                return redirect(url_for("items.index"))

        except ValueError:
            error = "Enter valid numbers for minimum stock and unit cost."

    return render_template(
        "edit_item.html",
        item=item,
        error=error,
    )

@items_bp.route("/<int:item_id>/history")
def history(item_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    item = db.session.get(Item, item_id)

    if item is None:
        flash("Item not found.", "error")
        return redirect(url_for("items.index"))

    transactions = StockTransaction.query.filter_by(
        item_id=item_id
    ).order_by(StockTransaction.date_received.desc()).all()

    waste_records = WasteRecord.query.filter_by(
        item_id=item_id
    ).order_by(WasteRecord.waste_date.desc()).all()

    return render_template(
        "item_history.html",
        item=item,
        transactions=transactions,
        waste_records=waste_records,
    )
@items_bp.route("/<int:item_id>/delete", methods=["POST"])
def delete(item_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    item = db.session.get(Item, item_id)

    if item is None:
        flash("Item not found.", "error")
        return redirect(url_for("items.index"))

    # Keep items that have stock or waste history
    if item.stock_transactions or item.waste_records:
        flash(
            "This item cannot be deleted because it has stock or waste history.",
            "error",
        )
        return redirect(url_for("items.index"))

    db.session.delete(item)
    db.session.commit()

    flash("Item deleted successfully.", "success")
    return redirect(url_for("items.index"))