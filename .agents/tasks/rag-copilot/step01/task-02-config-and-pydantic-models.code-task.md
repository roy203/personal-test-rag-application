# Task: Configuration Loading and Pydantic Models

## Description
Create the application configuration module that loads API keys from the `.env` file and define all Pydantic models (schemas) used throughout the application for request/response validation and data transfer.

## Background
The application needs OpenAI API keys loaded from `.env` (variables: `sandbox_api_key`, `sandbox_api_secret`). All API request/response contracts and data structures are defined as Pydantic models to ensure type safety and validation. The models cover chat requests/responses, ERP data structures, and document metadata.

## Reference Documentation
**Required:**
- Design: .agents/planning/rag-copilot/pdd/design/detailed-design.md

**Note:** You MUST read the detailed design document before beginning implementation. Refer to Section 5 (Data Models) for all Pydantic schema definitions and Section 4.2.1 for configuration details.

## Technical Requirements
1. Create `app/config.py` using Pydantic `BaseSettings` to load from `.env`:
   - `sandbox_api_key` (mapped as the OpenAI API key)
   - `sandbox_api_secret`
   - `openai_model` (default: "gpt-4o-mini")
   - `embedding_model` (default: "text-embedding-3-small")
   - `chroma_persist_dir` (default: "./chroma_db")
   - `log_file` (default: "logs/copilot.log")
2. Create `app/models/schemas.py` with these Pydantic models:
   - `ChatRequest` (query: str, role: str)
   - `Citation` (doc_id: str, title: str, section: str, excerpt: str)
   - `ToolUsage` (tool: str, params: dict, fields_used: list[str])
   - `ChatResponse` (answer: str, citations: list[Citation], tools_used: list[ToolUsage], latency_ms: int)
   - `POData` (po_number, requestor, vendor_id, amount_usd, commodity, sole_source, has_quotes, contains_technical_data)
   - `VendorData` (vendor_id, vendor_name, risk_tier, country_of_origin, is_new_supplier)
   - `ApproverChain` (requestor, manager, director, vp)
   - `DocumentMetadata` (doc_id, title, version_date, classification, allowed_roles: list[str])
3. Add role validation to `ChatRequest` — role must be one of: Employee, Procurement, Finance, Legal
4. Expose a singleton `get_settings()` function for dependency injection

## Dependencies
- Project structure from Task 1 (directories and packages exist)
- `.env` file in project root with `sandbox_api_key` and `sandbox_api_secret`
- Packages: `pydantic`, `pydantic-settings`, `python-dotenv`

## Implementation Approach
1. Create `app/config.py` with `Settings(BaseSettings)` class and `get_settings()` function
2. Configure `model_config` to read from `.env` file
3. Create `app/models/schemas.py` with all Pydantic model classes
4. Add validators for role field and risk_tier enum
5. Write tests for config loading and model serialization

## Acceptance Criteria

1. **Config Loads Environment Variables**
   - Given a `.env` file with `sandbox_api_key` and `sandbox_api_secret`
   - When `get_settings()` is called
   - Then the settings object contains the correct API key values

2. **Config Has Sensible Defaults**
   - Given no override environment variables for optional settings
   - When `get_settings()` is called
   - Then `openai_model` is "gpt-4o-mini", `embedding_model` is "text-embedding-3-small", `chroma_persist_dir` is "./chroma_db"

3. **ChatRequest Validates Role**
   - Given a ChatRequest with role "InvalidRole"
   - When the model is instantiated
   - Then a validation error is raised listing valid roles

4. **ChatResponse Serializes Correctly**
   - Given a ChatResponse with citations and tools_used
   - When calling `.model_dump()` or `.model_dump_json()`
   - Then the output contains all fields with correct types

5. **All Models Round-Trip**
   - Given each Pydantic model (POData, VendorData, ApproverChain, DocumentMetadata)
   - When creating from dict and converting back to dict
   - Then the data is preserved without loss

6. **Unit Tests Pass**
   - Given the test suite for config and schemas
   - When running `pipenv run pytest tests/test_config.py tests/test_schemas.py`
   - Then all tests pass

## Metadata
- **Complexity**: Low
- **Labels**: Configuration, Models, Pydantic, Schemas
- **Required Skills**: Pydantic v2, BaseSettings, Python typing
