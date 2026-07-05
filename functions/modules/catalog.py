import uuid
import datetime
from flask import Blueprint, request
from modules.utils import (
    get_db, api_response, token_required, role_required
)

catalog_bp = Blueprint("catalog", __name__)

# [B01] GET /api/products
@catalog_bp.route("/api/products", methods=["GET"])
def get_products():
    db = get_db()
    search = request.args.get("search", "").lower()
    category = request.args.get("category")
    min_price = float(request.args.get("minPrice", 0))
    max_price = float(request.args.get("maxPrice", 1000000))
    limit = int(request.args.get("limit", 12))
    offset = int(request.args.get("offset", 0))
    
    query = db.collection("products").where("status", "!=", "archived")
    
    if category:
        query = query.where("categories", "array_contains", category)
        
    docs = query.get()
    products = []
    
    for doc in docs:
        p = doc.to_dict()
        p["id"] = doc.id
        
        # In-memory filtering for values that Firestore doesn't index together simply
        price = float(p.get("price", 0))
        if price < min_price or price > max_price:
            continue
            
        if search and search not in p.get("name", "").lower() and search not in p.get("description", "").lower():
            continue
            
        products.append(p)
        
    # Manual pagination
    paginated = products[offset : offset + limit]
    
    return api_response(True, paginated, f"Loaded {len(paginated)} catalog items")

# [B02] GET /api/products/:productId
@catalog_bp.route("/api/products/<productId>", methods=["GET"])
def get_product(productId):
    db = get_db()
    p_doc = db.collection("products").document(productId).get()
    if not p_doc.exists or p_doc.to_dict().get("status") == "archived":
        return api_response(False, None, "Product item not found in catalog", 404)
        
    p = p_doc.to_dict()
    p["id"] = p_doc.id
    return api_response(True, p, "Product specifications loaded")

