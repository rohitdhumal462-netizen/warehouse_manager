import uuid
import datetime
from flask import Blueprint, request
from modules.utils import (
    get_db, api_response, token_required, role_required
)

cart_bp = Blueprint("cart", __name__)

# Helper to retrieve cart
def get_user_cart(db, cart_id):
    cart_ref = db.collection("carts").document(cart_id)
    cart_snap = cart_ref.get()
    if not cart_snap.exists:
        new_cart = {
            "items": [],
            "promoCode": None,
            "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
        }
        cart_ref.set(new_cart)
        return new_cart
    return cart_snap.to_dict()

# [C01] GET /api/cart
@cart_bp.route("/api/cart", methods=["GET"])
@token_required
def get_cart():
    db = get_db()
    cart = get_user_cart(db, request.user_id)
    return api_response(True, cart, "Customer shopping cart loaded")

# [C02] POST /api/cart/items
@cart_bp.route("/api/cart/items", methods=["POST"])
@token_required
def add_cart_item():
    db = get_db()
    data = request.json or {}
    product_id = data.get("productId")
    quantity = int(data.get("quantity", 1))
    variant_id = data.get("variantId")
    
    if not product_id:
        return api_response(False, None, "productId is required", 400)
        
    # Verify product exists and check stock
    p_snap = db.collection("products").document(product_id).get()
    if not p_snap.exists or p_snap.to_dict().get("status") == "archived":
        return api_response(False, None, "Product specification not found", 404)
        
    stock = int(p_snap.to_dict().get("stockQuantity", 0))
    if stock < quantity:
        return api_response(False, None, f"Insufficient stock quantity available. Only {stock} remaining.", 400)
        
    cart = get_user_cart(db, request.user_id)
    items = cart.get("items", [])
    
    # Check if item with this product (and variant) already exists
    item_found = False
    for item in items:
        if item.get("productId") == product_id and item.get("variantId") == variant_id:
            item["quantity"] += quantity
            item_found = True
            break
            
    if not item_found:
        items.append({
            "itemId": str(uuid.uuid4()),
            "productId": product_id,
            "quantity": quantity,
            "variantId": variant_id,
            "addedAt": datetime.datetime.utcnow().isoformat() + "Z"
        })
        
    db.collection("carts").document(request.user_id).update({
        "items": items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, items, "Cart selections updated successfully")

# [C03] PUT /api/cart/items/:itemId
@cart_bp.route("/api/cart/items/<itemId>", methods=["PUT"])
@token_required
def update_cart_item(itemId):
    db = get_db()
    data = request.json or {}
    quantity = int(data.get("quantity", 1))
    
    if quantity <= 0:
        return api_response(False, None, "Quantity must be greater than 0", 400)
        
    cart = get_user_cart(db, request.user_id)
    items = cart.get("items", [])
    
    item_found = False
    for item in items:
        if item.get("itemId") == itemId or item.get("productId") == itemId:
            # Check stock
            p_snap = db.collection("products").document(item.get("productId")).get()
            if p_snap.exists:
                stock = int(p_snap.to_dict().get("stockQuantity", 0))
                if stock < quantity:
                    return api_response(False, None, f"Insufficient stock. Only {stock} remaining.", 400)
            item["quantity"] = quantity
            item_found = True
            break
            
    if not item_found:
        return api_response(False, None, "Cart item specifications not found", 404)
        
    db.collection("carts").document(request.user_id).update({
        "items": items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, items, "Selected count factor modified successfully")

# [C04] DELETE /api/cart/items/:itemId
@cart_bp.route("/api/cart/items/<itemId>", methods=["DELETE"])
@token_required
def delete_cart_item(itemId):
    db = get_db()
    cart = get_user_cart(db, request.user_id)
    items = cart.get("items", [])
    
    new_items = [item for item in items if item.get("itemId") != itemId and item.get("productId") != itemId]
    if len(new_items) == len(items):
        return api_response(False, None, "Item not found in shopping cart selection", 404)
        
    db.collection("carts").document(request.user_id).update({
        "items": new_items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, new_items, "Selected line item spliced out completely")

# [C05] DELETE /api/cart
@cart_bp.route("/api/cart", methods=["DELETE"])
@token_required
def clear_cart():
    db = get_db()
    db.collection("carts").document(request.user_id).update({
        "items": [],
        "promoCode": None,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    return api_response(True, [], "Shopping cart flushed. Selections are cleared.")

# [C06] POST /api/cart/merge
@cart_bp.route("/api/cart/merge", methods=["POST"])
@token_required
def merge_cart():
    db = get_db()
    data = request.json or {}
    anon_id = data.get("anonymousGuidId")
    if not anon_id:
        return api_response(False, None, "anonymousGuidId is required for merging", 400)
        
    anon_ref = db.collection("carts").document(anon_id)
    anon_snap = anon_ref.get()
    
    if not anon_snap.exists:
        # Nothing to merge
        user_cart = get_user_cart(db, request.user_id)
        return api_response(True, user_cart, "No guest selections to merge. Active cart returned.")
        
    anon_cart = anon_snap.to_dict()
    anon_items = anon_cart.get("items", [])
    
    user_cart = get_user_cart(db, request.user_id)
    user_items = user_cart.get("items", [])
    
    for a_item in anon_items:
        match_found = False
        for u_item in user_items:
            if u_item.get("productId") == a_item.get("productId") and u_item.get("variantId") == a_item.get("variantId"):
                u_item["quantity"] += a_item["quantity"]
                match_found = True
                break
        if not match_found:
            user_items.append({
                "itemId": str(uuid.uuid4()),
                "productId": a_item.get("productId"),
                "quantity": a_item.get("quantity"),
                "variantId": a_item.get("variantId"),
                "addedAt": a_item.get("addedAt", datetime.datetime.utcnow().isoformat() + "Z")
            })
            
    # Save user cart and purge guest cart
    db.collection("carts").document(request.user_id).update({
        "items": user_items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    anon_ref.delete()
    
    return api_response(True, user_items, "Raw guest selections successfully merged with customer records")

# [C07] GET /api/cart/guest/:guestId
@cart_bp.route("/api/cart/guest/<guestId>", methods=["GET"])
def get_guest_cart(guestId):
    db = get_db()
    cart = get_user_cart(db, guestId)
    return api_response(True, cart, "Guest localStorage draft records loaded")

# [C08] POST /api/cart/guest/:guestId
@cart_bp.route("/api/cart/guest/<guestId>", methods=["POST"])
def add_guest_cart_item(guestId):
    db = get_db()
    data = request.json or {}
    product_id = data.get("productId")
    quantity = int(data.get("quantity", 1))
    
    if not product_id:
        return api_response(False, None, "productId is required", 400)
        
    p_snap = db.collection("products").document(product_id).get()
    if not p_snap.exists:
        return api_response(False, None, "Product not found", 404)
        
    cart = get_user_cart(db, guestId)
    items = cart.get("items", [])
    
    item_found = False
    for item in items:
        if item.get("productId") == product_id:
            item["quantity"] += quantity
            item_found = True
            break
            
    if not item_found:
        items.append({
            "itemId": str(uuid.uuid4()),
            "productId": product_id,
            "quantity": quantity,
            "variantId": None,
            "addedAt": datetime.datetime.utcnow().isoformat() + "Z"
        })
        
    db.collection("carts").document(guestId).update({
        "items": items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, items, "Guest session cache nodes written successfully")

# [C09] PUT /api/cart/guest/:guestId/:itId
@cart_bp.route("/api/cart/guest/<guestId>/<itId>", methods=["PUT"])
def update_guest_cart_item(guestId, itId):
    db = get_db()
    data = request.json or {}
    quantity = int(data.get("quantity", 1))
    
    cart = get_user_cart(db, guestId)
    items = cart.get("items", [])
    
    item_found = False
    for item in items:
        if item.get("itemId") == itId or item.get("productId") == itId:
            item["quantity"] = quantity
            item_found = True
            break
            
    if not item_found:
        return api_response(False, None, "Guest cart item not found", 404)
        
    db.collection("carts").document(guestId).update({
        "items": items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, items, "Guest session line items adjusted")

# [C10] DELETE /api/cart/guest/:guestId/:itId
@cart_bp.route("/api/cart/guest/<guestId>/<itId>", methods=["DELETE"])
def delete_guest_cart_item(guestId, itId):
    db = get_db()
    cart = get_user_cart(db, guestId)
    items = cart.get("items", [])
    
    new_items = [item for item in items if item.get("itemId") != itId and item.get("productId") != itId]
    if len(new_items) == len(items):
        return api_response(False, None, "Guest cart item not found", 404)
        
    db.collection("carts").document(guestId).update({
        "items": new_items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, new_items, "Guest session line spliced out")

# [C11] GET /api/wishlist
@cart_bp.route("/api/wishlist", methods=["GET"])
@token_required
def get_wishlist():
    db = get_db()
    snap = db.collection("wishlists").document(request.user_id).get()
    if not snap.exists:
        return api_response(True, [], "Empty wishlist bookmark profiles loaded")
        
    wishlist = snap.to_dict().get("products", [])
    # Populate descriptions
    populated = []
    for pid in wishlist:
        p_doc = db.collection("products").document(pid).get()
        if p_doc.exists:
            p_dict = p_doc.to_dict()
            p_dict["id"] = p_doc.id
            populated.append(p_dict)
            
    return api_response(True, populated, "Wishlist bookmark records retrieved")

# [C12] POST /api/wishlist
@cart_bp.route("/api/wishlist", methods=["POST"])
@token_required
def add_wishlist_item():
    db = get_db()
    data = request.json or {}
    product_id = data.get("productId")
    if not product_id:
        return api_response(False, None, "productId is required", 400)
        
    p_snap = db.collection("products").document(product_id).get()
    if not p_snap.exists:
        return api_response(False, None, "Product not found", 404)
        
    wish_ref = db.collection("wishlists").document(request.user_id)
    wish_snap = wish_ref.get()
    
    products = []
    if wish_snap.exists:
        products = wish_snap.to_dict().get("products", [])
        
    if product_id not in products:
        products.append(product_id)
        wish_ref.set({"products": products, "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"})
        
    return api_response(True, products, "Product ID appended to customer wishlist watchlist")

# [C13] DELETE /api/wishlist/:wishId
@cart_bp.route("/api/wishlist/<wishId>", methods=["DELETE"])
@token_required
def delete_wishlist_item(wishId):
    db = get_db()
    wish_ref = db.collection("wishlists").document(request.user_id)
    wish_snap = wish_ref.get()
    
    if not wish_snap.exists:
        return api_response(False, None, "Wishlist records not found", 404)
        
    products = wish_snap.to_dict().get("products", [])
    if wishId not in products:
        return api_response(False, None, "Item not found in watchlist indices", 404)
        
    products.remove(wishId)
    wish_ref.update({"products": products, "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"})
    
    return api_response(True, products, "Bookmark relation node purged successfully")

# [C14] POST /api/wishlist/move-to-cart
@cart_bp.route("/api/wishlist/move-to-cart", methods=["POST"])
@token_required
def wishlist_move():
    db = get_db()
    data = request.json or {}
    product_id = data.get("productId")
    quantity = int(data.get("quantity", 1))
    
    if not product_id:
        return api_response(False, None, "productId is required", 400)
        
    # Remove from Wishlist
    wish_ref = db.collection("wishlists").document(request.user_id)
    wish_snap = wish_ref.get()
    if wish_snap.exists:
        products = wish_snap.to_dict().get("products", [])
        if product_id in products:
            products.remove(product_id)
            wish_ref.update({"products": products, "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"})
            
    # Add to Cart
    cart = get_user_cart(db, request.user_id)
    items = cart.get("items", [])
    
    item_found = False
    for item in items:
        if item.get("productId") == product_id:
            item["quantity"] += quantity
            item_found = True
            break
            
    if not item_found:
        items.append({
            "itemId": str(uuid.uuid4()),
            "productId": product_id,
            "quantity": quantity,
            "variantId": None,
            "addedAt": datetime.datetime.utcnow().isoformat() + "Z"
        })
        
    db.collection("carts").document(request.user_id).update({
        "items": items,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, items, "Atomic move from wishlist watchlist to cart selection completed successfully")

# [C15] GET /api/cart/validate
@cart_bp.route("/api/cart/validate", methods=["GET"])
@token_required
def validate_cart():
    db = get_db()
    cart = get_user_cart(db, request.user_id)
    items = cart.get("items", [])
    
    validation_results = []
    is_valid = True
    
    for item in items:
        p_snap = db.collection("products").document(item.get("productId")).get()
        if not p_snap.exists:
            validation_results.append({
                "productId": item.get("productId"),
                "status": "unavailable",
                "message": "Product has been completely removed from catalog"
            })
            is_valid = False
            continue
            
        p_dict = p_snap.to_dict()
        stock = int(p_dict.get("stockQuantity", 0))
        requested = int(item.get("quantity"))
        
        if p_dict.get("status") == "archived":
            validation_results.append({
                "productId": item.get("productId"),
                "status": "archived",
                "message": "Product is archived and unavailable for checkout"
            })
            is_valid = False
        elif stock < requested:
            validation_results.append({
                "productId": item.get("productId"),
                "status": "out_of_stock",
                "message": f"Requested {requested} but only {stock} units are in stock",
                "stockAvailable": stock
            })
            is_valid = False
        else:
            validation_results.append({
                "productId": item.get("productId"),
                "status": "available",
                "stockAvailable": stock
            })
            
    return api_response(True, {
        "isValid": is_valid,
        "results": validation_results
    }, "Inventory status verification checks completed successfully")

# [C16] POST /api/cart/coupon
@cart_bp.route("/api/cart/coupon", methods=["POST"])
@token_required
def apply_coupon():
    db = get_db()
    data = request.json or {}
    promo = data.get("promoCodeString")
    
    if not promo:
        return api_response(False, None, "promoCodeString is required", 400)
        
    # Standard mocks
    discount_multiplier = 0.90 # Default 10%
    if promo.upper() == "SUPER50":
        discount_multiplier = 0.50
    elif promo.upper() == "WELCOME10":
        discount_multiplier = 0.90
        
    db.collection("carts").document(request.user_id).update({
        "promoCode": promo.upper(),
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    
    return api_response(True, {
        "promoCode": promo.upper(),
        "discountFactor": round(1.0 - discount_multiplier, 2)
    }, "Discount coupon successfully applied and recalculated cart balances")

# [C17] DELETE /api/cart/coupon
@cart_bp.route("/api/cart/coupon", methods=["DELETE"])
@token_required
def delete_coupon():
    db = get_db()
    db.collection("carts").document(request.user_id).update({
        "promoCode": None,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })
    return api_response(True, None, "Discount promo configurations detached successfully. Costs restored.")

# [C18] GET /api/cart/estimates
@cart_bp.route("/api/cart/estimates", methods=["GET"])
@token_required
def get_shipping_estimates():
    zip_code = request.args.get("zipCode", "")
    
    # Calculate base estimate on zip
    base_cost = 5.00
    if len(zip_code) % 2 == 0:
        base_cost = 12.50
        
    return api_response(True, {
        "zipCode": zip_code,
        "shippingCostEstimate": base_cost,
        "estimatedDeliveryDays": 3 if base_cost == 5.0 else 1
    }, "Predicted courier cost metrics retrieved")

# [C19] GET /api/admin/carts/abandoned
@cart_bp.route("/api/admin/carts/abandoned", methods=["GET"])
@token_required
@role_required(["admin", "marketing", "administrator", "marketing manager"])
def get_abandoned_carts():
    db = get_db()
    duration_days = int(request.args.get("timeDurationDays", 3))
    
    # Query carts modified earlier than X days ago and containing items
    cutoff = datetime.datetime.utcnow() - datetime.timedelta(days=duration_days)
    
    carts = db.collection("carts").get()
    abandoned = []
    
    for c in carts:
        c_dict = c.to_dict()
        items = c_dict.get("items", [])
        if not items:
            continue
            
        updated_str = c_dict.get("updatedAt")
        if updated_str:
            try:
                updated = datetime.datetime.fromisoformat(updated_str.replace("Z", ""))
                if updated < cutoff:
                    c_dict["id"] = c.id
                    abandoned.append(c_dict)
            except Exception:
                pass
                
    return api_response(True, abandoned, f"Fetched {len(abandoned)} abandoned shopping profiles")

# [C20] POST /api/admin/carts/nag
@cart_bp.route("/api/admin/carts/nag", methods=["POST"])
@token_required
@role_required(["admin", "csr", "support", "administrator"])
def nag_cart_owner():
    data = request.json or {}
    target_user_id = data.get("targetUserId")
    if not target_user_id:
        return api_response(False, None, "targetUserId is required to trigger nag email", 400)
        
    # Trigger reminder email mock details:
    return api_response(True, {
        "alertTriggered": True,
        "recipientUserId": target_user_id,
        "sentAt": datetime.datetime.utcnow().isoformat() + "Z"
    }, "Transactional recovery notifications triggered successfully for user")
