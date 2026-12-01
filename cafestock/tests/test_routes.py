from app.models import Item
from app.extensions import db

def test_create_item(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    response = client.post(
        "/items/",
        data={
            "item_name": "Test Coffee",
            "category": "Beverage",
            "unit": "kg",
            "current_stock": "5",
            "minimum_stock": "2",
            "unit_cost": "12.50",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/items/")

    with app.app_context():
        item = Item.query.filter_by(item_name="Test Coffee").first()
        assert item is not None
        assert item.current_stock == 5
        assert item.unit_cost == 12.50
def test_create_item_rejects_negative_stock(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    response = client.post(
        "/items/",
        data={
            "item_name": "Invalid Item",
            "category": "Test",
            "unit": "kg",
            "current_stock": "-3",
            "minimum_stock": "1",
            "unit_cost": "2.50",
        },
    )

    assert response.status_code == 200
    assert b"Stock values and unit cost cannot be negative." in response.data

    with app.app_context():
        assert Item.query.filter_by(item_name="Invalid Item").first() is None
def test_home_redirects_to_login(client):
    response = client.get("/")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_login_page_loads(client):
    response = client.get("/login")

    assert response.status_code == 200
def test_items_page_redirects_when_logged_out(client):
    response = client.get("/items/")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

def test_stock_page_redirects_when_logged_out(client):
    response = client.get("/stock/")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]

def test_low_stock_filter(client):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Low Stock Coffee",
            "category": "Beverage",
            "unit": "kg",
            "current_stock": "1",
            "minimum_stock": "5",
            "unit_cost": "10",
        },
    )

    client.post(
        "/items/",
        data={
            "item_name": "Well Stocked Tea",
            "category": "Beverage",
            "unit": "kg",
            "current_stock": "20",
            "minimum_stock": "5",
            "unit_cost": "8",
        },
    )

    response = client.get("/items/?low_stock=1")

    assert response.status_code == 200
    assert b"Low Stock Coffee" in response.data
    assert b"Well Stocked Tea" not in response.data


def test_export_items_csv(client):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Export Coffee",
            "category": "Beverage",
            "unit": "kg",
            "current_stock": "4",
            "minimum_stock": "2",
            "unit_cost": "9.50",
        },
    )

    response = client.get("/items/export")

    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("text/csv")
    assert "attachment; filename=inventory_items.csv" in response.headers["Content-Disposition"]
    assert b"Export Coffee" in response.data
    assert b"Current Stock" in response.data

def test_edit_item(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Coffee to Edit",
            "category": "Beverage",
            "unit": "kg",
            "current_stock": "5",
            "minimum_stock": "2",
            "unit_cost": "10",
        },
    )

    with app.app_context():
        item = Item.query.filter_by(item_name="Coffee to Edit").first()
        item_id = item.item_id

    response = client.post(
        f"/items/{item_id}/edit",
        data={
            "item_name": "Updated Coffee",
            "category": "Hot Beverage",
            "unit": "kg",
            "minimum_stock": "3",
            "unit_cost": "12.50",
        },
    )

    assert response.status_code == 302

    with app.app_context():
        item = Item.query.get(item_id)
        assert item.item_name == "Updated Coffee"
        assert item.category == "Hot Beverage"
        assert item.minimum_stock == 3
        assert item.unit_cost == 12.50
def test_delete_item_without_history(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Item to Delete",
            "category": "Test",
            "unit": "pcs",
            "current_stock": "0",
            "minimum_stock": "0",
            "unit_cost": "1",
        },
    )

    with app.app_context():
        item = Item.query.filter_by(item_name="Item to Delete").first()
        item_id = item.item_id

    response = client.post(f"/items/{item_id}/delete")

    assert response.status_code == 302

    with app.app_context():
        assert db.session.get(Item, item_id) is None


def test_delete_item_with_stock_history_is_blocked(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Item With History",
            "category": "Test",
            "unit": "pcs",
            "current_stock": "0",
            "minimum_stock": "0",
            "unit_cost": "1",
        },
    )

    with app.app_context():
        item = Item.query.filter_by(item_name="Item With History").first()
        item_id = item.item_id

    stock_response = client.post(
        "/stock/",
        data={
            "item_id": str(item_id),
            "quantity_received": "5",
            "supplier": "Test Supplier",
            "notes": "Test stock receipt",
        },
    )
    assert stock_response.status_code == 302

    delete_response = client.post(f"/items/{item_id}/delete")
    assert delete_response.status_code == 302

    with app.app_context():
        assert db.session.get(Item, item_id) is not None


def test_delete_item_with_waste_history_is_blocked(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Item With Waste History",
            "category": "Test",
            "unit": "pcs",
            "current_stock": "5",
            "minimum_stock": "0",
            "unit_cost": "2",
        },
    )

    with app.app_context():
        item = Item.query.filter_by(
            item_name="Item With Waste History"
        ).first()
        item_id = item.item_id

    waste_response = client.post(
        "/waste/",
        data={
            "item_id": str(item_id),
            "quantity_wasted": "1",
            "waste_reason": "Damaged",
            "notes": "Test waste record",
        },
    )
    assert waste_response.status_code == 302

    delete_response = client.post(f"/items/{item_id}/delete")
    assert delete_response.status_code == 302

    with app.app_context():
        assert db.session.get(Item, item_id) is not None



    
def test_item_search_matches_name_or_category(client):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "Espresso Beans",
            "category": "Coffee",
            "unit": "kg",
            "current_stock": "5",
            "minimum_stock": "1",
            "unit_cost": "20",
        },
    )

    client.post(
        "/items/",
        data={
            "item_name": "Green Tea",
            "category": "Tea",
            "unit": "kg",
            "current_stock": "5",
            "minimum_stock": "1",
            "unit_cost": "15",
        },
    )

    response = client.get("/items/?q=Coffee")

    assert response.status_code == 200
    assert b"Espresso Beans" in response.data
    assert b"Green Tea" not in response.data


def test_item_history_page(client, app):
    with client.session_transaction() as session:
        session["user_id"] = 1

    client.post(
        "/items/",
        data={
            "item_name": "History Coffee",
            "category": "Beverage",
            "unit": "kg",
            "current_stock": "0",
            "minimum_stock": "1",
            "unit_cost": "10",
        },
    )

    with app.app_context():
        item = Item.query.filter_by(item_name="History Coffee").first()
        item_id = item.item_id

    client.post(
        "/stock/",
        data={
            "item_id": str(item_id),
            "quantity_received": "4",
            "supplier": "Test Supplier",
            "notes": "History test receipt",
        },
    )

    response = client.get(f"/items/{item_id}/history")

    assert response.status_code == 200
    assert b"History Coffee" in response.data
    assert b"History test receipt" in response.data