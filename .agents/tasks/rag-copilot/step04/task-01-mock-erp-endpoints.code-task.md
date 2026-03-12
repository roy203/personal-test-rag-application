# Task: Mock ERP Endpoints

## Description
Create three mock ERP/org FastAPI endpoints with hardcoded data for PO lookups, vendor lookups, and approver chain queries. These endpoints simulate an enterprise ERP system for the demo.

## Background
The copilot needs to fetch structured procurement data (PO details, vendor info, approval chains) to answer tool-augmented questions. Since this is a demo, we use hardcoded mock data that covers several realistic scenarios: varying PO amounts (triggering different approval thresholds), different vendor risk tiers, sole-source situations, and multiple requestors.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 4.2.3 (Mock ERP Endpoints) for endpoint contracts and sample data.

## Technical Requirements
1. Create `app/api/mock_erp.py` with an APIRouter containing:
   - `GET /erp/po/{po_number}` → returns `POData` schema
   - `GET /erp/vendor/{vendor_id}` → returns `VendorData` schema
   - `GET /org/approver_chain?requestor={name}` → returns `ApproverChain` schema
2. Populate mock data (3-5 entries each):
   - **POs:** PO-10481 ($87,500, machined parts, Jane Kim, V-201), PO-20392 ($5,200, software subscription, Alex Rivera, V-302), PO-30100 ($150,000, titanium fasteners, sole-source, Sam Patel, V-201)
   - **Vendors:** V-201 (Vendor Orion, medium risk, US), V-302 (Acme Supplies, low risk, US), V-415 (GlobalTech, high risk, CN, new supplier)
   - **Requestors:** Jane Kim (mgr: Tom Chen, dir: Sarah Patel, vp: Michael Torres), Alex Rivera (mgr: Lisa Wang, dir: Sarah Patel, vp: Michael Torres), Sam Patel (mgr: Tom Chen, dir: Sarah Patel, vp: Michael Torres)
3. Return 404 with descriptive message for unknown PO numbers, vendor IDs, or requestors
4. Register the ERP router in `app/main.py`

## Dependencies
- `app/models/schemas.py` from Step 1 (POData, VendorData, ApproverChain)
- `app/main.py` from Step 1 (to register router)

## Implementation Approach
1. Create mock data as Python dictionaries in `mock_erp.py`
2. Implement three GET endpoints with path/query parameter handling
3. Add 404 handling for unknown IDs
4. Register the router in `app/main.py`
5. Write tests for each endpoint (known IDs + 404 cases)

## Acceptance Criteria

1. **PO Lookup Returns Correct Data**
   - Given PO-10481 exists in mock data
   - When sending `GET /erp/po/PO-10481`
   - Then response is 200 with amount_usd=87500, requestor="Jane Kim", vendor_id="V-201"

2. **Vendor Lookup Returns Correct Data**
   - Given V-201 exists in mock data
   - When sending `GET /erp/vendor/V-201`
   - Then response is 200 with vendor_name="Vendor Orion", risk_tier="medium"

3. **Approver Chain Returns Correct Data**
   - Given Jane Kim exists in mock data
   - When sending `GET /org/approver_chain?requestor=Jane%20Kim`
   - Then response is 200 with manager="Tom Chen", director="Sarah Patel", vp="Michael Torres"

4. **Unknown IDs Return 404**
   - Given a non-existent PO number "PO-99999"
   - When sending `GET /erp/po/PO-99999`
   - Then response is 404 with a descriptive error message

5. **Response Schemas Are Correct**
   - Given each endpoint response
   - When validating against Pydantic models (POData, VendorData, ApproverChain)
   - Then all fields are present with correct types

6. **Unit Tests Pass**
   - Given the test suite for mock ERP endpoints
   - When running `pipenv run pytest tests/test_mock_erp.py`
   - Then all tests pass including success and 404 cases

## Metadata
- **Complexity**: Low
- **Labels**: API, Mock Data, ERP, FastAPI
- **Required Skills**: FastAPI routers, Pydantic models, REST API design
