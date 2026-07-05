def validate_experience_post(data):
    """
    Validate and extract experience payload.
    """
    role = data.get("role")
    company = data.get("company")
    start_date = data.get("startDate")
    
    if not role or not isinstance(role, str):
        return None, "role is required and must be a string"
    if not company or not isinstance(company, str):
        return None, "company is required and must be a string"
    if not start_date or not isinstance(start_date, str):
        return None, "startDate is required and must be a string"
        
    return {
        "role": role,
        "company": company,
        "startDate": start_date,
        "endDate": data.get("endDate"),
        "description": data.get("description", ""),
        "order": int(data.get("order", 0))
    }, None


def validate_project_post(data):
    """
    Validate and extract project payload.
    """
    title = data.get("title")
    
    if not title or not isinstance(title, str):
        return None, "title is required and must be a string"
        
    return {
        "title": title,
        "description": data.get("description", ""),
        "link": data.get("link"),
        "imageURL": data.get("imageURL"),
        "order": int(data.get("order", 0))
    }, None


def validate_social_link_post(data):
    """
    Validate and extract social link payload.
    """
    platform = data.get("platform")
    url = data.get("url")
    
    if not platform or not isinstance(platform, str):
        return None, "platform is required and must be a string"
    if not url or not isinstance(url, str):
        return None, "url is required and must be a string"
        
    return {
        "platform": platform,
        "url": url,
        "order": int(data.get("order", 0))
    }, None
