import uuid
import datetime
import re
from flask import Blueprint, request
from modules.utils import (
    get_db, api_response, token_required, role_required
)

inventory_bp = Blueprint("inventory", __name__)

# Helper to log mutations if needed, or maintain consistency
def log_inventory_mutation(db, product_id, action, detail):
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

# Helper to parse shelf locations for routing distance sorting
def parse_shelf_location(loc):
    if not loc or not isinstance(loc, str):
        return (2, "", 0)  # Non-mapped slots go to the end
    
    # Matches Aisle letters followed by Bin digits (e.g., A1, B12, AisleA1)
    match = re.match(r"^([A-Za-z\s]+)(\d+)$", loc.strip())
    if match:
        aisle = match.group(1).strip().upper()
        bin_num = int(match.group(2))
        return (0, aisle, bin_num)
    return (1, loc.strip().upper(), 0)

# [M01] GET /api/python/products
@inventory_bp.route("/api/python/products", methods=["GET"])
def get_python_products():
    db = get_db()
    shelf_filter = request.args.get("shelfLocation")
    search_filter = request.args.get("search", "").lower()
    limit = int(request.args.get("limit", 50))
    offset = int(request.args.get("offset", 0))

    docs = db.collection("products").where("status", "!=", "archived").get()
    products = []

    for doc in docs:
        p = doc.to_dict()
        p["id"] = doc.id

        # Enrich with active physical storage shelf indices in metadata
        shelf = p.get("shelfLocation")
        if "metadata" not in p or not isinstance(p["metadata"], dict):
            p["metadata"] = {}
        p["metadata"]["shelfLocation"] = shelf

        # Apply filter by shelfLocation
        if shelf_filter and shelf != shelf_filter:
            continue

        # Apply search filter
        if search_filter:
            name = p.get("name", "").lower()
            desc = p.get("description", "").lower()
            if search_filter not in name and search_filter not in desc:
                continue

        products.append(p)

    # Paginate
    paginated = products[offset : offset + limit]
    return api_response(True, paginated, f"Loaded {len(paginated)} enriched catalog items")

# [M02] POST /api/python/products/shelf
@inventory_bp.route("/api/python/products/shelf", methods=["POST"])
@token_required
@role_required(["admin", "store administrator", "manager", "warehouse operator", "administrator"])
def bind_product_shelf():
    db = get_db()
    data = request.json or {}
    product_id = data.get("productId")
    shelf_location = data.get("shelfLocation")

    if not product_id or not shelf_location:
        return api_response(False, None, "productId and shelfLocation are required", 400)

    p_ref = db.collection("products").document(product_id)
    p_snap = p_ref.get()
    if not p_snap.exists:
        return api_response(False, None, "Product specifications not found", 404)

    p_ref.update({
        "shelfLocation": shelf_location,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })

    log_inventory_mutation(db, product_id, "SHELF_BIND", f"Bound to shelf slot: {shelf_location}")

    return api_response(True, {
        "productId": product_id,
        "shelfLocation": shelf_location
    }, "Persistent shelf code coordinate bound to product document successfully")

# [M03] POST /api/python/products/shelf/bulk
@inventory_bp.route("/api/python/products/shelf/bulk", methods=["POST"])
@token_required
@role_required(["admin", "store administrator", "warehouse lead coordinator", "administrator"])
def bulk_bind_product_shelves():
    db = get_db()
    data = request.json or {}
    mappings = data.get("mappings")

    if not isinstance(mappings, list):
        return api_response(False, None, "mappings array is required", 400)

    updated_count = 0
    for item in mappings:
        product_id = item.get("productId")
        shelf_location = item.get("shelfLocation")
        if not product_id or not shelf_location:
            continue

        p_ref = db.collection("products").document(product_id)
        if p_ref.get().exists:
            p_ref.update({
                "shelfLocation": shelf_location,
                "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
            })
            log_inventory_mutation(db, product_id, "SHELF_BULK_BIND", f"Bulk bound to shelf slot: {shelf_location}")
            updated_count += 1

    return api_response(True, {
        "updatedCount": updated_count
    }, f"Rapid batch updates mapping completed. Mapped {updated_count} products.")

