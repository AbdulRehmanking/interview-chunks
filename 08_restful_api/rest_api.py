"""
CHUNK 08 — RESTful API Best Practices
=======================================
Covers:
- Proper REST conventions (GET, POST, PUT, PATCH, DELETE)
- Pagination
- Filtering & sorting
- Request validation
- Proper HTTP status codes
- Error handling
- API versioning
- Response formatting
"""

from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, jwt_required, create_access_token
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
import uuid

load_dotenv()
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "secret")
jwt = JWTManager(app)


# ── Fake Database ─────────────────────────────────────────────
products_db = {
    "1": {"id": "1", "name": "Laptop",     "price": 999.99,  "category": "electronics", "stock": 50},
    "2": {"id": "2", "name": "Phone",      "price": 599.99,  "category": "electronics", "stock": 100},
    "3": {"id": "3", "name": "Desk",       "price": 299.99,  "category": "furniture",   "stock": 20},
    "4": {"id": "4", "name": "Headphones", "price": 149.99,  "category": "electronics", "stock": 75},
}


# ── Response Helpers ──────────────────────────────────────────
def success_response(data, message="Success", status=200, meta=None):
    response = {"status": "success", "message": message, "data": data}
    if meta:
        response["meta"] = meta
    return jsonify(response), status

def error_response(message, status=400, errors=None):
    response = {"status": "error", "message": message}
    if errors:
        response["errors"] = errors
    return jsonify(response), status


# ── Input Validation ──────────────────────────────────────────
def validate_product(data: dict) -> list[str]:
    errors = []
    if not data.get("name"):         errors.append("name is required")
    if not data.get("price"):        errors.append("price is required")
    elif not isinstance(data["price"], (int, float)) or data["price"] <= 0:
                                     errors.append("price must be a positive number")
    if not data.get("category"):     errors.append("category is required")
    return errors


# ── Auth ──────────────────────────────────────────────────────
@app.route("/api/v1/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    if data and data.get("username") == "admin" and data.get("password") == "admin123":
        token = create_access_token(identity=data["username"],
                                    expires_delta=timedelta(hours=1))
        return success_response({"access_token": token}, "Login successful")
    return error_response("Invalid credentials", 401)


# ── PRODUCTS CRUD ─────────────────────────────────────────────

# GET all products (with pagination, filtering, sorting)
@app.route("/api/v1/products", methods=["GET"])
def get_products():
    # Filtering
    category = request.args.get("category")
    min_price = request.args.get("min_price", type=float)
    max_price = request.args.get("max_price", type=float)

    # Sorting
    sort_by  = request.args.get("sort_by", "name")        # name, price
    order    = request.args.get("order", "asc")            # asc, desc

    # Pagination
    page     = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    per_page = min(per_page, 100)                          # max 100 per page

    products = list(products_db.values())

    # Apply filters
    if category:
        products = [p for p in products if p["category"] == category]
    if min_price is not None:
        products = [p for p in products if p["price"] >= min_price]
    if max_price is not None:
        products = [p for p in products if p["price"] <= max_price]

    # Apply sorting
    reverse  = order == "desc"
    if sort_by in ["name", "price", "stock"]:
        products = sorted(products, key=lambda x: x[sort_by], reverse=reverse)

    # Paginate
    total    = len(products)
    start    = (page - 1) * per_page
    end      = start + per_page
    paginated = products[start:end]

    return success_response(paginated, meta={
        "total": total, "page": page,
        "per_page": per_page, "pages": (total + per_page - 1) // per_page
    })


# GET single product
@app.route("/api/v1/products/<product_id>", methods=["GET"])
def get_product(product_id):
    product = products_db.get(product_id)
    if not product:
        return error_response(f"Product {product_id} not found", 404)
    return success_response(product)


# POST create product
@app.route("/api/v1/products", methods=["POST"])
@jwt_required()
def create_product():
    data   = request.get_json()
    if not data:
        return error_response("Request body required", 400)

    errors = validate_product(data)
    if errors:
        return error_response("Validation failed", 422, errors)

    product_id = str(uuid.uuid4())[:8]
    product    = {
        "id":         product_id,
        "name":       data["name"],
        "price":      data["price"],
        "category":   data["category"],
        "stock":      data.get("stock", 0),
        "created_at": datetime.now().isoformat()
    }
    products_db[product_id] = product
    return success_response(product, "Product created", 201)


# PUT full update
@app.route("/api/v1/products/<product_id>", methods=["PUT"])
@jwt_required()
def update_product(product_id):
    if product_id not in products_db:
        return error_response("Product not found", 404)
    data   = request.get_json()
    errors = validate_product(data)
    if errors:
        return error_response("Validation failed", 422, errors)
    products_db[product_id].update({
        "name": data["name"], "price": data["price"],
        "category": data["category"], "stock": data.get("stock", 0),
        "updated_at": datetime.now().isoformat()
    })
    return success_response(products_db[product_id], "Product updated")


# PATCH partial update
@app.route("/api/v1/products/<product_id>", methods=["PATCH"])
@jwt_required()
def patch_product(product_id):
    if product_id not in products_db:
        return error_response("Product not found", 404)
    data = request.get_json()
    allowed = {"name", "price", "category", "stock"}
    for key, value in data.items():
        if key in allowed:
            products_db[product_id][key] = value
    products_db[product_id]["updated_at"] = datetime.now().isoformat()
    return success_response(products_db[product_id], "Product patched")


# DELETE
@app.route("/api/v1/products/<product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id):
    if product_id not in products_db:
        return error_response("Product not found", 404)
    del products_db[product_id]
    return success_response(None, "Product deleted", 204)


# ── Health Check ──────────────────────────────────────────────
@app.route("/api/v1/health", methods=["GET"])
def health():
    return success_response({"status": "healthy", "timestamp": datetime.now().isoformat()})


if __name__ == "__main__":
    app.run(debug=True, port=5002)
