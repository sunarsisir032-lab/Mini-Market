import sqlite3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


def get_db():
    connection = sqlite3.connect("store.db")
    connection.row_factory = sqlite3.Row
    return connection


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
    data = request.get_json()

    # Check that the required data was sent
    if not data or "cart_number" not in data or not data.get("items"):
        return jsonify({"error": "cart_number and items are required"}), 400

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
        if entry["quantity"] < 1:
            connection.close()
            return jsonify({"error": "Quantity must be at least 1"}), 400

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
        (data["cart_number"], "pending", total),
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
        "cart_number": data["cart_number"],
        "status": "pending",
        "items": order_items,
        "total": total,
    }), 201


if __name__ == "__main__":
    app.run(debug=True)