# [M04] DELETE /api/python/products/shelf/:productId
@inventory_bp.route("/api/python/products/shelf/<productId>", methods=["DELETE"])
@token_required
@role_required(["admin", "store administrator", "warehouse coordinator", "administrator"])
def clear_product_shelf(productId):
    db = get_db()
    p_ref = db.collection("products").document(productId)
    p_snap = p_ref.get()
    if not p_snap.exists:
        return api_response(False, None, "Product specifications not found", 404)

    p_ref.update({
        "shelfLocation": None,
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })

    log_inventory_mutation(db, productId, "SHELF_CLEAR", "Cleared shelf mapping coordinate")

    return api_response(True, None, "Physical shelf slot mapping associated with target product cleared successfully")

# [M05] GET /api/python/logistics/warehouse/zones
@inventory_bp.route("/api/python/logistics/warehouse/zones", methods=["GET"])
@token_required
@role_required(["admin", "logistics manager", "warehouse operator", "administrator"])
def get_warehouse_zones():
    db = get_db()
    docs = db.collection("warehouse_zones").get()
    zones = []
    for doc in docs:
        z = doc.to_dict()
        z["id"] = doc.id
        zones.append(z)

    # Fallback default seed configuration if collection is empty
    if not zones:
        zones = [
            {
                "zoneId": "zone-a",
                "zoneName": "Aisle A",
                "bins": ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10"],
                "coordinates": {"x": 10, "y": 20}
            },
            {
                "zoneId": "zone-b",
                "zoneName": "Aisle B",
                "bins": ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10"],
                "coordinates": {"x": 30, "y": 20}
            },
            {
                "zoneId": "zone-c",
                "zoneName": "Aisle C",
                "bins": ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10"],
                "coordinates": {"x": 50, "y": 20}
            }
        ]
        # Seed the collection for persistence
        for z in zones:
            db.collection("warehouse_zones").document(z["zoneId"]).set(z)

    return api_response(True, zones, "Physical warehouse zones visual map configurations loaded")

# [M06] GET /api/python/analytics/shelves
@inventory_bp.route("/api/python/analytics/shelves", methods=["GET"])
@token_required
@role_required(["admin", "business analyst", "warehouse coordinator", "administrator"])
def get_shelves_analytics():
    db = get_db()
    
    # 1. Fetch layout definition to know total capacity
    zones_docs = db.collection("warehouse_zones").get()
    all_bays = set()
    if zones_docs:
        for doc in zones_docs:
            for bin_name in doc.to_dict().get("bins", []):
                all_bays.add(bin_name)
    else:
        # Default bays
        for aisle in ["A", "B", "C"]:
            for num in range(1, 11):
                all_bays.add(f"{aisle}{num}")

    total_capacity = len(all_bays) if all_bays else 30

    # 2. Query active products to check occupied slots and busiest racks
    products_docs = db.collection("products").where("status", "!=", "archived").get()
    
    occupied_slots = set()
    aisle_counts = {}
    aisle_stock = {}

    for doc in products_docs:
        p = doc.to_dict()
        shelf = p.get("shelfLocation")
        if shelf:
            occupied_slots.add(shelf)
            
            # Group by Aisle for busiest racks analytics
            # e.g., 'A1' -> 'Aisle A'
            parsed = parse_shelf_location(shelf)
            if parsed[0] == 0:
                aisle_name = f"Aisle {parsed[1]}"
            else:
                aisle_name = "Other Aisle"
                
            aisle_counts[aisle_name] = aisle_counts.get(aisle_name, 0) + 1
            aisle_stock[aisle_name] = aisle_stock.get(aisle_name, 0) + int(p.get("stockQuantity", 0))

    # Calculate utilization
    occupied_count = len(occupied_slots)
    utilization = round((occupied_count / total_capacity) * 100, 2) if total_capacity > 0 else 0.0

    # Compile busiest racks (sorted by stock volume, then product counts)
    busiest_racks = []
    for aisle in sorted(list(set(list(aisle_counts.keys()) + list(aisle_stock.keys())))):
        busiest_racks.append({
            "rack": aisle,
            "uniqueProductsCount": aisle_counts.get(aisle, 0),
            "totalStockVolume": aisle_stock.get(aisle, 0)
        })
    busiest_racks.sort(key=lambda x: (x["totalStockVolume"], x["uniqueProductsCount"]), reverse=True)

    # Empty slots are those in all_bays that are not occupied
    empty_slots = sorted(list(all_bays - occupied_slots))

    analytics = {
        "spaceUtilizationPercentage": utilization,
        "occupiedSlotsCount": occupied_count,
        "totalSlotsCount": total_capacity,
        "busiestRacks": busiest_racks,
        "emptySlots": empty_slots
    }

    return api_response(True, analytics, "Real-time physical spatial shelf analytics compiled successfully")

