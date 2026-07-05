import json
import uuid
import sys
import os
import datetime

# Ensure local directories are in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# -----------------------------
# HIGH-FIDELITY IN-MEMORY FIRESTORE MOCK
# -----------------------------
class MockDocumentReference:
    def __init__(self, doc_id, data=None):
        self.id = doc_id
        self._data = data or {}
        self.exists = data is not None

    def get(self):
        return self

    def to_dict(self):
        return self._data.copy()

    def set(self, data):
        self._data = data.copy()
        self.exists = True
        return self

    def update(self, data):
        self._data.update(data)
        return self

    def delete(self):
        self.exists = False
        self._data = {}
        return self
        
    def collection(self, name):
        sub_key = f"sub_{self.id}_{name}"
        if sub_key not in MOCK_DB_STORE:
            MOCK_DB_STORE[sub_key] = MockCollectionReference(name)
        return MOCK_DB_STORE[sub_key]

class MockCollectionReference:
    def __init__(self, name):
        self.name = name
        self._docs = {}

    def document(self, doc_id):
        if doc_id not in self._docs:
            self._docs[doc_id] = MockDocumentReference(doc_id)
        return self._docs[doc_id]

    def add(self, data):
        doc_id = str(uuid.uuid4())
        ref = MockDocumentReference(doc_id, data)
        self._docs[doc_id] = ref
        return (None, ref)

    def where(self, field, op, val):
        filtered = MockCollectionReference(self.name)
        for doc_id, doc in self._docs.items():
            if not doc.exists:
                continue
            val_in_doc = doc._data.get(field)
            
            matched = False
            if op == "==" and val_in_doc == val:
                matched = True
            elif op == "!=" and val_in_doc != val:
                matched = True
            elif op == ">" and val_in_doc is not None and val_in_doc > val:
                matched = True
            elif op == "<" and val_in_doc is not None and val_in_doc < val:
                matched = True
            elif op == "array_contains" and isinstance(val_in_doc, list) and val in val_in_doc:
                matched = True
                
            if matched:
                filtered._docs[doc_id] = doc
        return filtered

    def limit(self, num):
        filtered = MockCollectionReference(self.name)
        count = 0
        for doc_id, doc in self._docs.items():
            if count >= num:
                break
            if doc.exists:
                filtered._docs[doc_id] = doc
                count += 1
        return filtered

    def offset(self, num):
        return self

    def order_by(self, field, direction=None):
        return self

    def get(self):
        return [doc for doc in self._docs.values() if doc.exists]

    def stream(self):
        return self.get()

MOCK_DB_STORE = {}

class MockFirestoreClient:
    def collection(self, name):
        if name not in MOCK_DB_STORE:
            MOCK_DB_STORE[name] = MockCollectionReference(name)
        return MOCK_DB_STORE[name]

# Mocking database instantiation in modules
import modules.utils
mock_client = MockFirestoreClient()
modules.utils.get_db = lambda: mock_client

# -----------------------------
# RUN FLASK APP TESTS
# -----------------------------
from main import app
from modules.utils import generate_tokens

