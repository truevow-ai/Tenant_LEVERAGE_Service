# Service Architecture

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/services/validation_engine.py](file://app/services/validation_engine.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/models/template.py](file://app/models/template.py)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js)
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md)
- [docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md)
- [requirements.txt](file://requirements.txt)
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
This document describes the TrueVow DRAFT™ Service architecture, a FastAPI-based backend that powers multi-tenant legal document compliance validation. The service enforces a zero-knowledge architecture: documents and client data are never stored or transmitted to the server; validation occurs client-side using rules synchronized from the DRAFT service. The system separates administrative and tenant-facing APIs, uses centralized database management with tenant scoping, and implements robust security, lifecycle management, and modular endpoint organization.

## Project Structure
The repository follows a layered, feature-based structure:
- app/: FastAPI application, routers, endpoints, services, models, and core utilities
- config/: client configuration examples for tenant integrations
- database/: schema definitions and migrations
- docs/: architecture and integration documentation
- tests/: integration and unit tests
- requirements.txt: Python dependencies

```mermaid
graph TB
subgraph "Application Layer"
MAIN["app/main.py"]
ROUTER["app/api/v1/router.py"]
ROUTER_V2["app/api/v1/router_v2.py"]
end
subgraph "Core Services"
CONFIG["app/core/config.py"]
DB["app/core/database.py"]
AUTH["app/core/auth.py"]
SEC_MIDDLE["app/core/security_middleware.py"]
end
subgraph "Domain Layer"
MODELS["app/models/*.py"]
SERVICES["app/services/*.py"]
ENDPOINTS["app/api/v1/endpoints/*.py"]
end
MAIN --> ROUTER
MAIN --> SEC_MIDDLE
MAIN --> CONFIG
ROUTER --> ENDPOINTS
ROUTER_V2 --> ENDPOINTS
ENDPOINTS --> SERVICES
SERVICES --> MODELS
SERVICES --> DB
AUTH --> DB
CONFIG --> DB
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L1-L64)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L1-L64)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)

## Core Components
- FastAPI Application: Entry point initializes lifespan, middleware, routes, and exception handlers.
- Centralized Router Pattern: Aggregates modular endpoint groups under a single API prefix.
- Configuration Management: Environment-driven settings with computed values and zero-knowledge validation.
- Database Layer: Lazy-initialized SQLAlchemy engine with connection pooling and tenant-aware sessions.
- Authentication & Authorization: API key validation with access levels and encryption utilities.
- Security Middleware: Validates UUIDs, normalizes headers, enforces request size/timeouts, and sanitizes errors.
- Service Layer: Business logic for rule templates, tenant rules, inheritance, selection, and validation engine.
- Models: SQLAlchemy ORM models for validation rules, templates, and API keys.

**Section sources**
- [app/main.py](file://app/main.py#L86-L235)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/core/config.py](file://app/core/config.py#L11-L367)
- [app/core/database.py](file://app/core/database.py#L23-L161)
- [app/core/auth.py](file://app/core/auth.py#L140-L248)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L125)
- [app/models/template.py](file://app/models/template.py#L18-L99)

## Architecture Overview
The DRAFT service is a standalone FastAPI application exposing two primary API surfaces:
- Admin API (/api/v1/admin): Global rule templates and compliance/analytics management (SaaS Admin).
- Tenant API (/api/v1): Tenant-specific rules, template inheritance, rule selection, and related operations (Tenant App).

```mermaid
graph TB
subgraph "External Clients"
SAAS_ADMIN["SaaS Admin Platform"]
TENANT_APP["Tenant App (Law Firm Portal)"]
CLIENT_SIDE["Browser/Desktop/Word Add-in"]
end
subgraph "DRAFT Service"
FA["FastAPI App"]
SR["Security Middleware"]
AR["Admin Router"]
TR["Tenant Router"]
DB["PostgreSQL (draft schema)"]
end
SAAS_ADMIN --> |"Admin API Key"| FA
TENANT_APP --> |"Tenant API Key"| FA
CLIENT_SIDE --> |"Client-side validation"| SAAS_ADMIN
CLIENT_SIDE --> |"Client-side validation"| TENANT_APP
FA --> SR
SR --> AR
SR --> TR
AR --> DB
TR --> DB
```

**Diagram sources**
- [app/main.py](file://app/main.py#L86-L235)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/database.py](file://app/core/database.py#L23-L161)

**Section sources**
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md#L1-L486)
- [docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md#L1-L459)

## Detailed Component Analysis

### FastAPI Application Bootstrap and Lifespan
- Lifespan events: startup performs zero-knowledge compliance checks, database connectivity verification, and logs service availability; shutdown closes database connections.
- Middleware: SecurityMiddleware first, then CORS; optional request logging enabled by configuration.
- Exception handlers: Centralized sanitization of errors and structured responses.
- Routes: Includes the main API router with versioned endpoints and root/health endpoints.

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant Life as "Lifespan"
participant Sec as "SecurityMiddleware"
participant Router as "API Router"
Client->>App : Start service
App->>Life : __enter__
Life->>Life : validate_zero_knowledge_compliance()
Life->>Life : check_db_connection()
Life-->>App : ready
Client->>Sec : HTTP Request
Sec->>Sec : normalize headers, size/timeouts, audit
Sec->>Router : Forward to route
Router-->>Client : Response
App->>Life : __exit__
Life->>Life : dispose engine
```

**Diagram sources**
- [app/main.py](file://app/main.py#L31-L84)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

**Section sources**
- [app/main.py](file://app/main.py#L31-L84)
- [app/main.py](file://app/main.py#L137-L196)
- [app/main.py](file://app/main.py#L202-L235)

### Centralized Router Pattern and Modular Endpoints
- The main router aggregates modular endpoint modules (validation, admin, tenant, email validation).
- Admin endpoints focus on global templates and compliance/analytics.
- Tenant endpoints cover rule management, template inheritance, and rule selection.
- A secondary router v2 consolidates template and rule management under a unified prefix.

```mermaid
graph LR
MAIN["Main Router (/api/v1)"] --> VALID["validation.py"]
MAIN --> ADMIN["admin.py"]
MAIN --> EMAIL["email_validation.py"]
MAIN --> RULES["validation_rules.py"]
MAIN --> TENANT["tenant_rules.py"]
MAIN --> INHERIT["template_inheritance.py"]
MAIN --> SELECT["rule_selection.py"]
V2["Router v2 (/v1)"] --> ADMIN_RT["admin_rule_templates.py"]
V2 --> TENANT_RT["tenant_rules.py"]
V2 --> INHERIT_RT["template_inheritance.py"]
V2 --> SELECT_RT["rule_selection.py"]
```

**Diagram sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L20-L47)

**Section sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L20-L47)

### Service Layer Separation and Business Logic
- Rules Service v2: Manages global templates, tenant rules, template inheritance, and rule selection.
- Validation Engine: Performs client-side validation using rule sets; service layer orchestrates rule retrieval and selection.
- Models: ValidationRule and Template define domain entities with tenant scoping and inheritance relationships.

```mermaid
classDiagram
class ValidationRule {
+UUID id
+UUID tenant_id
+bool is_template
+UUID inherited_from_template_id
+int validator_level
+string rule_name
+dict validator_config
+bool is_active
+bool is_enabled_for_validation
+int version
}
class Template {
+UUID id
+string template_name
+string practice_area
+string document_type
+string template_format
+list merge_fields
+bool is_active
+UUID tenant_id
}
class GlobalRuleTemplatesService {
+list_templates()
+create_template()
+update_template()
+archive_template()
}
class TenantRulesService {
+list_rules()
+create_rule()
+update_rule()
+archive_rule()
}
class TemplateInheritanceService {
+browse_templates()
+inherit_template()
}
class RuleSelectionService {
+select_rules_for_validation()
}
GlobalRuleTemplatesService --> ValidationRule : "manages"
TenantRulesService --> ValidationRule : "manages"
TemplateInheritanceService --> ValidationRule : "inherits"
RuleSelectionService --> ValidationRule : "selects"
ValidationRule --> Template : "inherited from"
```

**Diagram sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [app/models/template.py](file://app/models/template.py#L18-L146)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L800)

**Section sources**
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L800)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [app/models/template.py](file://app/models/template.py#L18-L146)

### Authentication, Authorization, and Security
- API Key Validation: Extracts keys from Authorization or X-API-Key headers, verifies against encrypted records, and scopes access by tenant.
- Access Levels: Admin, Tenant, External with enforcement in route dependencies.
- Security Middleware: Normalizes headers, validates UUIDs, enforces request size/timeouts, sanitizes errors, and logs audit entries.
- Encryption: Fernet-based encryption for API keys and validation rules synchronization.

```mermaid
flowchart TD
Start(["Incoming Request"]) --> HeaderCheck["Extract API Key<br/>Authorization or X-API-Key"]
HeaderCheck --> ValidateKey["Lookup and decrypt API key"]
ValidateKey --> Expired{"Expired?"}
Expired --> |Yes| Deny["HTTP 401 Unauthorized"]
Expired --> |No| AccessLevel["Check access level"]
AccessLevel --> LevelOK{"Allowed?"}
LevelOK --> |No| Deny403["HTTP 403 Forbidden"]
LevelOK --> |Yes| Next["Proceed to Endpoint"]
Next --> End(["Response"])
Deny --> End
Deny403 --> End
```

**Diagram sources**
- [app/core/auth.py](file://app/core/auth.py#L140-L248)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [app/core/auth.py](file://app/core/auth.py#L140-L248)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)

### Database Layer and Zero-Knowledge Compliance
- Lazy Engine Initialization: Allows import-time without DB config; engine created on first use with configurable pool sizes and UTC timezone.
- Session Factory: Provides scoped sessions with automatic cleanup.
- Zero-Knowledge Checks: Configuration and schema validations ensure no document content is stored.

```mermaid
flowchart TD
Import(["Module Import"]) --> LazyInit["Lazy Engine Creation"]
LazyInit --> UseDB["First DB Operation"]
UseDB --> CreateEngine["Create Engine with Pool Settings"]
CreateEngine --> UTC["Set Timezone UTC"]
UTC --> Ready["Ready for Sessions"]
```

**Diagram sources**
- [app/core/database.py](file://app/core/database.py#L23-L161)

**Section sources**
- [app/core/database.py](file://app/core/database.py#L23-L161)
- [app/core/config.py](file://app/core/config.py#L331-L362)

### Multi-Tenant Model and API Gateways
- Tenant Isolation: API keys carry tenant_id; endpoints enforce tenant scoping; models include tenant_id fields.
- Admin vs Tenant Gateways: Distinct endpoints and access controls; SaaS Admin manages global templates; Tenant App manages tenant-specific rules.
- Client Integration: Tenant App configuration demonstrates API URL and key retrieval patterns.

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant Draft as "DRAFT Service"
participant DB as "PostgreSQL"
Admin->>Draft : POST /api/v1/admin/validation-rules
Draft->>DB : Insert global template
DB-->>Draft : OK
Draft-->>Admin : 201 Created
participant Tenant as "Tenant App"
Tenant->>Draft : GET /api/v1/tenant/validation-rules
Draft->>DB : Query tenant rules
DB-->>Draft : Rules
Draft-->>Tenant : 200 OK
```

**Diagram sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L126)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L125)

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L126)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L125)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

### Service Discovery, Routing, Load Balancing, and Scaling
- Service Discovery: Clients resolve DRAFT_API_URL and use API keys; no internal service discovery is implemented in this repository.
- Routing: Centralized routers aggregate endpoints; middleware normalizes headers and enforces policy.
- Load Balancing: Horizontal scaling is achieved by deploying multiple instances behind a load balancer; database remains centralized with connection pooling.
- Scaling Considerations: Stateless service design, shared database, and client-side validation enable independent tenant scaling.

[No sources needed since this section provides general guidance]

### Inter-Service Communication and API Versioning
- Inter-Service Communication: The DRAFT service exposes REST endpoints consumed by SaaS Admin and Tenant App; no internal microservices are defined in this repository.
- API Versioning: The main router uses /api/v1; a secondary router v2 uses /v1 for consolidated management endpoints. This indicates a versioned approach with clear separation of concerns.

**Section sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L20-L47)

## Dependency Analysis
The application relies on FastAPI, SQLAlchemy, Pydantic, and cryptographic libraries. Dependencies are pinned for stability and Python 3.13 compatibility.

```mermaid
graph TB
FA["FastAPI"] --> UVI["Uvicorn"]
FA --> PYD["Pydantic"]
FA --> PYDS["Pydantic Settings"]
DB["SQLAlchemy"] --> PSYC["psycopg[binary]"]
DB --> ALEMB["Alembic"]
AUTH["Authentication"] --> JOSE["python-jose"]
AUTH --> PASS["passlib[bcrypt]"]
AUTH --> CRYPTO["cryptography"]
HTTP["HTTP Client"] --> HTTPX["httpx"]
HTTP --> AIO["aiohttp"]
LOG["Logging"] --> LOGURU["loguru"]
TEST["Testing"] --> PYTEST["pytest"]
TEST --> ASYNCIO["pytest-asyncio"]
TEST --> COV["pytest-cov"]
DOC["Docs"] --> SWAGGER["OpenAPI/Swagger"]
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L7-L87)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)

## Performance Considerations
- Connection Pooling: Configurable pool size and overflow with pre-ping for reliability.
- Lazy Initialization: Engine created on first use to avoid blocking imports.
- Request Limits: Middleware enforces maximum request sizes and timeouts per endpoint.
- Caching Strategy: Validation rules can be cached client-side; server-side caching is not implemented in this repository.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Database Connectivity: Use health endpoints and connection checks; verify environment variables for database URL and pool settings.
- Authentication Failures: Confirm API key presence and validity; ensure X-API-Key or Authorization headers are correctly formatted.
- UUID Validation Errors: Ensure UUIDs conform to RFC 4122; middleware rejects malformed identifiers.
- Zero-Knowledge Violations: Configuration and schema validations prevent document content storage; review forbidden keys and table definitions.
- Audit Logs: Middleware logs request IDs, durations, and errors; use these identifiers for debugging.

**Section sources**
- [app/main.py](file://app/main.py#L222-L234)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/config.py](file://app/core/config.py#L331-L362)

## Conclusion
The TrueVow DRAFT™ Service implements a robust, zero-knowledge, multi-tenant architecture with a centralized database, strict tenant isolation, and modular endpoint organization. Its FastAPI foundation, comprehensive security middleware, and service-layer separation provide a scalable and maintainable backend suitable for client-side validation workflows and administrative rule management.

## Appendices
- Integration Documentation: See the architecture and alignment documents for detailed integration patterns and best practices.
- Client Configuration: Tenant App configuration demonstrates API URL and key retrieval patterns for seamless integration.

**Section sources**
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md#L1-L486)
- [docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md#L1-L459)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)