# [M07] GET /api/python/logistics/warehouse/low-stock-bypath
@inventory_bp.route("/api/python/logistics/warehouse/low-stock-bypath", methods=["GET"])
@token_required
@role_required(["admin", "logistics specialist", "picking staff", "administrator"])
def get_low_stock_bypath():
    db = get_db()
    threshold = int(request.args.get("threshold", 10))

    docs = db.collection("products").where("stockQuantity", "<", threshold).where("status", "!=", "archived").get()
    items = []
    for doc in docs:
        p = doc.to_dict()
        p["id"] = doc.id
        items.append(p)

    # Sequence based on shortest physical routing distance (alphanumeric shelf location sorting)
    items.sort(key=lambda x: parse_shelf_location(x.get("shelfLocation")))

    return api_response(True, items, f"Found {len(items)} items below threshold, sequenced by picking path")

# [M08] POST /api/python/logistics/picking-waves/generate
@inventory_bp.route("/api/python/logistics/picking-waves/generate", methods=["POST"])
@token_required
@role_required(["admin", "warehouse operator lead", "administrator"])
def generate_picking_waves():
    db = get_db()
    data = request.json or {}
    batch_size_limit = int(data.get("batchSizeLimit", 5))

    if batch_size_limit <= 0:
        batch_size_limit = 5

    # 1. Fetch pending shipments (status 'Manifested' and no waveId assigned)
    shipments_docs = db.collection("shipments").where("status", "==", "Manifested").get()
    pending_items = []

    for doc in shipments_docs:
        s = doc.to_dict()
        s["id"] = doc.id
        if not s.get("waveId"):
            pending_items.append({"type": "shipment", "data": s, "id": doc.id, "orderId": s.get("orderId")})

    # 2. If no shipments, fallback to pending/processing orders directly (status 'Processing' and no waveId assigned)
    if not pending_items:
        orders_docs = db.collection("orders").where("status", "==", "Processing").get()
        for doc in orders_docs:
            o = doc.to_dict()
            o["id"] = doc.id
            if not o.get("waveId"):
                pending_items.append({"type": "order", "data": o, "id": doc.id, "orderId": doc.id})

    if not pending_items:
        return api_response(True, [], "No pending shipping transactions available for pick bundling")

    # 3. For each pending shipment/order, resolve its items list and map product shelf locations
    enriched_items = []
    for item in pending_items:
        order_id = item["orderId"]
        ord_doc = db.collection("orders").document(order_id).get()
        
        item_products = []
        if ord_doc.exists:
            order_data = ord_doc.to_dict()
            order_items = order_data.get("items", [])
            for ord_item in order_items:
                pid = ord_item.get("productId")
                qty = int(ord_item.get("quantity", 1))
                
                # Fetch product details for shelf location
                p_doc = db.collection("products").document(pid).get()
                if p_doc.exists:
                    p_data = p_doc.to_dict()
                    shelf = p_data.get("shelfLocation")
                    name = p_data.get("name", "Unknown Product")
                else:
                    shelf = None
                    name = "Unknown Product"
                
                item_products.append({
                    "productId": pid,
                    "productName": name,
                    "quantity": qty,
                    "shelfLocation": shelf
                })

        item["products"] = item_products
        
        # Determine sorting coordinate (first item's shelf location or lowest coordinate)
        valid_shelves = [p["shelfLocation"] for p in item_products if p["shelfLocation"]]
        if valid_shelves:
            sorted_shelves = sorted(valid_shelves, key=parse_shelf_location)
            item["primaryShelfSortKey"] = parse_shelf_location(sorted_shelves[0])
        else:
            item["primaryShelfSortKey"] = (2, "", 0)  # Unassigned at the end

        enriched_items.append(item)

    # 4. Sort packages based on proximity (primary shelf location)
    enriched_items.sort(key=lambda x: x["primaryShelfSortKey"])

    # 5. Group into waves (chunks of size batch_size_limit)
    waves = []
    for i in range(0, len(enriched_items), batch_size_limit):
        chunk = enriched_items[i : i + batch_size_limit]
        wave_id = f"WAVE-{int(datetime.datetime.utcnow().timestamp())}-{str(uuid.uuid4())[:8]}"
        
        # Consolidate picking items and sort by shelf location
        consolidated_picks = {}
        shipment_ids = []
        order_ids = []
        
        for item in chunk:
            if item["type"] == "shipment":
                shipment_ids.append(item["id"])
            if item["orderId"]:
                order_ids.append(item["orderId"])
                
            for p in item["products"]:
                pid = p["productId"]
                if pid in consolidated_picks:
                    consolidated_picks[pid]["quantity"] += p["quantity"]
                else:
                    consolidated_picks[pid] = {
                        "productId": pid,
                        "productName": p["productName"],
                        "quantity": p["quantity"],
                        "shelfLocation": p["shelfLocation"],
                        "status": "pending"
                    }
                    
        sorted_itinerary = sorted(consolidated_picks.values(), key=lambda x: parse_shelf_location(x["shelfLocation"]))
        
        wave_doc = {
            "waveId": wave_id,
            "status": "Generated",
            "shipmentIds": shipment_ids,
            "orderIds": list(set(order_ids)),
            "itinerary": sorted_itinerary,
            "createdAt": datetime.datetime.utcnow().isoformat() + "Z",
            "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
        }
        
        # Persist wave in DB
        db.collection("picking_waves").document(wave_id).set(wave_doc)
        
        # Update associated shipments and orders
        for item in chunk:
            if item["type"] == "shipment":
                db.collection("shipments").document(item["id"]).update({
                    "waveId": wave_id,
                    "status": "Picking"
                })
            else:
                db.collection("orders").document(item["id"]).update({
                    "waveId": wave_id
                })
                
        waves.append(wave_doc)

    return api_response(True, waves, f"Successfully generated {len(waves)} picking waves optimized by proximity")

