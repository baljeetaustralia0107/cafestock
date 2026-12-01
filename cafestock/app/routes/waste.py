from flask import Blueprint, render_template, redirect, url_for, session, request

from app.extensions import db
from app.models import Item, WasteRecord

waste_bp = Blueprint("waste", __name__)

WASTE_REASONS = ["Expired", "Spoiled", "Spillage", "Damaged", "Other"]


@waste_bp.route("/", methods=["GET", "POST"])
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    error = None
    items = Item.query.order_by(Item.item_name.asc()).all()

    if request.method == "POST":
        try:
            item_id = int(request.form.get("item_id", ""))
            quantity = float(request.form.get("quantity_wasted", ""))
            reason = request.form.get("waste_reason", "")
            notes = request.form.get("notes", "").strip()

            item = db.session.get(Item, item_id)

            if item is None:
                error = "Please select a valid item."
            elif quantity <= 0:
                error = "Quantity wasted must be greater than zero."
            elif quantity > item.current_stock:
                error = "Quantity wasted cannot exceed current stock."
            elif reason not in WASTE_REASONS:
                error = "Please select a valid waste reason."
            else:
                waste_cost = quantity * item.unit_cost

                record = WasteRecord(
                    item_id=item.item_id,
                    quantity_wasted=quantity,
                    waste_reason=reason,
                    waste_cost=waste_cost,
                    notes=notes or None,
                    recorded_by=session["user_id"],
                )

                item.current_stock -= quantity
                db.session.add(record)
                db.session.commit()
                return redirect(url_for("waste.index"))

        except (ValueError, TypeError):
            error = "Please enter a valid item and quantity."

    records = WasteRecord.query.order_by(
        WasteRecord.waste_date.desc()
    ).all()

    return render_template(
        "waste.html",
        items=items,
        records=records,
        reasons=WASTE_REASONS,
        error=error,
    )