from flask import Blueprint, request, jsonify
from utils.auth_helpers import require_auth
from services.ai_service import generate_ai_suggestion

ai_bp = Blueprint("ai", __name__)

@ai_bp.route("/api/ai/suggest", methods=["POST"])
@require_auth
def ai_suggest():
    """
    Endpoint to fetch AI content recommendations from Gemini.
    """
    data = request.json or {}
    suggest_type = data.get("type")
    prompt_text = data.get("promptText")
    
    if not suggest_type or suggest_type not in ["bio", "experience", "project"]:
        return jsonify({"error": "type is required and must be 'bio', 'experience', or 'project'"}), 400
    if not prompt_text or not isinstance(prompt_text, str):
        return jsonify({"error": "promptText is required and must be a string"}), 400
        
    role = data.get("role", "")
    company = data.get("company", "")
    
    try:
        suggestion = generate_ai_suggestion(suggest_type, prompt_text, role, company)
        return jsonify({
            "suggestion": suggestion
        }), 200
    except Exception as e:
        return jsonify({"error": f"AI Service Error: {str(e)}"}), 500
