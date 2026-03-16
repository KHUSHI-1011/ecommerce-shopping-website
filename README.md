# E-Commerce Shopping Website

A simple full-stack e-commerce demo: browse products, view details, add to cart, and complete a checkout. Built with Flask and MongoDB.

## Project Overview

- **Frontend:** HTML templates and CSS (product grid, product detail, cart, checkout).
- **Backend:** Flask (Python) with routes for listing, product detail, cart, and checkout.
- **Data:** Products stored in MongoDB; cart in Flask session. Optional: orders saved to MongoDB.
- **No auth or payment:** Focus is on product listing, cart, and checkout flow only.

## Tech Stack

- **HTML** – templates (Jinja2)
- **CSS** – basic styling, product grid, responsive layout
- **Python** – Flask
- **MongoDB** – product (and optional order) storage; PyMongo

## Features

- **Product listing** – Homepage shows all products (name, price, image, short description, “View Details”).
- **Product details** – Single product page with image, full description, price, quantity, “Add to Cart”.
- **Shopping cart** – View cart, remove items, see total; cart stored in session.
- **Checkout** – Order summary, form for name / email / address, confirm order (no payment).
- **MongoDB** – Products in `products` collection; optional `orders` collection for confirmed orders.

## Project Structure

```
ecommerce-shopping-website
├── app.py
├── templates
│   ├── base.html
│   ├── index.html
│   ├── product.html
│   ├── cart.html
│   └── checkout.html
├── static
│   ├── css
│   │   └── style.css
│   └── images
├── database
│   └── sample_products.json
├── README.md
├── requirements.txt
└── .gitignore
```

## Database Setup (MongoDB)

1. **Install MongoDB** (e.g. [MongoDB Community](https://www.mongodb.com/docs/manual/installation/)) and start the server (e.g. `mongod` or `sudo systemctl start mongod`).

2. **Connection:** The app uses `mongodb://localhost:27017/` by default. Override with the `MONGO_URI` environment variable if needed.

3. **Sample data:** On first request, if the `products` collection is empty, the app loads `database/sample_products.json` into the `ecommerce` database. No manual import is required if MongoDB is running.

4. **Without MongoDB:** If MongoDB is not running, the app still runs and loads products from `sample_products.json` for display; cart and checkout work using session and form data.

## How to Run Locally

1. **Create a virtual environment (recommended):**
   ```bash
   cd /home/aman/khushi-projects/ecommerce-shopping-website
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app:**
   ```bash
   python app.py
   ```
   Server runs at **http://127.0.0.1:5000**

4. **Use the site:** Open the URL in a browser. Browse products, open a product, add to cart, view cart, remove items, and go to checkout to enter name/email/address and confirm.

## Routes

| Route | Description |
|-------|-------------|
| `GET /` | Product listing (homepage) |
| `GET /product/<id>` | Product detail page |
| `POST /add-to-cart` | Add item (product_id, quantity) |
| `GET /cart` | View cart |
| `POST /remove-item` | Remove item (product_id) |
| `GET /checkout` | Checkout form |
| `POST /checkout` | Confirm order (name, email, address) |

## Product Data (MongoDB / JSON)

Example document fields:

- `product_id` – string
- `name` – string
- `price` – number
- `description` – string
- `image_url` – string (URL)
- `category` – string

Sample data is in `database/sample_products.json` and is auto-loaded into MongoDB when the collection is empty.

## License

For learning and demo use.
