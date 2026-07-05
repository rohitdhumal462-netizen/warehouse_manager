from flask import Blueprint, request, jsonify
from services.firebase_service import get_db

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/auth/register", methods=["POST"])
def auth_register():
    db = get_db()
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    name = data.get("name")
    username = data.get("username")
    
    if not email or not password or not name or not username:
        return jsonify({"error": "email, password, name, and username are required"}), 400
        
    # Check for conflicts
    existing_email = db.collection("users").where("email", "==", email).limit(1).get()
    if existing_email:
        return jsonify({"error": "Conflict: Email already registered"}), 409
        
    existing_username = db.collection("users").where("username", "==", username).limit(1).get()
    if existing_username:
        return jsonify({"error": "Conflict: Username already taken"}), 409
        
    uid = f"{username}-uid"
    
    user_data = {
        "uid": uid,
        "email": email,
        "password": password,
        "displayName": name,
        "username": username,
        "bio": "",
        "photoURL": ""
    }
    db.collection("users").document(uid).set(user_data)
    
    # Initialize empty portfolio to prevent 404/not found errors on new accounts
    portfolio_data = {
        "userId": uid,
        "ownerId": uid,
        "username": username,
        "theme": "light",
        "sectionsOrder": [],
        "tagline": "",
        "skills": "",
        "cvUrl": ""
    }
    db.collection("portfolios").document(uid).set(portfolio_data)
    
    return jsonify({
        "message": "Successfully registered account and initialized portfolio",
        "user": {
            "uid": uid,
            "email": email,
            "name": name,
            "username": username
        }
    }), 200


@auth_bp.route("/api/auth/login", methods=["POST"])
def auth_login():
    db = get_db()
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    
    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400
        
    user_query = db.collection("users").where("email", "==", email).limit(1).get()
    if not user_query:
        return jsonify({"error": "Invalid email or password"}), 401
        
    user_doc = user_query[0]
    user_data = user_doc.to_dict()
    
    if user_data.get("password") != password:
        return jsonify({"error": "Invalid email or password"}), 401
        
    return jsonify({
        "message": "Authenticated successfully",
        "user": {
            "uid": user_doc.id,
            "email": user_data.get("email"),
            "name": user_data.get("displayName"),
            "username": user_data.get("username")
        }
    }), 200


@auth_bp.route("/api/auth/users", methods=["GET"])
def list_registered_users():
    db = get_db()
    users_ref = db.collection("users").stream()
    users_list = []
    for doc in users_ref:
        data = doc.to_dict()
        users_list.append({
            "uid": doc.id,
            "email": data.get("email"),
            "name": data.get("displayName"),
            "username": data.get("username")
        })
    return jsonify(users_list), 200
