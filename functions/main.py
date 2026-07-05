import sys
import os

# Ensure the functions directory is in the system path for resolve sanity
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from firebase_functions import https_fn
from flask import Flask, request, jsonify
from routes.auth import auth_bp
from routes.portfolio import portfolio_bp
from routes.ai import ai_bp
import firebase_admin

# Initialize Firebase Admin SDK
if not firebase_admin._apps:
    firebase_admin.initialize_app()

app = Flask(__name__)

# Register Modular blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(portfolio_bp)
app.register_blueprint(ai_bp)

# Configure CORS manually to avoid external library versioning issues
@app.after_request
def add_cors_headers(response):
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
    response.headers.add("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS")
    return response

# Universal landing status endpoint
@app.route("/", methods=["GET"])
@app.route("/api/status", methods=["GET"])
def get_status():
    from services.firebase_service import get_db
    try:
        db = get_db()
        portfolios_ref = db.collection("portfolios").get()
        total_portfolios = len(portfolios_ref)
    except Exception:
        total_portfolios = 0
        
    return jsonify({
        "status": "active",
        "service": "User Portfolio Builder Service Backend",
        "version": "1.2.0",
        "stats": {
            "totalPortfoliosCreated": total_portfolios,
            "databaseProvider": "Cloud Firestore",
            "authProvider": "Firebase Authentication"
        },
        "message": "REST API endpoints are healthy and operational."
    }), 200

# Firebase Cloud Functions Entry Point
@https_fn.on_request()
def api(req):
    return app(req.environ, lambda status, headers: None)
