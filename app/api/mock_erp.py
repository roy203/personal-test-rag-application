import json
from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import POData, VendorData, ApproverChain

router = APIRouter(tags=["erp"])

# --- Mock Data ---

PURCHASE_ORDERS: dict[str, dict] = {
    "PO-10481": {
        "po_number": "PO-10481",
        "requestor": "Jane Kim",
        "vendor_id": "V-201",
        "amount_usd": 87500.00,
        "commodity": "machined parts",
        "sole_source": False,
        "has_quotes": True,
        "contains_technical_data": False,
    },
    "PO-20392": {
        "po_number": "PO-20392",
        "requestor": "Alex Rivera",
        "vendor_id": "V-302",
        "amount_usd": 5200.00,
        "commodity": "software subscription",
        "sole_source": False,
        "has_quotes": True,
        "contains_technical_data": False,
    },
    "PO-30100": {
        "po_number": "PO-30100",
        "requestor": "Sam Patel",
        "vendor_id": "V-201",
        "amount_usd": 150000.00,
        "commodity": "titanium fasteners",
        "sole_source": True,
        "has_quotes": False,
        "contains_technical_data": True,
    },
}

VENDORS: dict[str, dict] = {
    "V-201": {
        "vendor_id": "V-201",
        "vendor_name": "Vendor Orion",
        "risk_tier": "medium",
        "country_of_origin": "US",
        "is_new_supplier": False,
    },
    "V-302": {
        "vendor_id": "V-302",
        "vendor_name": "Acme Supplies",
        "risk_tier": "low",
        "country_of_origin": "US",
        "is_new_supplier": False,
    },
    "V-415": {
        "vendor_id": "V-415",
        "vendor_name": "GlobalTech",
        "risk_tier": "high",
        "country_of_origin": "CN",
        "is_new_supplier": True,
    },
}

APPROVER_CHAINS: dict[str, dict] = {
    "Jane Kim": {
        "requestor": "Jane Kim",
        "manager": "Tom Chen",
        "director": "Sarah Patel",
        "vp": "Michael Torres",
    },
    "Alex Rivera": {
        "requestor": "Alex Rivera",
        "manager": "Lisa Wang",
        "director": "Sarah Patel",
        "vp": "Michael Torres",
    },
    "Sam Patel": {
        "requestor": "Sam Patel",
        "manager": "Tom Chen",
        "director": "Sarah Patel",
        "vp": "Michael Torres",
    },
}


# --- Lookup Functions (used by LangChain tools directly) ---

def lookup_po(po_number: str) -> str:
    """Look up a purchase order by PO number. Returns JSON string or error."""
    data = PURCHASE_ORDERS.get(po_number)
    if not data:
        return json.dumps({"error": f"PO {po_number} not found"})
    return json.dumps(data)


def lookup_vendor(vendor_id: str) -> str:
    """Look up a vendor by vendor ID. Returns JSON string or error."""
    data = VENDORS.get(vendor_id)
    if not data:
        return json.dumps({"error": f"Vendor {vendor_id} not found"})
    return json.dumps(data)


def lookup_approver_chain(requestor: str) -> str:
    """Look up the approver chain for a requestor. Returns JSON string or error."""
    data = APPROVER_CHAINS.get(requestor)
    if not data:
        return json.dumps({"error": f"Requestor '{requestor}' not found"})
    return json.dumps(data)


# --- FastAPI Endpoints ---

@router.get("/erp/po/{po_number}", response_model=POData)
async def get_po(po_number: str):
    data = PURCHASE_ORDERS.get(po_number)
    if not data:
        raise HTTPException(status_code=404, detail=f"PO {po_number} not found")
    return data


@router.get("/erp/vendor/{vendor_id}", response_model=VendorData)
async def get_vendor(vendor_id: str):
    data = VENDORS.get(vendor_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"Vendor {vendor_id} not found")
    return data


@router.get("/org/approver_chain", response_model=ApproverChain)
async def get_approver_chain(requestor: str = Query(...)):
    data = APPROVER_CHAINS.get(requestor)
    if not data:
        raise HTTPException(status_code=404, detail=f"Requestor '{requestor}' not found")
    return data
