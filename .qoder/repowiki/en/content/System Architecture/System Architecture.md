# System Architecture

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [app/services/validation_engine.py](file://app/services/validation_engine.py)
- [app/services/template_manager.py](file://app/services/template_manager.py)
- [app/services/compliance.py](file://app/services/compliance.py)
- [app/models/template.py](file://app/models/template.py)
- [database/schemas/draft.sql](file://database/schemas/draft.sql)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js)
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
This document describes the TrueVow DRAFT™ Service system architecture. The system is designed around a zero-knowledge compliance validation workflow, separating concerns across client applications (browser extension, desktop app, Word add-in), a FastAPI backend service, a PostgreSQL database, and tenant applications. It enforces multi-layered validation through a 5-level hierarchical validator system, supports encrypted validation rule synchronization, and provides optional template-based document assembly with ephemeral processing. Cross-cutting concerns include authentication, authorization, tenant isolation, audit logging, and compliance monitoring aligned with ABA Model Rules.

## Project Structure
The repository follows a layered Python application structure with clear separation of concerns:
- Application entry point and lifecycle management
- Configuration and environment-driven settings
- Database abstraction and schema
- Security middleware and authentication
- API routing and endpoint groups
- Business services for validation, templates, and compliance
- Client-side validation engines for browser, desktop, and Word
- Documentation and architecture guides

```mermaid
graph TB
subgraph "Application Layer"
MAIN["app/main.py"]
ROUTER["app/api/v1/router.py"]
end
subgraph "Core"
CFG["app/core/config.py"]
DB["app/core/database.py"]
SEC["app/core/security_middleware.py"]
AUTH["app/core/auth.py"]
end
subgraph "Services"
VAL_ENG["app/services/validation_engine.py"]
TPL_MGR["app/services/template_manager.py"]
COMP["app/services/compliance.py"]
end
subgraph "Models"
TPL_MODEL["app/models/template.py"]
end
subgraph "Database Schema"
DB_SCHEMA["database/schemas/draft.sql"]
end
subgraph "Clients"
EXT["client/browser_extension/validation_engine.js"]
DESK["client/desktop_app/validation_engine.js"]
WORD["client/word_addin/validation_engine.js"]
end
MAIN --> ROUTER
ROUTER --> AUTH
ROUTER --> SEC
ROUTER --> DB
AUTH --> DB
SEC --> DB
VAL_ENG --> DB
TPL_MGR --> DB
COMP --> DB
TPL_MODEL --> DB
DB --> DB_SCHEMA
EXT --> VAL_ENG
DESK --> VAL_ENG
WORD --> VAL_ENG
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [app/models/template.py](file://app/models/template.py#L1-L146)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

## Core Components
- FastAPI application entry point with lifespan management, middleware registration, and health endpoints.
- Configuration management with environment-driven settings, computed keys, and zero-knowledge compliance validation.
- Database abstraction with lazy initialization, connection pooling, session management, and schema validation.
- Security middleware enforcing X-API-Key header conversion, request size limits, timeouts, audit logging, and error sanitization.
- Authentication and authorization with JWT token handling, API key encryption/decryption, and access-level validation.
- API router aggregating endpoint groups for validation, admin, tenant, and email validation.
- Services for document validation, template management, and compliance reporting.
- Client-side validation engines for browser extension, desktop app, and Word add-in implementing the 5-level hierarchical validator system.

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)

## Architecture Overview
The DRAFT Service employs a zero-knowledge architecture ensuring document content and client data are never stored. The system separates concerns across:
- SaaS Admin platform: manages DRAFT service globally, issues API keys, and monitors compliance.
- Tenant App: law firm customer-facing portal that integrates with DRAFT via tenant-scoped API keys.
- DRAFT Service: FastAPI backend providing validation rules, templates, analytics, and compliance reporting.
- Client Applications: browser extension, desktop app, and Word add-in performing client-side validation with encrypted rule sync.

```mermaid
graph TB
subgraph "External Systems"
SAAS["SaaS Admin Platform"]
TENANT["Tenant App"]
CLIENTS["Client Applications<br/>Browser Extension / Desktop App / Word Add-in"]
end
subgraph "DRAFT Service"
API["FastAPI Backend"]
SEC_MW["Security Middleware"]
AUTH_SVC["Authentication & Authorization"]
DB_LAYER["Database Layer"]
SERVICES["Business Services"]
end
subgraph "PostgreSQL Database"
SCHEMA["draft Schema"]
end
SAAS --> API
TENANT --> API
CLIENTS --> API
API --> SEC_MW
SEC_MW --> AUTH_SVC
AUTH_SVC --> DB_LAYER
SERVICES --> DB_LAYER
DB_LAYER --> SCHEMA
```

**Diagram sources**
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md#L1-L486)
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)

## Detailed Component Analysis

### Zero-Knowledge Architecture and Compliance
The system enforces zero-knowledge by:
- Storing only attorney’s work product (templates and rules) and metadata.
- Processing document content and client data ephemerally (in memory, not persisted).
- Implementing strict configuration checks and schema validation to prevent document content columns.

```mermaid
flowchart TD
START(["Upload/Assemble/Validate"]) --> RET_TEMPLATE["Retrieve Stored Template"]
RET_TEMPLATE --> GET_CLIENT_DATA["Get Client Data (Ephemeral)"]
GET_CLIENT_DATA --> PROCESS_DOC["Process Document Content (Ephemeral)"]
PROCESS_DOC --> VALIDATE["Validate Against Stored Rules"]
VALIDATE --> STORE_RESULTS["Store Validation Results (Metadata)"]
STORE_RESULTS --> CLEAR_MEM["Clear Memory"]
CLEAR_MEM --> END(["Return Results Without Storing Content"])
```

**Diagram sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L320-L362)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L358-L374)

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/database.py](file://app/core/database.py#L204-L247)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L358-L374)

### Client-Side Validation Engines
Client applications implement a 5-level hierarchical validator system:
- Level 1: Universal validators (apply to all documents)
- Level 2: Practice area validators
- Level 3: Specialization validators
- Level 4: Document type validators
- Level 5: Jurisdiction validators

Engines support encrypted rule decryption, rule filtering by context, and validation result aggregation. Analytics events are logged with metadata only.

```mermaid
sequenceDiagram
participant EXT as "Browser Extension"
participant DESK as "Desktop App"
participant WORD as "Word Add-in"
participant SVC as "DRAFT Service"
EXT->>SVC : "GET /api/v1/validation-rules/sync"
SVC-->>EXT : "Encrypted Rules"
EXT->>EXT : "Decrypt Rules Locally"
EXT->>EXT : "Filter by Context"
EXT->>EXT : "Validate Document"
EXT->>SVC : "POST /api/v1/validation/analytics (Metadata)"
SVC-->>EXT : "200 OK"
DESK->>SVC : "GET /api/v1/validation-rules/sync"
SVC-->>DESK : "Encrypted Rules"
DESK->>DESK : "Decrypt Rules Locally"
DESK->>DESK : "Validate Document"
DESK->>SVC : "POST /api/v1/validation/analytics (Metadata)"
SVC-->>DESK : "200 OK"
WORD->>SVC : "GET /api/v1/validation-rules/sync"
SVC-->>WORD : "Encrypted Rules"
WORD->>WORD : "Decrypt Rules Locally"
WORD->>WORD : "Validate Document"
WORD->>SVC : "POST /api/v1/validation/analytics (Metadata)"
SVC-->>WORD : "200 OK"
```

**Diagram sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)

**Section sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)

### API Gateway Pattern and Tenant Access
The DRAFT Service acts as an API gateway for tenant access:
- Tenant App calls DRAFT Service directly using tenant-scoped API keys.
- SaaS Admin uses admin API keys for global management.
- Security middleware normalizes X-API-Key to Authorization: Bearer for unified auth handling.
- Tenant isolation enforced via API key access levels and request headers.

```mermaid
sequenceDiagram
participant TENANT as "Tenant App"
participant SEC as "Security Middleware"
participant AUTH as "Authentication"
participant API as "API Router"
participant DB as "Database"
TENANT->>SEC : "Request with X-API-Key"
SEC->>SEC : "Convert to Authorization : Bearer"
SEC->>AUTH : "Validate API Key"
AUTH->>DB : "Lookup API Key"
DB-->>AUTH : "Key Details"
AUTH-->>SEC : "Access Level + Tenant ID"
SEC-->>API : "Authorized Request"
API->>DB : "Tenant Isolated Operations"
DB-->>API : "Results"
API-->>TENANT : "Response"
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L425)
- [app/core/auth.py](file://app/core/auth.py#L140-L198)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

### Template Management and Inheritance
The template system supports attorney-created templates and optional inheritance:
- Templates are attorney’s work product (not client data) and stored securely.
- Templates include merge fields and validation rule associations.
- Template manager enforces tenant isolation and provides listing, filtering, and usage tracking.

```mermaid
classDiagram
class Template {
+UUID id
+string template_name
+string template_content
+string template_format
+JSON merge_fields
+UUID[] validation_rule_ids
+boolean is_active
+boolean is_public
+UUID tenant_id
+integer usage_count
+datetime last_used_at
+to_dict(include_content) dict
+increment_usage() void
}
class TemplateManagerService {
+create_template(...) Template
+get_template_by_id(UUID, tenant_id) Template
+list_templates(...) Dict
+update_template(UUID, updates) Template
+archive_template(UUID, tenant_id) bool
+increment_usage(UUID) void
+get_popular_templates(UUID, practice_area, limit) List
}
TemplateManagerService --> Template : "manages"
```

**Diagram sources**
- [app/models/template.py](file://app/models/template.py#L1-L146)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)

**Section sources**
- [app/models/template.py](file://app/models/template.py#L1-L146)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L106-L163)

### Compliance Monitoring and Reporting
The compliance service generates reports, tracks failure rates, and evaluates ABA Model Rules compliance:
- Generates compliance reports with failure rates and practice area breakdowns.
- Identifies most failed rules and provides recommendations.
- Checks zero-knowledge compliance by scanning analytics notes and validating schema.

```mermaid
flowchart TD
GEN["Generate Compliance Report"] --> FETCH["Fetch Analytics Events"]
FETCH --> STATS["Compute Totals & Failure Rates"]
STATS --> RULES["Identify Most Failed Rules"]
STATS --> BREAKDOWN["Practice Area Breakdown"]
RULES --> REC["Generate Recommendations"]
BREAKDOWN --> REC
REC --> OUTPUT["Return Report"]
```

**Diagram sources**
- [app/services/compliance.py](file://app/services/compliance.py#L39-L132)

**Section sources**
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)

### Database Schema and Zero-Knowledge Validation
The PostgreSQL schema defines core tables for validation rules, templates, analytics, sync logs, and API keys. Zero-knowledge safeguards include:
- Strict schema validation to prevent forbidden columns.
- Triggers for updated timestamps.
- Indexes optimized for tenant isolation and filtering.

```mermaid
erDiagram
VALIDATION_RULES {
uuid id PK
integer validator_level
string validator_name
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
string jurisdiction_court
jsonb validator_config
text error_message
text warning_message
text info_message
string severity
boolean is_active
boolean is_required
integer version
uuid[] depends_on_rule_ids
uuid created_by
timestamptz created_at
timestamptz updated_at
timestamptz archived_at
text notes
}
TEMPLATES {
uuid id PK
string template_name
text template_description
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
text template_content
string template_format
jsonb merge_fields
uuid[] validation_rule_ids
integer version
boolean is_active
boolean is_public
uuid tenant_id
integer usage_count
timestamptz last_used_at
uuid created_by
timestamptz created_at
timestamptz updated_at
timestamptz archived_at
text notes
}
VALIDATION_ANALYTICS {
uuid id PK
string event_type
timestamptz event_timestamp
uuid tenant_id
uuid user_id
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
integer total_rules_checked
integer rules_passed
integer rules_failed
integer rules_warned
uuid[] failed_rule_ids
integer validation_duration_ms
string client_type
string client_version
uuid session_id
boolean is_compliance_issue
text notes
}
SYNC_LOG {
uuid id PK
timestamptz sync_timestamp
string sync_type
uuid tenant_id
uuid user_id
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
integer rules_synced
integer rules_version
string client_type
string client_version
string device_id
string sync_status
text sync_error
integer sync_duration_ms
integer data_size_bytes
uuid session_id
}
API_KEYS {
uuid id PK
text encrypted_key UK
string access_level
uuid tenant_id
text description
boolean is_active
timestamptz expires_at
timestamptz last_used_at
integer usage_count
integer rate_limit_per_minute
integer rate_limit_per_hour
uuid created_by
timestamptz created_at
timestamptz revoked_at
}
```

**Diagram sources**
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L27-L458)

**Section sources**
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [app/core/database.py](file://app/core/database.py#L204-L247)

## Dependency Analysis
The system exhibits low coupling and high cohesion:
- FastAPI application depends on configuration, database, and security middleware.
- API router composes endpoint modules with minimal cross-dependencies.
- Services encapsulate domain logic and depend on models and database sessions.
- Clients depend on the backend for encrypted rule sync and analytics logging.

```mermaid
graph TB
MAIN["app/main.py"] --> CFG["app/core/config.py"]
MAIN --> DB["app/core/database.py"]
MAIN --> SEC["app/core/security_middleware.py"]
MAIN --> ROUTER["app/api/v1/router.py"]
ROUTER --> AUTH["app/core/auth.py"]
ROUTER --> VALIDATION_EP["app/api/v1/endpoints/validation.py"]
ROUTER --> TENANT_RULES_EP["app/api/v1/endpoints/tenant_rules.py"]
VALIDATION_EP --> VAL_ENG["app/services/validation_engine.py"]
VALIDATION_EP --> DB
TENANT_RULES_EP --> TPL_MGR["app/services/template_manager.py"]
TPL_MGR --> TPL_MODEL["app/models/template.py"]
SEC --> AUTH
AUTH --> DB
DB --> DB_SCHEMA["database/schemas/draft.sql"]
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L200)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L1-L200)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [app/models/template.py](file://app/models/template.py#L1-L146)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

## Performance Considerations
- Database connection pooling and pre-ping reduce connection overhead.
- Lazy engine initialization enables graceful startup without database configuration during development.
- Request size limits and endpoint-specific timeouts prevent resource exhaustion.
- Indexes on frequently filtered columns (practice area, document type, jurisdiction) optimize query performance.
- Analytics batching and configurable flush intervals balance telemetry overhead with responsiveness.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Zero-knowledge compliance validation failures: Review configuration keys and schema validation to ensure forbidden columns are absent.
- Database connectivity problems: Use health endpoints and connection checks; verify environment variables and network access.
- Authentication errors: Confirm API key presence, validity, and access level; ensure X-API-Key header normalization.
- Request size errors: Reduce payload sizes or adjust endpoint-specific limits.
- Audit logging: Verify request IDs and security headers; check sanitized error responses.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L425)
- [app/main.py](file://app/main.py#L222-L234)

## Conclusion
The DRAFT Service achieves a robust zero-knowledge architecture by separating stored configuration (templates, rules, metadata) from ephemeral processing of document content and client data. The API gateway pattern ensures tenant isolation and secure access, while multi-layered validation and compliance monitoring uphold legal and regulatory standards. The modular design supports scalability, maintainability, and extensibility across client applications and tenant environments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### System Context Diagrams
```mermaid
graph TB
SAAS_ADMIN["SaaS Admin Platform"] --> |Admin API| DRAFT["DRAFT Service"]
TENANT_APP["Tenant App"] --> |Tenant API| DRAFT
CLIENT_EXT["Browser Extension"] --> |Client-Side Validation| DRAFT
CLIENT_DESKTOP["Desktop App"] --> |Client-Side Validation| DRAFT
CLIENT_WORD["Word Add-in"] --> |Client-Side Validation| DRAFT
DRAFT --> DB["PostgreSQL Database (draft schema)"]
```

**Diagram sources**
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md#L1-L486)
- [app/main.py](file://app/main.py#L1-L252)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)

### Technology Stack and Patterns
- Backend: FastAPI, SQLAlchemy ORM, PostgreSQL
- Authentication: JWT and encrypted API keys
- Security: Middleware for headers, size limits, timeouts, audit logging
- Client-side: JavaScript engines for browser extension, desktop app, and Word add-in
- Compliance: Zero-knowledge architecture, ABA Model Rules alignment, schema validation

[No sources needed since this section provides general guidance]