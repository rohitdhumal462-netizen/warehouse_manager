# Antigravity Module Specification: Warehouse Shelf Inventory Management
`Module Reference: MODULE-F-SHELF-INVENTORY`

This module specification is structured for direct consumption by **Antigravity Coding Agents**. It defines the database schemas, API contracts, UI tree components, and state management rules required to integrate physical shelf allocation (`A1`, `B3`, `C4`) with storefront catalogs and fulfillment terminals.

---

## 1. Module Metadata

```json
{
  "moduleId": "MODULE-F-SHELF-INVENTORY",
  "version": "1.0.0",
  "name": "Warehouse Shelf Allocator",
  "dependencies": ["MODULE-A-STOREFRONT-CATALOG", "MODULE-E-PACKAGE-DISPATCH"],
  "scope": "Real-time storage slot mapping to optimize ground picker routing."
}
```

---

## 2. Shared Type Declarations (`/src/types.ts`)

These models extend the core storefront product dataset to bind physical spatial coordinates.

```typescript
export interface StoreProduct {
  id: string;               // Unique product identifier
  sku: string;              // Barcode serial code
  name: string;             // Item display name
  description: string;      // Marketing text
  price: number;            // Cost per unit (cents or local currency)
  stockQuantity: number;    // Absolute units available on the floor
  image: string;            // Asset path / CDN link
  shelfLocation?: string;   // Active physical space assignment coordinate (e.g., A1, B3, C4)
}

export interface PhysicalShelfMapping {
  productId: string;        // Target product record ID
  shelfLocation: string;    // Alphanumeric coordinate
  updatedAt: string;        // ISO-8601 Timestamp of mapping event
  updatedBy: string;        // Operator e-mail of coordinator
}
```

---

## 3. Persistent Storage Schemas (Firestore / Firebase Blueprints)

### Collection Root: `/product_shelves/{productId}`
*Each document uses the target Product ID as the unique document locator to allow O(1) reads during checkout/scanning routes.*

```json
{
  "productId": "prod_329a1b8c",
  "shelfLocation": "B2",
  "updatedAt": "2026-06-09T18:00:00Z",
  "updatedBy": "operator@ordermanager.io"
}
```

### Firestore Security Rules (`firestore.rules`)
```javascript
match /product_shelves/{productId} {
  allow read: if true;
  allow write: if request.auth != null && 
    (request.auth.token.role == "admin" || 
     request.auth.token.role == "manager" || 
     request.auth.token.role == "warehouse");
}
```

---

## 4. Server API Endpoint Specification (`/server.ts`)

### A. Fetch Enriched Product Catalog
*Loads master goods list and merges physical slot identifiers dynamically where active.*

- **Path**: `/api/python/products`
- **Method**: `GET`
- **Response Shape (`200 OK`)**:
  ```json
  {
    "success": true,
    "data": [
      {
        "id": "prod_led_101",
        "sku": "SKU-LED-G5",
        "name": "Smart LED Controller",
        "stockQuantity": 84,
        "shelfLocation": "A1",
        "image": "https://images.unsplash.com/...?"
      }
    ]
  }
  ```

### B. Pin Core Shelf Coordinate
*Saves current physical bin location. Validates credential rights prior to database insertion.*

- **Path**: `/api/python/products/shelf`
- **Method**: `POST`
- **Authorization**: `Bearer <Token>`
- **Request Body**:
  ```json
  {
    "productId": "prod_led_101",
    "shelfLocation": "A1"
  }
  ```
- **Response Shape (`200 OK`)**:
  ```json
  {
    "success": true,
    "message": "Product successfully assigned to Shelf A1"
  }
  ```

---

## 5. UI Architecture Tree (`/src/App.tsx`)

The companion interactive allocator frontend is rendered inside the administrator/manager view cluster:

```
[Logistics Dispatch Screen]
   ├── [TAB 1: Dispatch Gate]  ──► Live GIS routing mapping
   ├── [TAB 2: Barcode Scanner] ──► Renders the scanned item's coordinates "📍 Storage Shelf: A4"
   └── [TAB 3: Shelf Inventory] ──► Core Inventory Management
         ├── [Visual Interactive 2D Map Grid]
         │     └── Grid nodes represent Row coordinate cells (A1 - C4)
         └── [Catalog Assignment Roster Controls]
               └── Select lists to assign specific products to active shelves
```

### State Variables & Triggers

```typescript
// Active states for filtering the layout
const [inventorySearchQuery, setInventorySearchQuery] = useState<string>("");
const [selectedShelfFilter, setSelectedShelfFilter] = useState<string>("All");

// API Assignment Dispatcher
const handleAssignShelf = async (productId: string, shelfName: string) => {
  const cleanShelf = shelfName.trim().toUpperCase();
  const response = await fetch("/api/python/products/shelf", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${token}`
    },
    body: JSON.stringify({ productId, shelfLocation: cleanShelf })
  });
  if (response.ok) {
    setApiProducts(prev => prev.map(p => p.id === productId ? { ...p, shelfLocation: cleanShelf } : p));
  }
};
```

---

## 6. Verification Assertions & Success Criteria

To declare successful compilation by compile engines:
1. Ensure the `shelfLocation?: string;` property matches correctly within typescript declarations in `/src/App.tsx` and doesn't conflict with database operations.
2. Verify that warehouse ground terminals match target product labels and resolve to non-empty shelf assignments upon scanning container IDs.
