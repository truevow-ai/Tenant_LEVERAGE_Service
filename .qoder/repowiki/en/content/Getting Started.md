# Getting Started

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [requirements.txt](file://requirements.txt)
- [app/main.py](file://app/main.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [alembic.ini](file://alembic.ini)
- [database/schemas/draft.sql](file://database/schemas/draft.sql)
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py)
- [app/services/validation_engine.py](file://app/services/validation_engine.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This guide helps you install and run the TrueVow DRAFT™ Service quickly. You will set up prerequisites, configure the environment, install dependencies, prepare the database, and start the development server. It also includes a practical validation workflow for attorneys to test the service with sample documents and troubleshooting tips for common setup issues.

## Project Structure
The service is a FastAPI application with a modular structure:
- Application entry point and routing live in app/main.py
- Configuration and database management are in app/core/*
- API endpoints for validation live under app/api/v1/endpoints/*
- Validation logic is implemented in app/services/*
- Database schema and migrations are under database/*

```mermaid
graph TB
subgraph "Application"
MAIN["app/main.py"]
CFG["app/core/config.py"]
DB["app/core/database.py"]
VEP["app/api/v1/endpoints/validation.py"]
VE["app/services/validation_engine.py"]
end
subgraph "Database"
SCHEMA["database/schemas/draft.sql"]
ALEMBIC["alembic.ini"]
end
MAIN --> CFG
MAIN --> DB
MAIN --> VEP
VEP --> VE
DB --> SCHEMA
ALEMBIC --> SCHEMA
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [alembic.ini](file://alembic.ini#L1-L79)

**Section sources**
- [README.md](file://README.md#L64-L102)
- [app/main.py](file://app/main.py#L1-L252)

## Core Components
- FastAPI application with middleware, exception handlers, and lifecycle events
- Configuration loader that reads environment variables and validates zero-knowledge settings
- Database engine with lazy initialization, connection pooling, and session management
- Validation endpoints for server-side document validation and rules retrieval
- Validation engine that checks documents against rule sets

**Section sources**
- [app/main.py](file://app/main.py#L24-L84)
- [app/core/config.py](file://app/core/config.py#L11-L325)
- [app/core/database.py](file://app/core/database.py#L23-L198)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L25-L376)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)

## Architecture Overview
The service exposes REST endpoints under /api/v1. It validates documents either by text or uploaded files, retrieving applicable validation rules for a tenant and document type. The database stores validation rules, templates, analytics, and API keys.

```mermaid
sequenceDiagram
participant Client as "Attorney Tool"
participant API as "FastAPI App"
participant Rules as "Rules Sync Service"
participant Engine as "Validation Engine"
participant DB as "PostgreSQL"
Client->>API : "GET /api/v1/validation/rules?tenant_id=..."
API->>Rules : "get_validation_rules(...)"
Rules->>DB : "query validation_rules"
DB-->>Rules : "rules rows"
Rules-->>API : "rules payload"
API-->>Client : "rules JSON"
Client->>API : "POST /api/v1/validation/validate"
API->>Engine : "validate_document(text, rules)"
Engine-->>API : "validation results"
API-->>Client : "ValidationResponse"
```

**Diagram sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [app/core/database.py](file://app/core/database.py#L181-L198)

## Detailed Component Analysis

### Environment and Prerequisites
- Python 3.11+ (recommended 3.13+ for wheels compatibility)
- PostgreSQL 14+ (with support for JSONB and UUID)
- FastAPI and Uvicorn for the development server
- Additional libraries for database connectivity, authentication, and utilities

**Section sources**
- [README.md](file://README.md#L230-L236)
- [requirements.txt](file://requirements.txt#L1-L88)

### Installation and Setup
Follow these steps to install and run the service:

1) Install dependencies
- Use the provided PowerShell script to install requirements into a virtual environment
- Alternatively, create a virtual environment and run pip install -r requirements.txt

2) Configure environment
- Copy the example environment file to .env or .env.local
- Set DATABASE_URL or related variables (see Configuration section)

3) Prepare the database
- Use the provided script to set up a test database and run migrations
- Alternatively, run Alembic migrations manually

4) Start the development server
- Run uvicorn pointing to the FastAPI app entry point

**Section sources**
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1#L1-L33)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [alembic.ini](file://alembic.ini#L33-L34)
- [app/main.py](file://app/main.py#L241-L250)

### Configuration
The application loads settings from environment variables and validates zero-knowledge compliance. Key settings include:
- Application server host/port, reload, debug, and logging
- Database URL (supports multiple forms and normalization)
- Authentication and API key encryption keys
- CORS settings for client integrations
- Feature flags and analytics settings

Important notes:
- The configuration enforces zero-knowledge by forbidding document storage paths
- For production, encryption keys must be provided; development mode auto-generates fallbacks

**Section sources**
- [app/core/config.py](file://app/core/config.py#L19-L325)
- [app/core/config.py](file://app/core/config.py#L331-L362)

### Database Configuration
- The database engine is lazily initialized and supports multiple URL formats
- Connection pooling and UTC timezone are configured
- The schema defines tables for validation rules, templates, analytics, sync logs, and API keys
- Alembic is configured to manage migrations

Verification:
- A health endpoint checks database connectivity
- Zero-knowledge validation prevents forbidden columns in the schema

**Section sources**
- [app/core/database.py](file://app/core/database.py#L23-L198)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L14-L458)
- [alembic.ini](file://alembic.ini#L1-L79)
- [app/main.py](file://app/main.py#L221-L234)

### Running the Development Server
- The main entry point starts Uvicorn with host, port, reload, and log level from settings
- You can also run uvicorn directly from the command line with the app module path

Practical example:
- Start the server with uvicorn app.main:app --reload
- Access the API documentation at http://localhost:8003/docs

**Section sources**
- [app/main.py](file://app/main.py#L241-L250)
- [app/main.py](file://app/main.py#L64-L64)

### Quick Validation Workflow for Attorneys
Follow this practical workflow to validate a sample document:

1) Retrieve validation rules for a tenant and document type
- Endpoint: GET /api/v1/validation/rules
- Parameters: tenant_id, document_type, jurisdiction, practice_area

2) Validate a document by text
- Endpoint: POST /api/v1/validation/validate
- Body: tenant_id, document_type, jurisdiction, practice_area, document_text

3) Validate a document by uploading a file
- Endpoint: POST /api/v1/validation/validate-file
- Form fields: file, tenant_id, document_type, jurisdiction, practice_area

4) Review results
- The response includes counts and lists of errors, warnings, and info messages

```mermaid
sequenceDiagram
participant User as "Attorney"
participant API as "FastAPI"
participant Sync as "Rules Sync"
participant Engine as "Validation Engine"
User->>API : "GET /api/v1/validation/rules"
API->>Sync : "get_validation_rules(...)"
Sync-->>API : "rules"
API-->>User : "rules JSON"
User->>API : "POST /api/v1/validation/validate"
API->>Engine : "validate_document(text, rules)"
Engine-->>API : "results"
API-->>User : "ValidationResponse"
```

**Diagram sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)

**Section sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L29-L60)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L176-L318)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)

### Validation Engine Logic
The validation engine evaluates rules against document text:
- Iterates through rules and checks each rule type (required fields, content, format, citations, length)
- Aggregates violations by severity and returns timing metrics

```mermaid
flowchart TD
Start(["validate_document"]) --> Init["Initialize counters<br/>and timers"]
Init --> Lower["Normalize text and split lines"]
Lower --> Loop["For each rule"]
Loop --> Check["Check rule type and config"]
Check --> Violation{"Violation found?"}
Violation --> |Yes| Categorize["Categorize by severity"]
Violation --> |No| Next["Next rule"]
Categorize --> Next
Next --> DoneLoop{"More rules?"}
DoneLoop --> |Yes| Loop
DoneLoop --> |No| Finish["Compute duration and totals"]
Finish --> Return(["Return ValidationResponse"])
```

**Diagram sources**
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L92-L344)

**Section sources**
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L345)

## Dependency Analysis
The application relies on FastAPI, Uvicorn, SQLAlchemy, Pydantic, and related libraries. The requirements file specifies minimum versions aligned with Python 3.13 wheel availability and compatibility.

```mermaid
graph LR
REQ["requirements.txt"] --> FA["FastAPI"]
REQ --> UV["Uvicorn"]
REQ --> SA["SQLAlchemy"]
REQ --> PS["psycopg[binary]"]
REQ --> PD["pydantic"]
REQ --> PSW["pydantic-settings"]
REQ --> JOSE["python-jose"]
REQ --> PASS["passlib[bcrypt]"]
REQ --> HT["httpx/aiohttp"]
REQ --> EV["email-validator"]
REQ --> DOT["python-dotenv"]
REQ --> LOG["loguru"]
REQ --> PY["pytest + plugins"]
REQ --> QL["black/flake8/mypy/isort"]
REQ --> TZ["pytz"]
REQ --> PDF["PyPDF2"]
REQ --> DOCX["python-docx"]
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L1-L88)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)

## Performance Considerations
- Use connection pooling and UTC timezone for database consistency
- Enable request logging selectively for debugging
- Keep rule sets minimal and targeted for faster validation
- Use batch validation for multiple documents when appropriate

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common setup issues and resolutions:

- Missing or invalid DATABASE_URL
  - Ensure DATABASE_URL is set in .env or .env.local
  - Use the setup script to create a test database and run migrations

- PostgreSQL connection errors
  - Verify PostgreSQL is running and credentials are correct
  - Confirm the database schema exists and migrations have been applied

- Python version compatibility
  - Use Python 3.11+; some packages require newer wheels on 3.13

- Zero-knowledge compliance warnings
  - Do not configure document storage paths; the configuration enforces this

- Port conflicts
  - Change HOST and PORT in settings or environment variables

Verification steps:
- Run the runtime verification script to start the server and hit /health and /api/v1/health
- Confirm the API documentation is available at /docs

**Section sources**
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L1-L49)

## Conclusion
You now have the essential steps to install, configure, and validate the TrueVow DRAFT™ Service. Use the provided scripts and endpoints to set up the environment, run the server, and test validation workflows. If issues arise, consult the troubleshooting section and verification steps.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Environment Variables Reference
Key variables used by the configuration:
- APP_ENVIRONMENT, DEBUG, LOG_LEVEL
- HOST, PORT, RELOAD
- DATABASE_URL, TENANT_APPLICATION_DATABASE_URL, TENANT_APPLICATION_DATABASE_POOLER_URL
- SECRET_KEY, DRAFT_SERVICE_API_KEY, API_KEY_ENCRYPTION_KEY, RULES_ENCRYPTION_KEY
- ALLOWED_ORIGINS, ALLOWED_METHODS, ALLOWED_HEADERS
- TENANT_APP_API_URL, SAAS_ADMIN_API_URL
- ENABLE_REQUEST_LOGGING, LOG_FILE_PATH

**Section sources**
- [app/core/config.py](file://app/core/config.py#L19-L127)

### Appendix B: Database Schema Highlights
- draft.validation_rules: hierarchical validation rules with JSONB configuration
- draft.templates: optional template library for document assembly
- draft.validation_analytics: usage analytics (metadata only)
- draft.sync_log: sync tracking for rule distribution
- draft.api_keys: encrypted API keys for authentication

**Section sources**
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L27-L321)