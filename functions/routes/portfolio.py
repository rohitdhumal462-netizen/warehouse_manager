from flask import Blueprint, request, jsonify, g
from services.firebase_service import get_db
from utils.auth_helpers import require_auth
from utils.validators import validate_experience_post, validate_project_post, validate_social_link_post

portfolio_bp = Blueprint("portfolio", __name__)

def get_portfolio_id_by_username(username):
    """Helper to retrieve the userId (document ID) associated with a unique username."""
    db = get_db()
    user_query = db.collection("users").where("username", "==", username).limit(1).get()
    if not user_query:
        return None
    return user_query[0].id

# --- PUBLIC PORTFOLIO ENDPOINTS ---

@portfolio_bp.route("/api/portfolios/<username>", methods=["GET"])
def get_full_portfolio(username):
    db = get_db()
    user_query = db.collection("users").where("username", "==", username).limit(1).get()
    if not user_query:
        return jsonify({"error": "User not found"}), 404
        
    user_doc = user_query[0]
    user_data = user_doc.to_dict()
    uid = user_doc.id
    
    portfolio_doc = db.collection("portfolios").document(uid).get()
    if not portfolio_doc.exists:
        return jsonify({"error": "Portfolio not found"}), 404
        
    portfolio_data = portfolio_doc.to_dict()
    
    # Fetch subcollections
    experiences_ref = db.collection("portfolios").document(uid).collection("experiences").stream()
    projects_ref = db.collection("portfolios").document(uid).collection("projects").stream()
    social_ref = db.collection("portfolios").document(uid).collection("socialLinks").stream()
    
    experiences = []
    for doc in experiences_ref:
        item = doc.to_dict()
        item["id"] = doc.id
        experiences.append(item)
    experiences.sort(key=lambda x: x.get("order", 0))
    
    projects = []
    for doc in projects_ref:
        item = doc.to_dict()
        item["id"] = doc.id
        projects.append(item)
    projects.sort(key=lambda x: x.get("order", 0))
    
    social_links = []
    for doc in social_ref:
        item = doc.to_dict()
        item["id"] = doc.id
        social_links.append(item)
    social_links.sort(key=lambda x: x.get("order", 0))
    
    return jsonify({
        "username": username,
        "displayName": user_data.get("displayName"),
        "bio": user_data.get("bio"),
        "photoURL": user_data.get("photoURL"),
        "theme": portfolio_data.get("theme", "light"),
        "sectionsOrder": portfolio_data.get("sectionsOrder", []),
        "ownerId": portfolio_data.get("ownerId", uid),
        "cvUrl": portfolio_data.get("cvUrl", ""),
        "tagline": portfolio_data.get("tagline", ""),
        "skills": portfolio_data.get("skills", ""),
        "experiences": experiences,
        "projects": projects,
        "socialLinks": social_links
    }), 200


@portfolio_bp.route("/api/portfolios/<username>/experiences", methods=["GET"])
def get_portfolio_experiences(username):
    uid = get_portfolio_id_by_username(username)
    if not uid:
        return jsonify({"error": "Portfolio not found"}), 404
        
    db = get_db()
    experiences_ref = db.collection("portfolios").document(uid).collection("experiences").stream()
    experiences = []
    for doc in experiences_ref:
        item = doc.to_dict()
        item["id"] = doc.id
        experiences.append(item)
    experiences.sort(key=lambda x: x.get("order", 0))
    
    return jsonify(experiences), 200


@portfolio_bp.route("/api/portfolios/<username>/projects", methods=["GET"])
def get_portfolio_projects(username):
    uid = get_portfolio_id_by_username(username)
    if not uid:
        return jsonify({"error": "Portfolio not found"}), 404
        
    db = get_db()
    projects_ref = db.collection("portfolios").document(uid).collection("projects").stream()
    projects = []
    for doc in projects_ref:
        item = doc.to_dict()
        item["id"] = doc.id
        projects.append(item)
    projects.sort(key=lambda x: x.get("order", 0))
    
    return jsonify(projects), 200


@portfolio_bp.route("/api/portfolios/<username>/social", methods=["GET"])
def get_portfolio_social(username):
    uid = get_portfolio_id_by_username(username)
    if not uid:
        return jsonify({"error": "Portfolio not found"}), 404
        
    db = get_db()
    social_ref = db.collection("portfolios").document(uid).collection("socialLinks").stream()
    social_links = []
    for doc in social_ref:
        item = doc.to_dict()
        item["id"] = doc.id
        social_links.append(item)
    social_links.sort(key=lambda x: x.get("order", 0))
    
    return jsonify(social_links), 200


# --- AUTHENTICATED PORTFOLIO ENDPOINTS ---

