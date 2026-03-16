"""
E-Commerce Shopping Website - Flask backend.
Uses MongoDB for products (and optional orders). Cart stored in Flask session.
"""
import os
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash

client = db = products_col = orders_col = None
try:
    from pymongo import MongoClient
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    client.admin.command("ping")  # force connection; raises if MongoDB not running
    db = client.ecommerce
    products_col = db.products
    orders_col = db.orders  # optional: store orders
except Exception as e:
    print("MongoDB not available, using JSON fallback:", e)
    client = db = products_col = orders_col = None

# Fallback: load products from JSON when MongoDB is not available
def _load_products_from_json():
    path = os.path.join(os.path.dirname(__file__), "database", "sample_products.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return []

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")


def ensure_products():
    """Load sample products from JSON if the collection is empty."""
    if products_col is None:
        return
    if products_col.count_documents({}) == 0:
        path = os.path.join(os.path.dirname(__file__), "database", "sample_products.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            products_col.insert_many(data)
            print("Loaded sample products into MongoDB.")


def get_cart():
    """Return current cart from session (list of {product_id, name, price, quantity})."""
    return session.get("cart", [])


def set_cart(cart):
    session["cart"] = cart


@app.route("/")
def index():
    """Product listing homepage."""
    ensure_products()
    if products_col is not None:
        products = list(products_col.find({}))
    else:
        products = _load_products_from_json()
    return render_template("index.html", products=products)


@app.route("/product/<product_id>")
def product_detail(product_id):
    """Product details page."""
    ensure_products()
    if products_col is not None:
        prod = products_col.find_one({"product_id": product_id})
    else:
        all_p = _load_products_from_json()
        prod = next((p for p in all_p if p.get("product_id") == product_id), None)
    if not prod:
        flash("Product not found.")
        return redirect(url_for("index"))
    return render_template("product.html", product=prod)


@app.route("/add-to-cart", methods=["POST"])
def add_to_cart():
    """Add item to cart (product_id, quantity; name/price from form or DB)."""
    product_id = request.form.get("product_id")
    quantity = int(request.form.get("quantity", 1))
    name = request.form.get("name")
    price = request.form.get("price", type=float)
    if not product_id or quantity < 1:
        return redirect(request.referrer or url_for("index"))
    prod = None
    if products_col:
        prod = products_col.find_one({"product_id": product_id})
    if not prod and name and price is not None:
        prod = {"product_id": product_id, "name": name, "price": price}
    if prod:
        cart = get_cart()
        for item in cart:
            if item["product_id"] == product_id:
                item["quantity"] += quantity
                set_cart(cart)
                flash("Added to cart.")
                return redirect(request.referrer or url_for("index"))
        cart.append({
            "product_id": prod["product_id"],
            "name": prod["name"],
            "price": float(prod["price"]),
            "quantity": quantity,
        })
        set_cart(cart)
        flash("Item added to cart.")
    return redirect(request.referrer or url_for("index"))


@app.route("/remove-item", methods=["POST"])
def remove_item():
    """Remove one product_id from cart."""
    product_id = request.form.get("product_id")
    if not product_id:
        return redirect(url_for("cart"))
    cart = get_cart()
    cart = [x for x in cart if x["product_id"] != product_id]
    set_cart(cart)
    flash("Item removed from cart.")
    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    """View cart contents and total."""
    cart_items = get_cart()
    total = sum(item["price"] * item["quantity"] for item in cart_items)
    return render_template("cart.html", cart=cart_items, total=round(total, 2))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    """Checkout: show form (GET) or confirm order (POST)."""
    cart_items = get_cart()
    total = sum(item["price"] * item["quantity"] for item in cart_items)
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        if not name or not email or not address:
            flash("Please fill in name, email, and address.")
            return render_template("checkout.html", cart=cart_items, total=round(total, 2))
        order = {
            "name": name,
            "email": email,
            "address": address,
            "items": cart_items,
            "total": round(total, 2),
        }
        if orders_col:
            orders_col.insert_one(order)
        set_cart([])
        flash("Order confirmed! Thank you for your purchase.")
        return redirect(url_for("index"))
    return render_template("checkout.html", cart=cart_items, total=round(total, 2))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
