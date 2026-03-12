from enum import Enum
from typing import Any

from pydantic import BaseModel, field_validator


class Role(str, Enum):
    EMPLOYEE = "Employee"
    PROCUREMENT = "Procurement"
    FINANCE = "Finance"
    LEGAL = "Legal"


class ChatRequest(BaseModel):
    query: str
    role: str

    @field_validator("query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Query cannot be empty")
        if len(v) > 1000:
            raise ValueError("Query too long (max 1000 characters)")
        return v.strip()

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        valid_roles = {r.value for r in Role}
        if v not in valid_roles:
            raise ValueError(
                f"Invalid role '{v}'. Must be one of: {', '.join(sorted(valid_roles))}"
            )
        return v


class Citation(BaseModel):
    doc_id: str
    title: str
    section: str
    excerpt: str


class ToolUsage(BaseModel):
    tool: str
    params: dict[str, Any]
    fields_used: list[str]


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
    tools_used: list[ToolUsage]
    latency_ms: int


class POData(BaseModel):
    po_number: str
    requestor: str
    vendor_id: str
    amount_usd: float
    commodity: str
    sole_source: bool
    has_quotes: bool
    contains_technical_data: bool


class RiskTier(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class VendorData(BaseModel):
    vendor_id: str
    vendor_name: str
    risk_tier: str
    country_of_origin: str
    is_new_supplier: bool

    @field_validator("risk_tier")
    @classmethod
    def validate_risk_tier(cls, v: str) -> str:
        valid_tiers = {t.value for t in RiskTier}
        if v not in valid_tiers:
            raise ValueError(
                f"Invalid risk_tier '{v}'. Must be one of: {', '.join(sorted(valid_tiers))}"
            )
        return v


class ApproverChain(BaseModel):
    requestor: str
    manager: str
    director: str
    vp: str


class DocumentMetadata(BaseModel):
    doc_id: str
    title: str
    version_date: str
    classification: str
    allowed_roles: list[str]
