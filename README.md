# 🛍️ Mini-Market

A small online clothing store built with **Flask**, **SQLite** and plain **HTML, CSS and JavaScript**.
Customers can browse brands, add items to a cart and place an order. The server checks the order and saves it in a database.

I built this as my second self-learning project, to understand how a web page talks to an API and how an API talks to a database.

> 📌 This is a practice project, not a real shop. There are no payments.

<!-- After you add a screenshot named screenshot.png to this folder, delete this line and the closing line below, so the image shows.
![Mini-Market screenshot](screenshot.png)
-->

---

## ✨ Features

- Product list loaded from the database through an API (`GET /menu`)
- Cart with quantities and a live total
- Place an order through the API (`POST /orders`)
- Server-side checks: missing data, unavailable items and quantities below 1 are rejected with a clear error message
- Orders and their items are saved permanently in SQLite, so they survive a server restart
- Database queries use `?` placeholders, so customer input is never joined into SQL text

## 🧰 Built with

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)

## 🔌 API

| Method | Route | What it does |
|---|---|---|
| GET | `/` | Shows the store page |
| GET | `/menu` | Returns the list of products as JSON |
| POST | `/orders` | Checks and saves a new order |

**Example request** to `POST /orders`:

```json
{
  "cart_number": 1,
  "items": [
    { "menu_item_id": 1, "quantity": 2 }
  ]
}
```

**Example response** (`201 Created`):

```json
{
  "id": 1,
  "cart_number": 1,
  "status": "pending",
  "items": [
    { "brand": "Gucci", "quantity": 2, "unit_price": 220.99 }
  ],
  "total": 441.98
}
```

**Example error** (`400 Bad Request`):

```json
{ "error": "Item not available" }
```

## 🗄️ Database

The database has three tables:

| Table | Stores |
|---|---|
| `products` | id, brand, category, price, is_available |
| `orders` | id, cart_number, status, total, created_at |
| `order_items` | id, order_id, brand, quantity, unit_price |

One order can have many items, so each row in `order_items` points to its order with `order_id`.

## 📁 Project structure

```
Mini-Market/
├── app.py            # Flask app and API routes
├── setup_db.py       # Creates store.db and adds starting products (run once)
├── templates/
│   └── index.html    # The store page
└── static/
    ├── style.css     # Styling
    └── script.js     # Loads products, handles the cart, sends orders
```

## 🚀 Run it on your computer

You need Python 3 installed.

```bash
# 1. Download the project
git clone https://github.com/sunarsisir032-lab/Mini-Market.git
cd Mini-Market

# 2. Create and activate a virtual environment (Windows PowerShell)
python -m venv venv
.\venv\Scripts\activate

# 3. Install Flask
pip install flask

# 4. Create the database (only once)
python setup_db.py

# 5. Start the app
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## 📚 What I learned

- How an API works: routes, GET and POST, JSON and status codes (200, 201, 400)
- Connecting a front end to a back end with `fetch()` in JavaScript
- Checking user input on the server before saving anything
- Designing database tables and linking them (`orders` and `order_items`)
- Using SQLite from Python safely, with placeholders
- Reading error messages and tracing bugs step by step

## 🔮 Planned improvements

- [ ] A route to view all saved orders
- [ ] Search products by brand
- [ ] Remove items from the cart
- [ ] User accounts and login
- [ ] Deploy the project online

## 👤 About me

I'm a self-taught beginner from Nepal. I started with HTML and CSS, then JavaScript, then Python, learning from YouTube and by building projects in my free time. I also use AI as a tutor to explain code and help me debug, and I'm working to understand every line I use.

Built by [@sunarsisir032-lab](https://github.com/sunarsisir032-lab). Feedback and suggestions are welcome!
