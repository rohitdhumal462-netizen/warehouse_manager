from google import genai
import os

ai_client = None

def get_ai_client():
    global ai_client
    if ai_client is None:
        # Client automatically reads GEMINI_API_KEY from environment variables
        ai_client = genai.Client()
    return ai_client

def generate_ai_suggestion(suggest_type, prompt_text, role="", company=""):
    """
    Generate bio, experience or project descriptions using Google Gemini API.
    """
    if suggest_type == "bio":
        prompt = (
            "You are an expert technical resume writer. Generate a single highly professional, polished "
            "developer portfolio summary or bio based on these raw notes. Output ONLY the bio text:\n"
            f"Notes: {prompt_text}"
        )
    elif suggest_type == "experience":
        context = f"for the role of '{role}' at '{company}'" if role or company else ""
        prompt = (
            "You are an expert technical resume writer. Write a single, highly creative, and professionally "
            f"refined work experience bullet description (beginning with a strong active verb) {context} "
            "suitable for a developer portfolio. Output ONLY the single suggestion sentence:\n"
            f"Notes: {prompt_text}"
        )
    else: # project
        prompt = (
            "You are an expert technical resume writer. Generate a concise, high-impact description "
            "for a featured software project showcase card. Output ONLY the project description text:\n"
            f"Context: {prompt_text}"
        )
        
    client = get_ai_client()
    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=prompt,
    )
    return response.text.strip()