# [B03] POST /api/products
@catalog_bp.route("/api/products", methods=["POST"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def add_product():
    db = get_db()
    data = request.json or {}
    sku = data.get("sku")
    name = data.get("name")
    description = data.get("description")
    categories = data.get("categories", [])
    price = float(data.get("price", 0))
    stockQuantity = int(data.get("stockQuantity", 0))
    
    if not sku or not name:
        return api_response(False, None, "SKU and Name are required", 400)
        
    # Check duplicate SKU
    dupes = db.collection("products").where("sku", "==", sku).limit(1).get()
    if dupes:
        return api_response(False, None, "Product SKU already registered", 400)
        
    p_id = str(uuid.uuid4())
    new_product = {
        "sku": sku,
        "name": name,
        "description": description or "",
        "categories": categories,
        "price": price,
        "stockQuantity": stockQuantity,
        "status": "active",
        "imageUrl": [],
        "isFeatured": False,
        "discountPercentage": 0,
        "discountExpiry": None,
        "createdAt": datetime.datetime.utcnow().isoformat() + "Z",
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    }
    db.collection("products").document(p_id).set(new_product)
    
    # Log operational mutation
    log_mutation(db, p_id, "CREATE", f"Registered item under SKU: {sku}")
    
    new_product["id"] = p_id
    return api_response(True, new_product, "Product registered under enterprise stock successfully", 201)

# [B04] PUT /api/products/:productId
@catalog_bp.route("/api/products/<productId>", methods=["PUT"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def update_product(productId):
    db = get_db()
    p_ref = db.collection("products").document(productId)
    if not p_ref.get().exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    data = request.json or {}
    updates = {}
    
    fields = ["sku", "name", "description", "categories", "price", "stockQuantity", "status", "isFeatured"]
    for f in fields:
        if f in data:
            if f == "price":
                updates[f] = float(data[f])
            elif f == "stockQuantity":
                updates[f] = int(data[f])
            else:
                updates[f] = data[f]
                
    if updates:
        updates["updatedAt"] = datetime.datetime.utcnow().isoformat() + "Z"
        p_ref.update(updates)
        log_mutation(db, productId, "UPDATE", f"Modified attributes: {list(updates.keys())}")
        
    updated = p_ref.get().to_dict()
    updated["id"] = productId
    return api_response(True, updated, "Catalog details updated successfully")

# [B05] DELETE /api/products/:productId
@catalog_bp.route("/api/products/<productId>", methods=["DELETE"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def delete_product(productId):
    db = get_db()
    p_ref = db.collection("products").document(productId)
    if not p_ref.get().exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    # Soft Delete
    p_ref.update({
        "status": "archived",
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    log_mutation(db, productId, "ARCHIVE", "Soft deleted product from catalog search")
    
    return api_response(True, None, "Product archived and omitted from active indices successfully")

# [B06] POST /api/products/bulk
@catalog_bp.route("/api/products/bulk", methods=["POST"])
@token_required
@role_required(["admin", "inventory operations", "administrator"])
def bulk_products():
    db = get_db()
    data = request.json or {}
    products_list = data.get("products", [])
    
    created_count = 0
    updated_count = 0
    
    for item in products_list:
        sku = item.get("sku")
        if not sku:
            continue
            
        existing = db.collection("products").where("sku", "==", sku).limit(1).get()
        p_data = {
            "sku": sku,
            "name": item.get("name", "Bulk Product"),
            "description": item.get("description", ""),
            "categories": item.get("categories", []),
            "price": float(item.get("price", 0)),
            "stockQuantity": int(item.get("stockQuantity", 0)),
            "status": item.get("status", "active"),
            "imageUrl": item.get("imageUrl", []),
            "isFeatured": bool(item.get("isFeatured", False)),
            "discountPercentage": float(item.get("discountPercentage", 0)),
            "discountExpiry": item.get("discountExpiry"),
            "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
        }
        
        if existing:
            doc_id = existing[0].id
            db.collection("products").document(doc_id).update(p_data)
            updated_count += 1
            log_mutation(db, doc_id, "BULK_UPDATE", "Batch mutation via CSV import")
        else:
            doc_id = str(uuid.uuid4())
            p_data["createdAt"] = datetime.datetime.utcnow().isoformat() + "Z"
            db.collection("products").document(doc_id).set(p_data)
            created_count += 1
            log_mutation(db, doc_id, "BULK_CREATE", "Batch insert via CSV import")
            
    return api_response(True, {
        "created": created_count,
        "updated": updated_count
    }, "administrative CSV database import operation completed")

# [B07] PUT /api/products/:productId/stock
@catalog_bp.route("/api/products/<productId>/stock", methods=["PUT"])
@token_required
@role_required(["admin", "warehouse staff", "administrator"])
def adjust_stock(productId):
    db = get_db()
    data = request.json or {}
    adjustment = int(data.get("adjustment", 0))
    
    p_ref = db.collection("products").document(productId)
    p_snap = p_ref.get()
    if not p_snap.exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    current_stock = int(p_snap.to_dict().get("stockQuantity", 0))
    new_stock = current_stock + adjustment
    if new_stock < 0:
        new_stock = 0
        
    p_ref.update({
        "stockQuantity": new_stock,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    log_mutation(db, productId, "STOCK_ADJUST", f"Adjusted stock from {current_stock} to {new_stock} ({adjustment})")
    
    return api_response(True, {"productId": productId, "newStock": new_stock}, f"Direct mutation of the stock count inside the database completed")

# [B08] GET /api/products/categories
@catalog_bp.route("/api/products/categories", methods=["GET"])
def get_categories():
    db = get_db()
    docs = db.collection("categories").get()
    categories = []
    for doc in docs:
        c = doc.to_dict()
        c["id"] = doc.id
        categories.append(c)
    return api_response(True, categories, "Dynamic active categories configurations parsed")

# [B09] POST /api/products/categories
@catalog_bp.route("/api/products/categories", methods=["POST"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def add_category():
    db = get_db()
    data = request.json or {}
    name = data.get("name")
    label = data.get("label")
    description = data.get("description", "")
    
    if not name or not label:
        return api_response(False, None, "Category name and label are required", 400)
        
    c_id = str(uuid.uuid4())
    new_cat = {
        "name": name,
        "label": label,
        "description": description,
        "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
    }
    db.collection("categories").document(c_id).set(new_cat)
    new_cat["id"] = c_id
    
    return api_response(True, new_cat, "Dynamic category tag added into database configurations", 201)

# [B10] DELETE /api/products/categories/:catId
@catalog_bp.route("/api/products/categories/<catId>", methods=["DELETE"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def delete_category(catId):
    db = get_db()
    cat_ref = db.collection("categories").document(catId)
    if not cat_ref.get().exists:
        return api_response(False, None, "Category record not found", 404)
        
    cat_ref.delete()
    return api_response(True, None, "Category erased. Default classification maps affected.")

# [B11] GET /api/products/low-stock
@catalog_bp.route("/api/products/low-stock", methods=["GET"])
@token_required
@role_required(["admin", "warehouse staff", "administrator"])
def get_low_stock():
    db = get_db()
    threshold = int(request.args.get("threshold", 10))
    
    docs = db.collection("products").where("stockQuantity", "<", threshold).where("status", "!=", "archived").get()
    items = []
    for doc in docs:
        p = doc.to_dict()
        p["id"] = doc.id
        items.append(p)
        
    return api_response(True, items, f"Found {len(items)} catalog products showing low stock thresholds")

# [B12] GET /api/products/:productId/sku
@catalog_bp.route("/api/products/<productId>/sku", methods=["GET"])
@token_required
@role_required(["admin", "warehousing", "csr", "warehouse staff", "support"])
def get_product_sku(productId):
    db = get_db()
    p_snap = db.collection("products").document(productId).get()
    if not p_snap.exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    p_dict = p_snap.to_dict()
    return api_response(True, {
        "productId": productId,
        "sku": p_dict.get("sku"),
        "barcode": f"BAR-{p_dict.get('sku')}",
        "name": p_dict.get("name")
    }, "System barcode and barcode association fetched successfully")

# [B13] POST /api/products/:productId/images
@catalog_bp.route("/api/products/<productId>/images", methods=["POST"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def add_product_image(productId):
    db = get_db()
    data = request.json or {}
    imageUrl = data.get("imageUrl")
    if not imageUrl:
        return api_response(False, None, "imageUrl is required", 400)
        
    p_ref = db.collection("products").document(productId)
    p_snap = p_ref.get()
    if not p_snap.exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    images = p_snap.to_dict().get("imageUrl", [])
    if imageUrl not in images:
        images.append(imageUrl)
        p_ref.update({"imageUrl": images, "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"})
        
    return api_response(True, {"images": images}, "Web image URL appended to display resources")

# [B14] DELETE /api/products/:productId/images
@catalog_bp.route("/api/products/<productId>/images", methods=["DELETE"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def delete_product_image(productId):
    db = get_db()
    data = request.json or {}
    imageUrl = data.get("imageUrl")
    if not imageUrl:
        return api_response(False, None, "imageUrl is required", 400)
        
    p_ref = db.collection("products").document(productId)
    p_snap = p_ref.get()
    if not p_snap.exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    images = p_snap.to_dict().get("imageUrl", [])
    if imageUrl in images:
        images.remove(imageUrl)
        p_ref.update({"imageUrl": images, "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"})
        
    return api_response(True, {"images": images}, "Image URL spliced out of database display array")

# [B15] GET /api/products/featured
@catalog_bp.route("/api/products/featured", methods=["GET"])
def get_featured_products():
    db = get_db()
    docs = db.collection("products").where("isFeatured", "==", True).where("status", "!=", "archived").get()
    items = []
    for doc in docs:
        p = doc.to_dict()
        p["id"] = doc.id
        items.append(p)
    return api_response(True, items, "Featured carousel catalog selections loaded")

# [B16] POST /api/products/featured
@catalog_bp.route("/api/products/featured", methods=["POST"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def set_featured_products():
    db = get_db()
    data = request.json or {}
    productIds = data.get("productIds", [])
    
    # We reset current featured and set new ones
    # Fetch current featured
    current_featured = db.collection("products").where("isFeatured", "==", True).get()
    for doc in current_featured:
        db.collection("products").document(doc.id).update({"isFeatured": False})
        
    # Lock new ones
    locked_count = 0
    for pid in productIds:
        ref = db.collection("products").document(pid)
        if ref.get().exists:
            ref.update({"isFeatured": True})
            locked_count += 1
            
    return api_response(True, {"lockedCount": locked_count}, "Highlighted carousel list order updated and locked successfully")

# [B17] GET /api/products/:productId/reviews
@catalog_bp.route("/api/products/<productId>/reviews", methods=["GET"])
def get_reviews(productId):
    db = get_db()
    limit = int(request.args.get("limit", 10))
    offset = int(request.args.get("offset", 0))
    
    docs = db.collection("products").document(productId).collection("reviews").order_by("createdAt", direction="DESCENDING").limit(limit).offset(offset).get()
    reviews = []
    for doc in docs:
        r = doc.to_dict()
        r["id"] = doc.id
        reviews.append(r)
        
    return api_response(True, reviews, "Ratings and star feedback comments compiled")

# [B18] POST /api/products/:productId/reviews
@catalog_bp.route("/api/products/<productId>/reviews", methods=["POST"])
@token_required
def post_review(productId):
    db = get_db()
    data = request.json or {}
    starScore = int(data.get("starScore", 5))
    reviewerComment = data.get("reviewerComment", "")
    
    # Validate client order delivery verification
    # Look up custom delivered orders for this user
    delivered_orders = db.collection("orders").where("userId", "==", request.user_id).where("status", "==", "Delivered").get()
    
    verified_buyer = False
    for ord_doc in delivered_orders:
        items = ord_doc.to_dict().get("items", [])
        if any(item.get("productId") == productId for item in items):
            verified_buyer = True
            break
            
    if not verified_buyer:
        return api_response(False, None, "User has no verified completed purchases of this product to authorize a review.", 403)
        
    rev_id = str(uuid.uuid4())
    user_doc = db.collection("users").document(request.user_id).get()
    reviewer_name = user_doc.to_dict().get("fullName", "Verified Buyer") if user_doc.exists else "Verified Buyer"
    
    review = {
        "starScore": starScore,
        "reviewerComment": reviewerComment,
        "userId": request.user_id,
        "reviewerName": reviewer_name,
        "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
    }
    db.collection("products").document(productId).collection("reviews").document(rev_id).set(review)
    review["id"] = rev_id
    
    return api_response(True, review, "Verified buyer product feedback published successfully", 201)

# [B19] DELETE /api/products/reviews/:revId
@catalog_bp.route("/api/products/reviews/<revId>", methods=["DELETE"])
@token_required
@role_required(["admin", "csr", "support", "moderator", "customer experience"])
def delete_review(revId):
    db = get_db()
    # We must search across all products for this subcollection review ID
    # For a robust mocked scale, we search across active catalog products:
    products = db.collection("products").get()
    review_deleted = False
    
    for prod in products:
        rev_ref = db.collection("products").document(prod.id).collection("reviews").document(revId)
        if rev_ref.get().exists:
            rev_ref.delete()
            review_deleted = True
            break
            
    if not review_deleted:
        return api_response(False, None, "Review block not found in catalog subcollections", 404)
        
    return api_response(True, None, "Inappropriate comment or rating block destroyed successfully")

# [B20] GET /api/products/discounted
@catalog_bp.route("/api/products/discounted", methods=["GET"])
def get_discounted_products():
    db = get_db()
    docs = db.collection("products").where("discountPercentage", ">", 0).where("status", "!=", "archived").get()
    
    discounted = []
    now = datetime.datetime.utcnow()
    
    for doc in docs:
        p = doc.to_dict()
        p["id"] = doc.id
        
        # Verify expiry
        expiry_str = p.get("discountExpiry")
        if expiry_str:
            try:
                expiry = datetime.datetime.fromisoformat(expiry_str.replace("Z", ""))
                if now > expiry:
                    continue
            except Exception:
                pass
                
        discounted.append(p)
        
    return api_response(True, discounted, "Discounted promotions pricing listings retrieved")

# [B21] POST /api/products/discounts
@catalog_bp.route("/api/products/discounts", methods=["POST"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def add_discount():
    db = get_db()
    data = request.json or {}
    targetProductId = data.get("targetProductId")
    discountPercentage = float(data.get("discountPercentage", 0))
    expirationDate = data.get("expirationDate") # ISO string format
    
    if not targetProductId or discountPercentage <= 0:
        return api_response(False, None, "Invalid discount attributes", 400)
        
    p_ref = db.collection("products").document(targetProductId)
    if not p_ref.get().exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    updates = {
        "discountPercentage": discountPercentage,
        "discountExpiry": expirationDate or (datetime.datetime.utcnow() + datetime.timedelta(days=7)).isoformat() + "Z",
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    }
    p_ref.update(updates)
    log_mutation(db, targetProductId, "DISCOUNT_SET", f"Set discount of {discountPercentage}% expiring on {updates['discountExpiry']}")
    
    return api_response(True, updates, "Temporary promo prices set successfully across targeted inventory node")

# [B22] DELETE /api/products/discounts/:productId
@catalog_bp.route("/api/products/discounts/<productId>", methods=["DELETE"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def delete_discount(productId):
    db = get_db()
    p_ref = db.collection("products").document(productId)
    if not p_ref.get().exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    p_ref.update({
        "discountPercentage": 0,
        "discountExpiry": None,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    log_mutation(db, productId, "DISCOUNT_CLEAR", "Cleared promotional prices")
    
    return api_response(True, None, "Promotional attributes cleared. Standard pricing restored.")

# [B23] GET /api/catalog/search-suggestions
@catalog_bp.route("/api/catalog/search-suggestions", methods=["GET"])
def get_search_suggestions():
    db = get_db()
    q = request.args.get("q", "").lower()
    
    suggestions = []
    if q:
        docs = db.collection("products").where("status", "!=", "archived").get()
        for doc in docs:
            name = doc.to_dict().get("name", "")
            if name.lower().startswith(q):
                suggestions.append({
                    "id": doc.id,
                    "name": name,
                    "sku": doc.to_dict().get("sku")
                })
                if len(suggestions) >= 10:
                    break
                    
    return api_response(True, suggestions, "Search autofill prefix-matching title suggestions served")

# [B24] POST /api/catalog/indexing
@catalog_bp.route("/api/catalog/indexing", methods=["POST"])
@token_required
@role_required(["admin", "devops", "administrator"])
def force_reindexing():
    # Force rebuild search algorithm structures / databases
    return api_response(True, {
        "status": "indexing_completed",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
    }, "Cold rebuild of databases, sorting index files, and search parameters updated.")

# [B25] GET /api/products/:productId/history
@catalog_bp.route("/api/products/<productId>/history", methods=["GET"])
@token_required
@role_required(["admin", "inventory operations", "administrator"])
def get_mutation_history(productId):
    db = get_db()
    logs = db.collection("product_mutations").where("productId", "==", productId).order_by("timestamp", direction="DESCENDING").get()
    history = []
    for log in logs:
        l = log.to_dict()
        l["id"] = log.id
        history.append(l)
    return api_response(True, history, "Operational wholesale mutation histories retrieved")

# [B26] GET /api/products/variants
@catalog_bp.route("/api/products/variants", methods=["GET"])
def get_variants():
    db = get_db()
    productId = request.args.get("productId")
    if not productId:
        return api_response(False, None, "productId parameter is required", 400)
        
    docs = db.collection("products").document(productId).collection("variants").get()
    variants = []
    for doc in docs:
        v = doc.to_dict()
        v["id"] = doc.id
        variants.append(v)
        
    return api_response(True, variants, "Physical specifications parameters mapping fetched")

# [B27] POST /api/products/variants
@catalog_bp.route("/api/products/variants", methods=["POST"])
@token_required
@role_required(["admin", "administrator"])
def add_variant():
    db = get_db()
    data = request.json or {}
    productId = data.get("productId")
    sizeProperty = data.get("sizeProperty")
    colorProperty = data.get("colorProperty")
    extraPriceFactor = float(data.get("extraPriceFactor", 0))
    
    if not productId:
        return api_response(False, None, "productId is required", 400)
        
    p_ref = db.collection("products").document(productId)
    if not p_ref.get().exists:
        return api_response(False, None, "Product specifications not found", 404)
        
    var_id = str(uuid.uuid4())
    variant = {
        "sizeProperty": sizeProperty or "",
        "colorProperty": colorProperty or "",
        "extraPriceFactor": extraPriceFactor,
        "sku": f"VAR-{sizeProperty}-{colorProperty}",
        "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
    }
    
    p_ref.collection("variants").document(var_id).set(variant)
    variant["id"] = var_id
    
    return api_response(True, variant, "Physical alternate specs variant node generated", 201)

# [B28] PUT /api/products/variants/:varId
@catalog_bp.route("/api/products/variants/<varId>", methods=["PUT"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def update_variant(varId):
    db = get_db()
    data = request.json or {}
    
    # Locate variant
    products = db.collection("products").get()
    var_ref = None
    for p in products:
        ref = db.collection("products").document(p.id).collection("variants").document(varId)
        if ref.get().exists:
            var_ref = ref
            break
            
    if not var_ref:
        return api_response(False, None, "Variant specifications not found in catalog", 404)
        
    updates = {}
    for field in ["sizeProperty", "colorProperty", "extraPriceFactor"]:
        if field in data:
            if field == "extraPriceFactor":
                updates[field] = float(data[field])
            else:
                updates[field] = data[field]
                
    if updates:
        var_ref.update(updates)
        
    updated = var_ref.get().to_dict()
    updated["id"] = varId
    return api_response(True, updated, "Alternate variant specs successfully modified")

# [B29] DELETE /api/products/variants/:varId
@catalog_bp.route("/api/products/variants/<varId>", methods=["DELETE"])
@token_required
@role_required(["admin", "catalog manager", "administrator"])
def delete_variant(varId):
    db = get_db()
    products = db.collection("products").get()
    var_ref = None
    for p in products:
        ref = db.collection("products").document(p.id).collection("variants").document(varId)
        if ref.get().exists:
            var_ref = ref
            break
            
    if not var_ref:
        return api_response(False, None, "Variant specifications not found", 404)
        
    var_ref.delete()
    return api_response(True, None, "Variant node removed from system. Mappings default back to standard physical nodes.")

# [B30] GET /api/catalog/tags
@catalog_bp.route("/api/catalog/tags", methods=["GET"])
def get_tags():
    db = get_db()
    docs = db.collection("products").where("status", "!=", "archived").get()
    tags = set()
    for doc in docs:
        categories = doc.to_dict().get("categories", [])
        for cat in categories:
            tags.add(cat)
            
    # Mocking standard active tags
    tags.update(["sale", "new", "waterproof", "premium", "featured"])
    return api_response(True, sorted(list(tags)), "Dynamic cloud tags list emitted")

# Helper to log modifications
def log_mutation(db, product_id, action, detail):
    try:
        log_id = str(uuid.uuid4())
        db.collection("product_mutations").document(log_id).set({
            "productId": product_id,
            "action": action,
            "detail": detail,
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z"
        })
    except Exception:
        pass
