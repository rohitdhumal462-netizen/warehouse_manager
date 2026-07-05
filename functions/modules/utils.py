import os
import jwt
import datetime
import hashlib
import hmac
import base64
from functools import wraps
from flask import request, jsonify
import firebase_admin
from firebase_admin import firestore

# -----------------------------
# FIREBASE DATABASE HELPER
# -----------------------------
db = None

def get_db():
    global db
    if db is None:
        try:
            if not firebase_admin._apps:
                firebase_admin.initialize_app()
        except Exception:
            pass
        db = firestore.client()
    return db

# -----------------------------
# PASSWORD SECURITY & HASHING
# -----------------------------
def hash_password(password: str) -> str:
    salt = os.urandom(16)
    pw_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return base64.b64encode(salt + pw_hash).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    try:
        decoded = base64.b64decode(hashed.encode('utf-8'))
        salt = decoded[:16]
        stored_hash = decoded[16:]
        new_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        return hmac.compare_digest(stored_hash, new_hash)
    except Exception:
        return False

# -----------------------------
# JWT TOKEN MANAGEMENT
# -----------------------------
JWT_SECRET = os.environ.get("JWT_SECRET", "ordermanager-secret-key-150-endpoints")
JWT_ALGORITHM = "HS256"

def generate_tokens(user_id: str, role: str):
    now = datetime.datetime.utcnow()
    access_payload = {
        "sub": user_id,
        "role": role,
        "exp": now + datetime.timedelta(hours=2),
        "iat": now
    }
    refresh_payload = {
        "sub": user_id,
        "exp": now + datetime.timedelta(days=7),
        "iat": now
    }
    access_token = jwt.encode(access_payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    refresh_token = jwt.encode(refresh_payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return access_token, refresh_token

def decode_token(token: str):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return {"error": "Token has expired"}
    except jwt.InvalidTokenError:
        return {"error": "Invalid token"}

# -----------------------------
# STANDARD API RESPONSE HELPER
# -----------------------------
def api_response(success: bool, data, message: str, status_code: int = 200):
    return jsonify({
        "success": success,
        "data": data,
        "message": message
    }), status_code

# -----------------------------
# AUTH & ROLE DECORATORS
# -----------------------------
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization")
        if auth_header:
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
            else:
                token = auth_header
        if not token:
            return api_response(False, None, "Authorization token is missing", 401)
        payload = decode_token(token)
        if "error" in payload:
            return api_response(False, None, payload["error"], 401)
        
        # Inject context into request object
        request.user_id = payload.get("sub")
        request.user_role = payload.get("role")
        return f(*args, **kwargs)
    return decorated

def role_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, "user_role"):
                return api_response(False, None, "User context not established. Token required.", 401)
            
            user_role = str(request.user_role).lower()
            allowed_lower = [str(r).lower() for r in allowed_roles]
            
            if user_role not in allowed_lower:
                return api_response(False, None, f"Unauthorized: Access requires role in {allowed_roles}", 403)
            return f(*args, **kwargs)
        return decorated
    return decorator
