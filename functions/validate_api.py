import json
import uuid
import sys
import os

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
        # Nested subcollections (e.g. addresses, reviews, variants)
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
        # Create a filtered collection mock
        filtered = MockCollectionReference(self.name)
        for doc_id, doc in self._docs.items():
            if not doc.exists:
                continue
            val_in_doc = doc._data.get(field)
            
            # Basic matching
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

# Mocking database instantiation
import modules.utils
mock_client = MockFirestoreClient()
modules.utils.get_db = lambda: mock_client

# -----------------------------
# RUN FLASK APP TESTS
# -----------------------------
from main import app

def run_tests():
    print("=" * 60)
    print("     ORDERMANAGER ECOSYSTEM API REGRESSION TEST SUITE")
    print("=" * 60)
    
    client = app.test_client()
    tests_count = 0
    passed_count = 0
    
    def assert_response_schema(res_data, endpoint_name):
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
        "sku": "SKU-WATER-001",
        "name": "Waterproof Backpack",
        "description": "Premium waterproof camping backpack",
        "categories": ["outdoors", "featured"],
        "price": 89.99,
        "stockQuantity": 25,
        "status": "active",
        "imageUrl": [],
        "isFeatured": True,
        "discountPercentage": 0,
        "discountExpiry": None
    })
    
    # -----------------------------
    # MODULE A: AUTHENTICATION
    # -----------------------------
    print("\n--- Running Module A (Auth & Profiles) ---")
    # [A01] Register Customer
    res = client.post("/api/auth/register", json={
        "email": "customer@gmail.com",
        "password": "securepassword",
        "fullName": "Rohit Kumar",
        "phone": "+919876543210"
    })
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[A01] POST /api/auth/register")
    
    # Register Admin
    res_adm = client.post("/api/auth/register", json={
        "email": "admin@ordermanager.com",
        "password": "adminpassword",
        "fullName": "System Administrator",
        "phone": "+1234567890"
    })
    res_adm_data = json.loads(res_adm.data)
    admin_id = res_adm_data["data"]["id"]
    # Manually upgrade role to admin in mock store
    mock_client.collection("users").document(admin_id).update({"role": "admin"})

    # [A02] Login Customer
    res = client.post("/api/auth/login", json={
        "email": "customer@gmail.com",
        "password": "securepassword"
    })
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[A02] POST /api/auth/login")
    customer_token = res_data["data"]["accessToken"]
    customer_headers = {"Authorization": f"Bearer {customer_token}"}
    
    # Login Admin
    res_l_adm = client.post("/api/auth/login", json={
        "email": "admin@ordermanager.com",
        "password": "adminpassword"
    })
    admin_token = json.loads(res_l_adm.data)["data"]["accessToken"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # [A07] Session Check
    res = client.get("/api/auth/session", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[A07] GET /api/auth/session")

    # [A08] Profile Retrieval
    res = client.get("/api/users/profile", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[A08] GET /api/users/profile")

    # [A18] Saved Addresses list
    res = client.get("/api/users/addresses", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[A18] GET /api/users/addresses")

    # [A19] Add Saved Address
    res = client.post("/api/users/addresses", headers=customer_headers, json={
        "label": "Office",
        "street": "101 Cyber City",
        "city": "Gurugram",
        "state": "Haryana",
        "zipCode": "122002",
        "country": "India"
    })
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[A19] POST /api/users/addresses")

    # -----------------------------
    # MODULE B: PRODUCT CATALOG
    # -----------------------------
    print("\n--- Running Module B (Product Catalog) ---")
    # [B01] Fetch Products
    res = client.get("/api/products")
    assert_response_schema(json.loads(res.data), "[B01] GET /api/products")

    # [B02] Fetch Single Product
    res = client.get(f"/api/products/{p1_id}")
    assert_response_schema(json.loads(res.data), "[B02] GET /api/products/:productId")

    # [B08] Dynamic Categories
    res = client.get("/api/products/categories")
    assert_response_schema(json.loads(res.data), "[B08] GET /api/products/categories")

    # [B15] Featured Products
    res = client.get("/api/products/featured")
    assert_response_schema(json.loads(res.data), "[B15] GET /api/products/featured")

    # -----------------------------
    # MODULE C: SHOPPING CART
    # -----------------------------
    print("\n--- Running Module C (Shopping Cart) ---")
    # [C01] Get Cart
    res = client.get("/api/cart", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[C01] GET /api/cart")

    # [C02] Add Cart Item
    res = client.post("/api/cart/items", headers=customer_headers, json={
        "productId": p1_id,
        "quantity": 2
    })
    assert_response_schema(json.loads(res.data), "[C02] POST /api/cart/items")

    # [C15] Validate Cart Inventory
    res = client.get("/api/cart/validate", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[C15] GET /api/cart/validate")

    # [C16] Apply Coupon
    res = client.post("/api/cart/coupon", headers=customer_headers, json={
        "promoCodeString": "SUPER50"
    })
    assert_response_schema(json.loads(res.data), "[C16] POST /api/cart/coupon")

    # -----------------------------
    # MODULE D: CHECKOUT & ORDERS
    # -----------------------------
    print("\n--- Running Module D (Checkout & Orders) ---")
    # [D04] Compile Checkout (Place Order)
    res = client.post("/api/orders", headers=customer_headers, json={
        "shippingAddress": {
            "street": "101 Cyber City",
            "city": "Gurugram",
            "state": "Haryana",
            "zipCode": "122002",
            "country": "India"
        },
        "contactPhone": "+919876543210",
        "paymentGateway": "Stripe"
    })
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[D04] POST /api/orders")
    order_id = res_data["data"]["id"]

    # [D02] My Orders List
    res = client.get("/api/orders/my-orders", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[D02] GET /api/orders/my-orders")

    # [D03] Get Specific Transaction
    res = client.get(f"/api/orders/{order_id}", headers=customer_headers)
    assert_response_schema(json.loads(res.data), "[D03] GET /api/orders/:orderId")

    # [D14] Status Counts
    res = client.get("/api/orders/status-counts", headers=admin_headers)
    assert_response_schema(json.loads(res.data), "[D14] GET /api/orders/status-counts")

    # -----------------------------
    # MODULE E: LOGISTICS
    # -----------------------------
    print("\n--- Running Module E (Logistics & Shipping) ---")
    # [E03] Create Outbound Shipment
    res = client.post("/api/shipping/shipments", headers=admin_headers, json={
        "orderId": order_id,
        "carrierId": "fedex-d644c",
        "parcelWeight": 2.4,
        "parcelPackageType": "Medium Box"
    })
    res_data = json.loads(res.data)
    assert_response_schema(res_data, "[E03] POST /api/shipping/shipments")
    ship_id = res_data["data"]["id"]

    # [E02] Specific Shipment Tracking Coordinates
    res = client.get(f"/api/shipping/shipments/{ship_id}", headers=admin_headers)
    assert_response_schema(json.loads(res.data), "[E02] GET /api/shipping/shipments/:shipId")

    # [E10] Rate Comparatives
    res = client.post("/api/shipping/rates", json={
        "parcelWeightGrams": 2400,
        "destinationZipCode": "122002"
    })
    assert_response_schema(json.loads(res.data), "[E10] POST /api/shipping/rates")

    # [E17] Public Tracking endpoint
    res = client.get(f"/api/shipping/{order_id}/tracking")
    assert_response_schema(json.loads(res.data), "[E17] GET /api/shipping/:orderId/tracking")

    # -----------------------------
    # MODULE F: TELEGRAM BOT
    # -----------------------------
    print("\n--- Running Module F (Telegram Bot) ---")
    # [F01] Config
    res = client.get("/api/telegram/config", headers=admin_headers)
    assert_response_schema(json.loads(res.data), "[F01] GET /api/telegram/config")

    # [F03] Webhook Message Parser
    res = client.post("/api/telegram/webhook", json={
        "message": {
            "chat": {"id": 997632, "username": "rohit_coder", "first_name": "Rohit"},
            "text": "/offers"
        }
    })
    assert_response_schema(json.loads(res.data), "[F03] POST /api/telegram/webhook")

    # [F11] Automated keyboard shortcuts commands
    res = client.get("/api/telegram/commands")
    assert_response_schema(json.loads(res.data), "[F11] GET /api/telegram/commands")

    # -----------------------------
    # MODULE G: ANALYTICS & HEALTH
    # -----------------------------
    print("\n--- Running Module G (Analytics & Operations) ---")
    # [G01] Daily Financial Revenue stats
    res = client.get("/api/analytics/financials?scale=daily&startPoint=2026-05-01&endPoint=2026-06-01", headers=admin_headers)
    assert_response_schema(json.loads(res.data), "[G01] GET /api/analytics/financials")

    # [G07] Funnel Conversion report
    res = client.get("/api/analytics/funnel", headers=admin_headers)
    assert_response_schema(json.loads(res.data), "[G07] GET /api/analytics/funnel")

    # [G11] Health Diagnostics Check
    res = client.get("/api/operations/health")
    assert_response_schema(json.loads(res.data), "[G11] GET /api/operations/health")

    # [G20] System non-secure environments
    res = client.get("/api/operations/environment", headers=admin_headers)
    assert_response_schema(json.loads(res.data), "[G20] GET /api/operations/environment")

    print("\n" + "=" * 60)
    print(f"      TEST RESULTS SUMMARY: {passed_count} / {tests_count} PASSED")
    print("=" * 60)
    
    if passed_count == tests_count:
        print("Success: All tested API endpoints strictly conform to the required JSON response payload schemas!")
        sys.exit(0)
    else:
        print("Error: Conformance check failures detected in regression suite.")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