def run_tests():
    print("=" * 60)
    print("     MODULE M: PHYSICAL SHELF & INVENTORY MANAGEMENT TESTS")
    print("=" * 60)
    
    client = app.test_client()
    tests_count = 0
    passed_count = 0
    
    def assert_response_schema(res_data, endpoint_name, expected_status=200):
        nonlocal tests_count, passed_count
        tests_count += 1
        print(f"Testing {endpoint_name}... ", end="")
        try:
            assert isinstance(res_data, dict), "Response is not a JSON object"
            assert "success" in res_data, "Key 'success' missing from response"
            assert "data" in res_data, "Key 'data' missing from response"
            assert "message" in res_data, "Key 'message' missing from response"
            assert isinstance(res_data["success"], bool), "'success' is not a boolean"
            passed_count += 1
            print("PASSED")
        except AssertionError as e:
            print(f"FAILED: {e}")
            print(f"Response: {res_data}")

    # Initialize sample seed products in mock database
    prod_ref = mock_client.collection("products")
    p1_id = "test-prod-1"
    prod_ref.document(p1_id).set({
        "sku": "SKU-BACKPACK-001",
        "name": "Waterproof Backpack",
        "description": "Premium waterproof camping backpack",
        "categories": ["outdoors", "featured"],
        "price": 89.99,
        "stockQuantity": 25,
        "status": "active",
        "imageUrl": [],
        "isFeatured": True,
        "discountPercentage": 0,
        "discountExpiry": None,
        "shelfLocation": "A1"
    })

    p2_id = "test-prod-2"
    prod_ref.document(p2_id).set({
        "sku": "SKU-TENT-002",
        "name": "2-Person Camping Tent",
        "description": "Easy setup lightweight dome tent",
        "categories": ["outdoors"],
        "price": 129.99,
        "stockQuantity": 4, # Low stock
        "status": "active",
        "imageUrl": [],
        "isFeatured": False,
        "discountPercentage": 0,
        "discountExpiry": None,
        "shelfLocation": "B3"
    })

    p3_id = "test-prod-3"
    prod_ref.document(p3_id).set({
        "sku": "SKU-BOTTLE-003",
        "name": "Thermal Water Bottle",
        "description": "Insulated stainless steel bottle",
        "categories": ["accessories"],
        "price": 19.99,
        "stockQuantity": 3, # Low stock, no shelf Location initially
        "status": "active",
        "imageUrl": [],
        "isFeatured": False,
        "discountPercentage": 0,
        "discountExpiry": None
    })

    # Register user and get token
    res = client.post("/api/auth/register", json={
        "email": "picker@ordermanager.com",
        "password": "securepassword",
        "fullName": "Picker Staff",
        "phone": "+919876543210"
    })
    res_data = json.loads(res.data)
    user_id = res_data["data"]["id"]

    def get_headers_for_role(role):
        access_token, _ = generate_tokens(user_id, role)
        return {"Authorization": f"Bearer {access_token}"}

    # -------------------------------------------------------------------------
    # [M01] GET /api/python/products (Public)
    # -------------------------------------------------------------------------
    res = client.get("/api/python/products")
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M01] GET /api/python/products")
    # Verify metadata shelfLocation is enriched
    assert any(p["id"] == "test-prod-1" and p["metadata"]["shelfLocation"] == "A1" for p in res_data["data"]), "M01 failed to enrich shelfLocation in metadata"
    
    # Verify filtering
    res_filt = client.get("/api/python/products?shelfLocation=B3")
    res_filt_data = json.loads(res_filt.data)
    assert len(res_filt_data["data"]) == 1 and res_filt_data["data"][0]["id"] == "test-prod-2", "M01 shelfLocation filtering failed"

    # -------------------------------------------------------------------------
    # [M02] POST /api/python/products/shelf (Authorized Roles)
    # -------------------------------------------------------------------------
    res = client.post("/api/python/products/shelf", headers=get_headers_for_role("customer"), json={"productId": p3_id, "shelfLocation": "C5"})
    assert res.status_code == 403, "M02 role check failed (unauthorized allowed)"

    res = client.post("/api/python/products/shelf", headers=get_headers_for_role("warehouse operator"), json={"productId": p3_id, "shelfLocation": "C5"})
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M02] POST /api/python/products/shelf")
    assert mock_client.collection("products").document(p3_id).get().to_dict().get("shelfLocation") == "C5", "M02 failed to bind shelf"

    # -------------------------------------------------------------------------
    # [M03] POST /api/python/products/shelf/bulk
    # -------------------------------------------------------------------------
    res = client.post("/api/python/products/shelf/bulk", headers=get_headers_for_role("customer"), json={"mappings": [{"productId": p1_id, "shelfLocation": "A2"}]})
    assert res.status_code == 403, "M03 role check failed (unauthorized allowed)"

    res = client.post("/api/python/products/shelf/bulk", headers=get_headers_for_role("warehouse lead coordinator"), json={
        "mappings": [
            {"productId": p1_id, "shelfLocation": "A2"},
            {"productId": p2_id, "shelfLocation": "B5"}
        ]
    })
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M03] POST /api/python/products/shelf/bulk")
    assert mock_client.collection("products").document(p1_id).get().to_dict().get("shelfLocation") == "A2", "M03 bulk mapping failed for prod 1"
    assert mock_client.collection("products").document(p2_id).get().to_dict().get("shelfLocation") == "B5", "M03 bulk mapping failed for prod 2"

    # -------------------------------------------------------------------------
    # [M04] DELETE /api/python/products/shelf/:productId
    # -------------------------------------------------------------------------
    res = client.delete(f"/api/python/products/shelf/{p1_id}", headers=get_headers_for_role("customer"))
    assert res.status_code == 403, "M04 role check failed (unauthorized allowed)"

    res = client.delete(f"/api/python/products/shelf/{p1_id}", headers=get_headers_for_role("warehouse coordinator"))
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M04] DELETE /api/python/products/shelf/:productId")
    assert mock_client.collection("products").document(p1_id).get().to_dict().get("shelfLocation") is None, "M04 failed to clear shelf mapping"

    # Restore p1's shelf to A1 for subsequent tests
    mock_client.collection("products").document(p1_id).update({"shelfLocation": "A1"})

    # -------------------------------------------------------------------------
    # [M05] GET /api/python/logistics/warehouse/zones
    # -------------------------------------------------------------------------
    res = client.get("/api/python/logistics/warehouse/zones", headers=get_headers_for_role("customer"))
    assert res.status_code == 403, "M05 role check failed (unauthorized allowed)"

    res = client.get("/api/python/logistics/warehouse/zones", headers=get_headers_for_role("logistics manager"))
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M05] GET /api/python/logistics/warehouse/zones")
    assert len(res_data["data"]) >= 3, "M05 failed to return correct seed warehouse zones count"

    # -------------------------------------------------------------------------
    # [M06] GET /api/python/analytics/shelves
    # -------------------------------------------------------------------------
    res = client.get("/api/python/analytics/shelves", headers=get_headers_for_role("customer"))
    assert res.status_code == 403, "M06 role check failed"

    res = client.get("/api/python/analytics/shelves", headers=get_headers_for_role("business analyst"))
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M06] GET /api/python/analytics/shelves")
    assert "spaceUtilizationPercentage" in res_data["data"], "M06 response missing spaceUtilizationPercentage"
    assert "busiestRacks" in res_data["data"], "M06 response missing busiestRacks"
    assert "emptySlots" in res_data["data"], "M06 response missing emptySlots"

    # -------------------------------------------------------------------------
    # [M07] GET /api/python/logistics/warehouse/low-stock-bypath
    # -------------------------------------------------------------------------
    res = client.get("/api/python/logistics/warehouse/low-stock-bypath", headers=get_headers_for_role("customer"))
    assert res.status_code == 403, "M07 role check failed"

    res = client.get("/api/python/logistics/warehouse/low-stock-bypath?threshold=10", headers=get_headers_for_role("picking staff"))
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M07] GET /api/python/logistics/warehouse/low-stock-bypath")
    # p2 and p3 are low stock (4 and 3 respectively).
    # Since p2's shelf is B5 (restored from bulk update test) and p3's shelf is C5 (bind shelf test), sorting should put B5 before C5.
    assert len(res_data["data"]) == 2, "M07 failed to retrieve correct low-stock products count"
    assert res_data["data"][0]["id"] == p2_id, "M07 path sequencing failed (wrong first item)"

    # -------------------------------------------------------------------------
    # [M08] POST /api/python/logistics/picking-waves/generate
    # -------------------------------------------------------------------------
    # Let's seed a pending shipment and order in the DB
    order_id = "test-order-abc"
    mock_client.collection("orders").document(order_id).set({
        "status": "Processing",
        "items": [
            {"productId": p1_id, "quantity": 2},
            {"productId": p2_id, "quantity": 1}
        ]
    })
    shipment_id = "test-shipment-xyz"
    mock_client.collection("shipments").document(shipment_id).set({
        "orderId": order_id,
        "status": "Manifested",
        "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
    })

    res = client.post("/api/python/logistics/picking-waves/generate", headers=get_headers_for_role("customer"), json={"batchSizeLimit": 5})
    assert res.status_code == 403, "M08 role check failed"

    res = client.post("/api/python/logistics/picking-waves/generate", headers=get_headers_for_role("warehouse operator lead"), json={"batchSizeLimit": 5})
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M08] POST /api/python/logistics/picking-waves/generate")
    assert len(res_data["data"]) == 1, "M08 failed to generate picking wave"
    wave_id = res_data["data"][0]["waveId"]

    # Verify shipment and order have waveId set
    assert mock_client.collection("shipments").document(shipment_id).get().to_dict().get("waveId") == wave_id, "M08 failed to assign waveId to shipment"

    # -------------------------------------------------------------------------
    # [M09] GET /api/python/logistics/picking-waves/:waveId
    # -------------------------------------------------------------------------
    res = client.get(f"/api/python/logistics/picking-waves/{wave_id}", headers=get_headers_for_role("customer"))
    assert res.status_code == 403, "M09 role check failed"

    res = client.get(f"/api/python/logistics/picking-waves/{wave_id}", headers=get_headers_for_role("logistics ground picker"))
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M09] GET /api/python/logistics/picking-waves/:waveId")
    assert res_data["data"]["waveId"] == wave_id, "M09 returned wrong waveId"
    # Verify itinerary is sorted (A1 before B5)
    itinerary = res_data["data"]["itinerary"]
    assert len(itinerary) == 2, "M09 itinerary count wrong"
    assert itinerary[0]["shelfLocation"] == "A1", "M09 itinerary not sorted properly"

    # -------------------------------------------------------------------------
    # [M10] POST /api/python/logistics/picking-waves/:waveId/complete
    # -------------------------------------------------------------------------
    res = client.post(f"/api/python/logistics/picking-waves/{wave_id}/complete", headers=get_headers_for_role("customer"), json={"pickerNotes": "Picked successfully"})
    assert res.status_code == 403, "M10 role check failed"

    res = client.post(f"/api/python/logistics/picking-waves/{wave_id}/complete", headers=get_headers_for_role("logistics ground picker"), json={"pickerNotes": "Completed wave cleanly"})
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[M10] POST /api/python/logistics/picking-waves/:waveId/complete")
    assert mock_client.collection("picking_waves").document(wave_id).get().to_dict().get("status") == "Completed", "M10 wave status not updated to Completed"
    assert mock_client.collection("shipments").document(shipment_id).get().to_dict().get("status") == "Picked", "M10 shipment status not transitioned to Picked"

    print("\n" + "=" * 60)
    print(f"      TEST RESULTS SUMMARY: {passed_count} / {tests_count} PASSED")
    print("=" * 60)
    
    if passed_count == tests_count:
        print("Success: All Module M endpoints strictly conform and pass tests!")
        sys.exit(0)
    else:
        print("Error: Conformance check failures detected in Module M suite.")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
