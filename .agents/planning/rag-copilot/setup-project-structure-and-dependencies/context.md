# Code Context: Setup Project Structure and Dependencies

## Project Overview
- **Project**: Ops Policy & Procurement Copilot (rag-copilot)
- **Stack**: Python 3.10.17, FastAPI, LangChain, ChromaDB, OpenAI
- **Dependency Mgmt**: pipenv (Pipfile exists with basic config)
- **Repo Root**: /Users/rezam/My Drive/Codes/7_personal_testing/3 personal-test-rag-application

## Requirements
1. Create directory structure: app/, app/api/, app/rag/, app/models/, app/logging/, docs/, static/, scripts/, tests/, logs/
2. Create __init__.py in Python packages: app/, app/api/, app/rag/, app/models/, app/logging/, tests/
3. Add packages to Pipfile: fastapi, uvicorn[standard], langchain, langchain-openai, langchain-community, chromadb, python-dotenv, pydantic, pydantic-settings, httpx, pyyaml, python-frontmatter
4. Add dev packages: pytest, pytest-asyncio, httpx
5. Run pipenv install --dev

## Existing State
- Pipfile exists with Python 3.10.17, empty [packages] and [dev-packages]
- .env exists with API keys (sandbox_api_key, sandbox_api_secret, prod_api_key, prod_api_secret)
- No app/ directory or code exists yet
- .agents/ directory has planning and task files

## Existing Documentation
- No CODEASSIST.md found
- Design doc: .agents/planning/rag-copilot/pdd/design/detailed-design.md (Section 4.1 defines project structure)

## Acceptance Criteria
1. All directories exist
2. All __init__.py files exist in package directories
3. `pipenv install --dev` succeeds
4. `pipenv run python -c "import fastapi, langchain, chromadb, pydantic"` exits 0
