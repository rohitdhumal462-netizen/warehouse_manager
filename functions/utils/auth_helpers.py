import functools
from flask import request, jsonify, g
from firebase_admin import auth
from services.firebase_service import get_db

def require_auth(f):
    """
    Decorator to verify token in Authorization header (Firebase JWT or Sandbox Username).
    """
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Unauthorized: Missing or invalid token format"}), 401
        
        token = auth_header.split("Bearer ")[1]
        db = get_db()
        
        # Determine authentication mode: Firebase JWTs always contain three dot-separated parts
        if len(token.split(".")) == 3:
            try:
                decoded_token = auth.verify_id_token(token)
                g.uid = decoded_token.get("uid")
                g.email = decoded_token.get("email")
            except Exception as e:
                return jsonify({"error": f"Unauthorized: {str(e)}"}), 401
        else:
            # Emulated Sandbox authentication using username
            user_query = db.collection("users").where("username", "==", token).limit(1).get()
            if not user_query:
                return jsonify({"error": "Unauthorized: Sandbox user handle not registered"}), 401
            
            user_doc = user_query[0]
            g.uid = user_doc.id
            g.email = user_doc.to_dict().get("email")
            
        return f(*args, **kwargs)
    return decorated_function
