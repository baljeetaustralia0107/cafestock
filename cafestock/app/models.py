from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.Text, nullable=False)
    email = db.Column(db.Text, nullable=False, unique=True)
    password_hash = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.Text, server_default=db.text("CURRENT_TIMESTAMP"))

    stock_transactions = db.relationship(
        "StockTransaction", back_populates="user"
    )
    waste_records = db.relationship(
        "WasteRecord", back_populates="user"
    )


class Item(db.Model):
    __tablename__ = "items"

    item_id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.Text, nullable=False)
    category = db.Column(db.Text, nullable=False)
    unit = db.Column(db.Text, nullable=False)
    current_stock = db.Column(db.Float, nullable=False, default=0)
    minimum_stock = db.Column(db.Float, nullable=False, default=0)
    unit_cost = db.Column(db.Float, nullable=False, default=0)
    created_at = db.Column(db.Text, server_default=db.text("CURRENT_TIMESTAMP"))

    stock_transactions = db.relationship(
        "StockTransaction", back_populates="item"
    )
    waste_records = db.relationship(
        "WasteRecord", back_populates="item"
    )


class StockTransaction(db.Model):
    __tablename__ = "stock_transactions"

    transaction_id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(
        db.Integer, db.ForeignKey("items.item_id"), nullable=False
    )
    quantity_received = db.Column(db.Float, nullable=False)
    date_received = db.Column(
        db.Text, nullable=False, server_default=db.text("CURRENT_TIMESTAMP")
    )
    supplier = db.Column(db.Text)
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))

    item = db.relationship("Item", back_populates="stock_transactions")
    user = db.relationship("User", back_populates="stock_transactions")


class WasteRecord(db.Model):
    __tablename__ = "waste_records"

    waste_id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(
        db.Integer, db.ForeignKey("items.item_id"), nullable=False
    )
    quantity_wasted = db.Column(db.Float, nullable=False)
    waste_reason = db.Column(db.Text, nullable=False)
    waste_date = db.Column(
        db.Text, nullable=False, server_default=db.text("CURRENT_TIMESTAMP")
    )
    waste_cost = db.Column(db.Float, nullable=False, default=0)
    notes = db.Column(db.Text)
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.user_id"))

    item = db.relationship("Item", back_populates="waste_records")
    user = db.relationship("User", back_populates="waste_records")