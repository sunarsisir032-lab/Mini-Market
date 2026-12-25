import sqlite3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


def get_db():
    connection = sqlite3.connect("store.db")
    connection.row_factory = sqlite3.Row
    return connection


def is_whole_number(value):
    # True only for real whole numbers (not text, and not True/False)
    return isinstance(value, int) and not isinstance(value, bool)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/menu")
def get_menu():
    connection = get_db()
    rows = connection.execute("SELECT * FROM products").fetchall()
    connection.close()
    return jsonify([dict(row) for row in rows])


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)

    # 1. The request must be a JSON object with cart_number and items
    if not isinstance(data, dict) or "cart_number" not in data or not data.get("items"):
        return jsonify({"error": "cart_number and items are required"}), 400

    # 2. cart_number must be a whole number, at least 1
    cart_number = data["cart_number"]
    if not is_whole_number(cart_number) or cart_number < 1:
        return jsonify({"error": "cart_number must be a whole number of at least 1"}), 400

    # 3. items must be a list
    if not isinstance(data["items"], list):
        return jsonify({"error": "items must be a list"}), 400

    # 4. Check every item BEFORE opening the database
    for entry in data["items"]:
        if not isinstance(entry, dict):
            return jsonify({"error": "each item must be an object"}), 400

        menu_item_id = entry.get("menu_item_id")
        if not is_whole_number(menu_item_id) or menu_item_id < 1:
            return jsonify({"error": "menu_item_id must be a whole number of at least 1"}), 400

        quantity = entry.get("quantity")
        if not is_whole_number(quantity) or quantity < 1 or quantity > 100:
            return jsonify({"error": "quantity must be a whole number from 1 to 100"}), 400

    # The data is clean, so now it is safe to use the database
    connection = get_db()
    order_items = []
    total = 0

    for entry in data["items"]:
        # Find the product in the database (None if not found)
        item = connection.execute(
            "SELECT * FROM products WHERE id = ?", (entry["menu_item_id"],)
        ).fetchone()

        if item is None or not item["is_available"]:
            connection.close()
            return jsonify({"error": "Item not available"}), 400

        order_items.append({
            "brand": item["brand"],
            "quantity": entry["quantity"],
            "unit_price": item["price"],
        })
        total += item["price"] * entry["quantity"]

    total = round(total, 2)

    # Save the order
    cursor = connection.execute(
        "INSERT INTO orders (cart_number, status, total) VALUES (?, ?, ?)",
        (cart_number, "pending", total),
    )
    order_id = cursor.lastrowid

    # Save each receipt line
    for line in order_items:
        connection.execute(
            "INSERT INTO order_items (order_id, brand, quantity, unit_price) VALUES (?, ?, ?, ?)",
            (order_id, line["brand"], line["quantity"], line["unit_price"]),
        )

    # These run once, after ALL lines are saved
    connection.commit()
    connection.close()

    return jsonify({
        "id": order_id,
        "cart_number": cart_number,
        "status": "pending",
        "items": order_items,
        "total": total,
    }), 201


if __name__ == "__main__":
    app.run(debug=False)