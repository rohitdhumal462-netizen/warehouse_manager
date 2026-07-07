========================================================================
MODULE M: PHYSICAL SHELF LOCATION & INVENTORY MANAGEMENT (10 Endpoints)
========================================================================

[M01] GET /api/python/products
- Query: ?shelfLocation=<string>&search=<string>&limit=50&offset=0
- Role: Public, Inter-Departmental Staff
- Description: Scans the master store catalog and returns product items dynamically enriched with active physical storage shelf indices (e.g. 'A1', 'B3') in metadata.
- Example Request:
  ```bash
  curl -X GET "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/products?shelfLocation=A1&search=backpack&limit=50&offset=0"
  ```

[M02] POST /api/python/products/shelf
- Body: { productId, shelfLocation }
- Role: Store Administrator, Manager, Warehouse Operator
- Description: Securely binds a persistent alphanumeric shelf code coordinate (e.g. 'A2') to a specific product document ID in the database to optimize ground picker routing.
- Example Request:
  ```bash
  curl -X POST "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/products/shelf" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       -d '{
         "productId": "test-product-id",
         "shelfLocation": "A2"
       }'
  ```

[M03] POST /api/python/products/shelf/bulk
- Body: { mappings: Array<{ productId: string, shelfLocation: string }> }
- Role: Store Administrator, Warehouse Lead Coordinator
- Description: Performs rapid batch updates mapping multiple products to designated storage zones from inventory sheets.
- Example Request:
  ```bash
  curl -X POST "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/products/shelf/bulk" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       -d '{
         "mappings": [
           { "productId": "prod-1", "shelfLocation": "A2" },
           { "productId": "prod-2", "shelfLocation": "B3" }
         ]
       }'
  ```

[M04] DELETE /api/python/products/shelf/:productId
- Params: productId (Path)
- Role: Store Administrator, Warehouse Coordinator
- Description: Detaches and clears any active physical shelf slot mapping associated with the target product identifier.
- Example Request:
  ```bash
  curl -X DELETE "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/products/shelf/test-product-id" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN"
  ```

[M05] GET /api/python/logistics/warehouse/zones
- Params: None
- Role: Logistics Manager, Warehouse Operator
- Description: Returns visual map configurations for physical warehouse zones and aisle bins (e.g., Aisle A, B, C) utilized by the interactive 2D floor maps.
- Example Request:
  ```bash
  curl -X GET "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/logistics/warehouse/zones" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN"
  ```

[M06] GET /api/python/analytics/shelves
- Params: None
- Role: Business Analyst, Warehouse Coordinator, Administrator
- Description: Compiles real-time spatial analytics indicating space utilization, busiest active racks, and empty slots across storage bay grids.
- Example Request:
  ```bash
  curl -X GET "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/analytics/shelves" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN"
  ```

[M07] GET /api/python/logistics/warehouse/low-stock-bypath
- Query: ?threshold=10
- Role: Logistics Specialist, Picking Staff (Warehouse)
- Description: Filters active catalog items with low stock and sequences replenishment tasks based on shortest physical routing distance through aisles.
- Example Request:
  ```bash
  curl -X GET "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/logistics/warehouse/low-stock-bypath?threshold=10" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN"
  ```

[M08] POST /api/python/logistics/picking-waves/generate
- Body: { batchSizeLimit: number }
- Role: Warehouse Operator Lead
- Description: Groups pending shipping transactions into unified pick bundles based on physical shelf placement proximity to save picker transit duration.
- Example Request:
  ```bash
  curl -X POST "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/logistics/picking-waves/generate" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       -d '{
         "batchSizeLimit": 5
       }'
  ```

[M09] GET /api/python/logistics/picking-waves/:waveId
- Params: waveId (Path)
- Role: Logistics Ground Picker (Handheld Terminal)
- Description: Lists ordered itinerary checkpoints (shelf slot sequence paths) the worker must visit to retrieve goods for active batches.
- Example Request:
  ```bash
  curl -X GET "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/logistics/picking-waves/wave-id-here" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN"
  ```

[M10] POST /api/python/logistics/picking-waves/:waveId/complete
- Body: { pickerNotes }
- Role: Logistics Ground Picker (Handheld Terminal)
- Description: Confirms pick completion of product volumes from assigned bins and relays status updates to central packing terminals.
- Example Request:
  ```bash
  curl -X POST "https://ais-dev-tqa6szgttauvudh5qu3g4x-852608715830.asia-east1.run.app/api/python/logistics/picking-waves/wave-id-here/complete" \
       -H "Authorization: Bearer YOUR_JWT_ACCESS_TOKEN" \
       -H "Content-Type: application/json" \
       -d '{
         "pickerNotes": "Wave completed successfully"
       }'
  ```
