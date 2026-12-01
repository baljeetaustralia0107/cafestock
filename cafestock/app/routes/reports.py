from flask import Blueprint, render_template, redirect, url_for, session

from app.models import Item, WasteRecord

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    items = Item.query.order_by(Item.item_name.asc()).all()
    waste_records = WasteRecord.query.order_by(
        WasteRecord.waste_date.desc()
    ).all()

    inventory_value = sum(
        item.current_stock * item.unit_cost for item in items
    )
    total_waste_cost = sum(
        record.waste_cost for record in waste_records
    )

    return render_template(
        "reports.html",
        items=items,
        waste_records=waste_records,
        inventory_value=inventory_value,
        total_waste_cost=total_waste_cost,
    )