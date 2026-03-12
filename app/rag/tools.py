import json
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field

from app.api.mock_erp import lookup_po, lookup_vendor, lookup_approver_chain


class POLookupInput(BaseModel):
    po_number: str = Field(description="The purchase order number, e.g. PO-10481")


class VendorLookupInput(BaseModel):
    vendor_id: str = Field(description="The vendor ID, e.g. V-201")


class ApproverChainInput(BaseModel):
    requestor: str = Field(description="The full name of the requestor, e.g. Jane Kim")


class PolicySearchInput(BaseModel):
    query: str = Field(description="A natural language search query about company policies")


def get_tools(role: str, retriever) -> list[StructuredTool]:
    """Create the list of LangChain tools configured for a specific user role."""

    def _policy_search(query: str) -> str:
        chunks = retriever.retrieve(query, role=role, top_k=5)
        if not chunks:
            return "No relevant policy documents found."
        parts = []
        for chunk in chunks:
            parts.append(
                f"[{chunk['doc_id']}, {chunk['section']}]: {chunk['content'][:300]}"
            )
        return "\n\n".join(parts)

    erp_po_tool = StructuredTool.from_function(
        func=lookup_po,
        name="erp_po_lookup",
        description=(
            "Look up a purchase order by PO number. Returns PO details including "
            "requestor, vendor_id, amount_usd, commodity, sole_source status, and "
            "whether quotes exist. Use this when the user asks about a specific PO."
        ),
        args_schema=POLookupInput,
    )

    erp_vendor_tool = StructuredTool.from_function(
        func=lookup_vendor,
        name="erp_vendor_lookup",
        description=(
            "Look up a vendor by vendor ID. Returns vendor name, risk tier, "
            "country of origin, and new supplier status. Use this when you need "
            "vendor details referenced in a PO or when the user asks about a vendor."
        ),
        args_schema=VendorLookupInput,
    )

    approver_chain_tool = StructuredTool.from_function(
        func=lookup_approver_chain,
        name="approver_chain_lookup",
        description=(
            "Look up the approval chain for a requestor by their full name. "
            "Returns manager, director, and VP in the approval hierarchy. "
            "Use this when the user asks who needs to approve a purchase."
        ),
        args_schema=ApproverChainInput,
    )

    policy_search_tool = StructuredTool.from_function(
        func=_policy_search,
        name="policy_search",
        description=(
            "Search internal policy documents for information about company policies, "
            "procedures, and compliance requirements. Returns relevant policy excerpts "
            "with document IDs and section names. Use this for any policy-related question."
        ),
        args_schema=PolicySearchInput,
    )

    return [erp_po_tool, erp_vendor_tool, approver_chain_tool, policy_search_tool]