@portfolio_bp.route("/api/portfolio/me", methods=["GET"])
@require_auth
def get_my_portfolio():
    db = get_db()
    user_doc = db.collection("users").document(g.uid).get()
    
    user_data = {}
    if user_doc.exists:
        user_data = user_doc.to_dict()
        
    portfolio_doc = db.collection("portfolios").document(g.uid).get()
    portfolio_data = {}
    if portfolio_doc.exists:
        portfolio_data = portfolio_doc.to_dict()
        
    return jsonify({
        "user": {
            "uid": g.uid,
            "email": g.email or user_data.get("email", ""),
            "username": user_data.get("username", ""),
            "displayName": user_data.get("displayName", ""),
            "bio": user_data.get("bio", ""),
            "photoURL": user_data.get("photoURL", "")
        },
        "hasPortfolio": portfolio_doc.exists,
        "portfolio": portfolio_data
    }), 200


@portfolio_bp.route("/api/portfolio", methods=["POST"])
@require_auth
def create_portfolio():
    db = get_db()
    data = request.json or {}
    username = data.get("username")
    
    if not username or not isinstance(username, str):
        return jsonify({"error": "username is required and must be a string"}), 400
        
    existing_user_query = db.collection("users").where("username", "==", username).limit(1).get()
    if existing_user_query and existing_user_query[0].id != g.uid:
        return jsonify({"error": "Conflict: Username already taken"}), 409
        
    # Write profile details
    db.collection("users").document(g.uid).set({
        "username": username,
        "displayName": data.get("displayName", ""),
        "bio": data.get("bio", ""),
        "photoURL": data.get("photoURL", ""),
        "email": g.email
    }, merge=True)
    
    # Write portfolio record
    portfolio_data = {
        "userId": g.uid,
        "ownerId": g.uid,
        "username": username,
        "theme": data.get("theme", "light"),
        "sectionsOrder": data.get("sectionsOrder", []),
        "tagline": data.get("tagline", ""),
        "skills": data.get("skills", ""),
        "cvUrl": data.get("cvUrl", "")
    }
    db.collection("portfolios").document(g.uid).set(portfolio_data, merge=True)
    
    return jsonify(portfolio_data), 201


@portfolio_bp.route("/api/portfolio", methods=["PUT"])
@require_auth
def update_portfolio_metadata():
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    if not portfolio_ref.get().exists:
        return jsonify({"error": "Portfolio not found"}), 404
        
    data = request.json or {}
    
    portfolio_updates = {}
    if "theme" in data:
        portfolio_updates["theme"] = data["theme"]
    if "sectionsOrder" in data:
        portfolio_updates["sectionsOrder"] = data["sectionsOrder"]
    if "tagline" in data:
        portfolio_updates["tagline"] = data["tagline"]
    if "skills" in data:
        portfolio_updates["skills"] = data["skills"]
    if "cvUrl" in data:
        portfolio_updates["cvUrl"] = data["cvUrl"]
        
    user_updates = {}
    if "displayName" in data:
        user_updates["displayName"] = data["displayName"]
    if "bio" in data:
        user_updates["bio"] = data["bio"]
    if "photoURL" in data:
        user_updates["photoURL"] = data["photoURL"]
        
    if portfolio_updates:
        portfolio_ref.update(portfolio_updates)
    if user_updates:
        db.collection("users").document(g.uid).update(user_updates)
        
    # Return updated combined record
    p_snap = portfolio_ref.get().to_dict()
    u_snap = db.collection("users").document(g.uid).get().to_dict()
    
    return jsonify({
        "username": p_snap.get("username"),
        "displayName": u_snap.get("displayName"),
        "bio": u_snap.get("bio"),
        "photoURL": u_snap.get("photoURL"),
        "theme": p_snap.get("theme"),
        "sectionsOrder": p_snap.get("sectionsOrder"),
        "ownerId": p_snap.get("ownerId"),
        "cvUrl": p_snap.get("cvUrl"),
        "tagline": p_snap.get("tagline"),
        "skills": p_snap.get("skills")
    }), 200


@portfolio_bp.route("/api/portfolio/experiences", methods=["POST"])
@require_auth
def add_experience():
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    if not portfolio_ref.get().exists:
        return jsonify({"error": "Portfolio not found"}), 404
        
    data = request.json or {}
    parsed_data, err = validate_experience_post(data)
    if err:
        return jsonify({"error": err}), 400
        
    _, doc_ref = portfolio_ref.collection("experiences").add(parsed_data)
    
    response_payload = parsed_data.copy()
    response_payload["id"] = doc_ref.id
    return jsonify(response_payload), 201


@portfolio_bp.route("/api/portfolio/experiences/<id>", methods=["PUT"])
@require_auth
def update_experience(id):
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    exp_ref = portfolio_ref.collection("experiences").document(id)
    exp_snap = exp_ref.get()
    if not exp_snap.exists:
        return jsonify({"error": "Experience record not found"}), 404
        
    data = request.json or {}
    updates = {}
    
    if "role" in data:
        updates["role"] = data["role"]
    if "company" in data:
        updates["company"] = data["company"]
    if "startDate" in data:
        updates["startDate"] = data["startDate"]
    if "endDate" in data:
        updates["endDate"] = data["endDate"]
    if "description" in data:
        updates["description"] = data["description"]
    if "order" in data:
        updates["order"] = int(data["order"])
        
    if updates:
        exp_ref.update(updates)
        
    updated_payload = exp_ref.get().to_dict()
    updated_payload["id"] = id
    return jsonify(updated_payload), 200


