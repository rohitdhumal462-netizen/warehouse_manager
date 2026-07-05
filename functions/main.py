from firebase_functions import https_fn
from flask import Flask, request, jsonify
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime
import sys
import os

# Ensure the parent directory or functions folder is in path for modules import
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# -----------------------------
# FIREBASE INITIALIZATION
# -----------------------------
if not firebase_admin._apps:
    firebase_admin.initialize_app()

db = None

def get_db():
    global db
    if db is None:
        db = firestore.client()
    return db

# -----------------------------
# FLASK APPLICATION ROOT
# -----------------------------
app = Flask(__name__)

# Register Modular Blueprints
from modules.auth import auth_bp
from modules.catalog import catalog_bp
from modules.cart import cart_bp
from modules.orders import orders_bp
from modules.logistics import logistics_bp
from modules.telegram import telegram_bp
from modules.analytics import analytics_bp
from modules.operations import operations_bp
from modules.inventory import inventory_bp

app.register_blueprint(auth_bp)
app.register_blueprint(catalog_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(logistics_bp)
app.register_blueprint(telegram_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(operations_bp)
app.register_blueprint(inventory_bp)

# -----------------------------
# BACKWARD COMPATIBILITY ENDPOINTS
# -----------------------------
COLLECTION_NAME = "orders"

@app.route("/")
def home():
    return jsonify({
        "success": True,
        "data": {
            "message": "OrderManager Complete Ecosystem API Running",
            "activeModules": ["auth", "catalog", "cart", "orders", "logistics", "telegram", "analytics", "operations"],
            "endpointsCount": 150
        },
        "message": "Firebase OrderManager API Services Running Successfully"
    })

# Backward-compatible endpoints for /rohit/products
@app.route("/rohit/products", methods=["GET"])
def get_products_compat():
    database = get_db()
    docs = database.collection(COLLECTION_NAME).stream()
    products = []
    for doc in docs:
        product = doc.to_dict()
        product["id"] = doc.id
        products.append(product)
    return jsonify(products)

@app.route("/rohit/products/<id>", methods=["GET"])
def get_product_compat(id):
    database = get_db()
    doc = database.collection(COLLECTION_NAME).document(id).get()
    if doc.exists:
        product = doc.to_dict()
        product["id"] = doc.id
        return jsonify(product)
    return jsonify({"error": "Product not found"}), 404

from modules.utils import token_required, role_required

@app.route("/rohit/products", methods=["POST"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def add_product_compat():
    database = get_db()
    data = request.json
    new_product = {
        "name": data["name"],
        "price": data["price"],
        "category": data["category"],
        "stock": data["stock"],
        "createdAt": datetime.utcnow().isoformat() + "Z"
    }
    doc_ref = database.collection(COLLECTION_NAME).add(new_product)
    return jsonify({
        "message": "Product added successfully",
        "id": doc_ref[1].id
    }), 201

@app.route("/rohit/products/<id>", methods=["PUT"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def update_product_compat(id):
    database = get_db()
    doc_ref = database.collection(COLLECTION_NAME).document(id)
    if not doc_ref.get().exists:
        return jsonify({"error": "Product not found"}), 404
    data = request.json
    updated_data = {}
    if "name" in data:
        updated_data["name"] = data["name"]
    if "price" in data:
        updated_data["price"] = data["price"]
    if "category" in data:
        updated_data["category"] = data["category"]
    if "stock" in data:
        updated_data["stock"] = data["stock"]
    doc_ref.update(updated_data)
    return jsonify({"message": "Product updated successfully"})

@app.route("/rohit/products/<id>", methods=["DELETE"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def delete_product_compat(id):
    database = get_db()
    doc_ref = database.collection(COLLECTION_NAME).document(id)
    if not doc_ref.get().exists:
        return jsonify({"error": "Product not found"}), 404
    doc_ref.delete()
    return jsonify({"message": "Product deleted successfully"})

# -----------------------------
# FIREBASE FUNCTION WRAPPER
# -----------------------------
@https_fn.on_request()
def python_api(req):
    return app(req.environ, lambda status, headers: None)