# [M09] GET /api/python/logistics/picking-waves/:waveId
@inventory_bp.route("/api/python/logistics/picking-waves/<waveId>", methods=["GET"])
@token_required
@role_required(["admin", "logistics ground picker", "administrator"])
def get_picking_wave(waveId):
    db = get_db()
    w_snap = db.collection("picking_waves").document(waveId).get()
    if not w_snap.exists:
        return api_response(False, None, "Picking wave not found", 404)
        
    w = w_snap.to_dict()
    return api_response(True, w, "Picking wave itinerary and shipment details loaded")

# [M10] POST /api/python/logistics/picking-waves/:waveId/complete
@inventory_bp.route("/api/python/logistics/picking-waves/<waveId>/complete", methods=["POST"])
@token_required
@role_required(["admin", "logistics ground picker", "administrator"])
def complete_picking_wave(waveId):
    db = get_db()
    w_ref = db.collection("picking_waves").document(waveId)
    w_snap = w_ref.get()
    if not w_snap.exists:
        return api_response(False, None, "Picking wave not found", 404)

    data = request.json or {}
    picker_notes = data.get("pickerNotes", "")

    w_ref.update({
        "status": "Completed",
        "pickerNotes": picker_notes,
        "completedAt": datetime.datetime.utcnow().isoformat() + "Z",
        "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
    })

    wave_data = w_snap.to_dict()
    shipment_ids = wave_data.get("shipmentIds", [])
    order_ids = wave_data.get("orderIds", [])

    # Transition status of shipments to Packed/Picked or append checkpoints
    for sid in shipment_ids:
        s_ref = db.collection("shipments").document(sid)
        s_snap = s_ref.get()
        if s_snap.exists:
            s_data = s_snap.to_dict()
            history = s_data.get("trackingHistory", [])
            checkpoint = {
                "status": "Picked",
                "location": "Warehouse Sorting Facility",
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
                "notes": f"Picked in wave {waveId}. Picker Notes: {picker_notes}"
            }
            history.append(checkpoint)
            s_ref.update({
                "status": "Picked",
                "trackingHistory": history,
                "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
            })

    # Transition order status or add timeline events
    for oid in order_ids:
        o_ref = db.collection("orders").document(oid)
        o_snap = o_ref.get()
        if o_snap.exists:
            o_data = o_snap.to_dict()
            events = o_data.get("timelineEvents", [])
            events.append({
                "event": f"Items picked in picking wave {waveId}. Notes: {picker_notes}",
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
                "staffId": request.user_id
            })
            o_ref.update({
                "timelineEvents": events,
                "updatedAt": datetime.datetime.utcnow().isoformat() + "Z"
            })

    return api_response(True, {
        "waveId": waveId,
        "status": "Completed"
    }, "Picking wave completed. Central packing terminals notified.")