@portfolio_bp.route("/api/portfolio/experiences/<id>", methods=["DELETE"])
@require_auth
def delete_experience(id):
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    exp_ref = portfolio_ref.collection("experiences").document(id)
    if not exp_ref.get().exists:
        return jsonify({"error": "Experience record not found"}), 404
        
    exp_ref.delete()
    return jsonify({"message": "Experience deleted successfully"}), 200


@portfolio_bp.route("/api/portfolio/projects", methods=["POST"])
@require_auth
def add_project():
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    if not portfolio_ref.get().exists:
        return jsonify({"error": "Portfolio not found"}), 404
        
    data = request.json or {}
    parsed_data, err = validate_project_post(data)
    if err:
        return jsonify({"error": err}), 400
        
    _, doc_ref = portfolio_ref.collection("projects").add(parsed_data)
    
    response_payload = parsed_data.copy()
    response_payload["id"] = doc_ref.id
    return jsonify(response_payload), 201


@portfolio_bp.route("/api/portfolio/projects/<id>", methods=["PUT"])
@require_auth
def update_project(id):
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    proj_ref = portfolio_ref.collection("projects").document(id)
    proj_snap = proj_ref.get()
    if not proj_snap.exists:
        return jsonify({"error": "Project record not found"}), 404
        
    data = request.json or {}
    updates = {}
    
    if "title" in data:
        updates["title"] = data["title"]
    if "description" in data:
        updates["description"] = data["description"]
    if "link" in data:
        updates["link"] = data["link"]
    if "imageURL" in data:
        updates["imageURL"] = data["imageURL"]
    if "order" in data:
        updates["order"] = int(data["order"])
        
    if updates:
        proj_ref.update(updates)
        
    updated_payload = proj_ref.get().to_dict()
    updated_payload["id"] = id
    return jsonify(updated_payload), 200


@portfolio_bp.route("/api/portfolio/projects/<id>", methods=["DELETE"])
@require_auth
def delete_project(id):
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    proj_ref = portfolio_ref.collection("projects").document(id)
    if not proj_ref.get().exists:
        return jsonify({"error": "Project record not found"}), 404
        
    proj_ref.delete()
    return jsonify({"message": "Project deleted successfully"}), 200


@portfolio_bp.route("/api/portfolio/social", methods=["POST"])
@require_auth
def add_social_link():
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    if not portfolio_ref.get().exists:
        return jsonify({"error": "Portfolio not found"}), 404
        
    data = request.json or {}
    parsed_data, err = validate_social_link_post(data)
    if err:
        return jsonify({"error": err}), 400
        
    _, doc_ref = portfolio_ref.collection("socialLinks").add(parsed_data)
    
    response_payload = parsed_data.copy()
    response_payload["id"] = doc_ref.id
    return jsonify(response_payload), 201


@portfolio_bp.route("/api/portfolio/social/<id>", methods=["PUT"])
@require_auth
def update_social_link(id):
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    social_ref = portfolio_ref.collection("socialLinks").document(id)
    social_snap = social_ref.get()
    if not social_snap.exists:
        return jsonify({"error": "Social link record not found"}), 404
        
    data = request.json or {}
    updates = {}
    
    if "platform" in data:
        updates["platform"] = data["platform"]
    if "url" in data:
        updates["url"] = data["url"]
    if "order" in data:
        updates["order"] = int(data["order"])
        
    if updates:
        social_ref.update(updates)
        
    updated_payload = social_ref.get().to_dict()
    updated_payload["id"] = id
    return jsonify(updated_payload), 200


@portfolio_bp.route("/api/portfolio/social/<id>", methods=["DELETE"])
@require_auth
def delete_social_link(id):
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    social_ref = portfolio_ref.collection("socialLinks").document(id)
    if not social_ref.get().exists:
        return jsonify({"error": "Social link record not found"}), 404
        
    social_ref.delete()
    return jsonify({"message": "Social link deleted successfully"}), 200


@portfolio_bp.route("/api/portfolio/order", methods=["POST"])
@require_auth
def update_sections_order():
    db = get_db()
    portfolio_ref = db.collection("portfolios").document(g.uid)
    if not portfolio_ref.get().exists:
        return jsonify({"error": "Portfolio not found"}), 404
        
    data = request.json or {}
    
    if isinstance(data, list):
        sections_order = data
    else:
        sections_order = data.get("sectionsOrder") or data.get("order")
        
    if not isinstance(sections_order, list):
        return jsonify({"error": "sectionsOrder is required and must be a list of strings"}), 400
        
    portfolio_ref.update({
        "sectionsOrder": sections_order
    })
    
    return jsonify({
        "sectionsOrder": sections_order
    }), 200
