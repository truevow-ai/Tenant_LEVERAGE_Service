# Service Model Architecture

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py)
- [app/services/template_manager.py](file://app/services/template_manager.py)
- [database/schemas/draft.sql](file://database/schemas/draft.sql)
- [docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md](file://docs/architecture/integration/DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js)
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
This document explains the separate service model architecture for the TrueVow DRAFT™ compliance validation service. It details why DRAFT is implemented as a standalone service rather than being integrated into tenant applications, the centralized database approach shared across all tenants, and the API-based access pattern. It also documents the service boundaries among SaaS Admin, Tenant Applications, and the DRAFT service, the rationale for centralized validator rules and template libraries, and the differences in access patterns compared to tenant-specific services. Finally, it covers deployment topology, scaling considerations, maintenance and update benefits, tenant isolation, and how the architecture supports the zero-knowledge model while enabling efficient rule distribution to client devices.

## Project Structure
The DRAFT service is organized around a FastAPI application with modular components:
- Application entry point and lifecycle management
- Configuration and environment settings
- Database connectivity and schema
- Authentication and authorization
- API routing and endpoint groups
- Business services for rules and templates
- Client-side validation engine
- Documentation and deployment guides

```mermaid
graph TB
subgraph "Application Layer"
MAIN["app/main.py"]
ROUTER["app/api/v1/router.py"]
end
subgraph "Core Services"
CONFIG["app/core/config.py"]
DB["app/core/database.py"]
AUTH["app/core/auth_v2.py"]
end
subgraph "Business Logic"
RULES["app/services/rules_service_v2.py"]
TEMPLATES["app/services/template_manager.py"]
end
subgraph "Endpoints"
ADMIN["app/api/v1/endpoints/admin.py"]
TENANT["app/api/v1/endpoints/tenant_draft.py"]
end
subgraph "Data Layer"
SCHEMA["database/schemas/draft.sql"]
end
subgraph "Client Integration"
CLIENT["client/browser_extension/validation_engine.js"]
end
MAIN --> ROUTER
ROUTER --> ADMIN
ROUTER --> TENANT
ADMIN --> RULES
ADMIN --> TEMPLATES
TENANT --> RULES
RULES --> DB
TEMPLATES --> DB
DB --> SCHEMA
AUTH --> DB
CLIENT --> MAIN
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L1-L878)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)

## Core Components
- Application lifecycle and middleware: The main application initializes logging, validates zero-knowledge compliance, checks database connectivity, registers CORS and security middleware, and exposes health and root endpoints.
- Configuration management: Centralized settings for environment, database URLs, API keys, rate limits, and feature flags with computed properties for encryption keys and database URL normalization.
- Database connectivity: Lazy-initialized SQLAlchemy engine with connection pooling, session management, and zero-knowledge schema validation.
- Authentication and authorization: Two-tier API key system supporting admin and tenant access levels, with tenant isolation helpers and rate-limiting metadata.
- API routing: Aggregation of admin, tenant, and validation endpoints under a unified router with health checks.
- Business services: Rule management (global templates, tenant rules, inheritance, selection) and template management (creation, listing, updates, usage tracking).
- Client-side validation: Zero-knowledge client engine that decrypts rules locally and validates documents in memory.

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L1-L878)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

## Architecture Overview
The DRAFT service follows a separate service model with:
- Centralized database: A single schema shared across tenants with strict zero-knowledge constraints.
- API-first integration: SaaS Admin and Tenant Applications access DRAFT via distinct API endpoints protected by tenant-scoped or admin API keys.
- Zero-knowledge enforcement: Documents and client data are processed ephemerally; only metadata and attorney-defined configurations are stored.
- Client-side validation: Validation rules are distributed to client devices and executed locally to preserve privacy.

```mermaid
graph TB
subgraph "SaaS Admin"
SAAS_ADMIN_UI["SaaS Admin Dashboard"]
SAAS_ADMIN_API["Admin API Key"]
end
subgraph "Tenant Application"
TENANT_UI["Tenant Portal"]
TENANT_API["Tenant API Key"]
end
subgraph "DRAFT Service"
API_GATEWAY["FastAPI Gateway"]
AUTH["Auth v2"]
RULES_SVC["Rules Service v2"]
TPL_SVC["Template Manager"]
DB_LAYER["PostgreSQL Schema"]
end
subgraph "Client Devices"
CLIENT_ENGINE["Client Validation Engine"]
end
SAAS_ADMIN_UI --> SAAS_ADMIN_API --> API_GATEWAY
TENANT_UI --> TENANT_API --> API_GATEWAY
API_GATEWAY --> AUTH
AUTH --> RULES_SVC
AUTH --> TPL_SVC
RULES_SVC --> DB_LAYER
TPL_SVC --> DB_LAYER
CLIENT_ENGINE --> API_GATEWAY
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L1-L878)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

## Detailed Component Analysis

### Service Boundaries and Access Patterns
- SaaS Admin boundary: Admin-only endpoints for creating, listing, updating, and archiving validation rules and templates; global analytics and compliance reporting.
- Tenant boundary: Tenant-only endpoints for listing tenant-specific rules, browsing inherited templates, selecting rules for validation, and retrieving tenant analytics and validation history.
- Access patterns:
  - Admin API key: Required for SaaS Admin endpoints; grants global visibility across tenants.
  - Tenant API key: Required for tenant endpoints; enforces tenant isolation and filters data by tenant_id.
  - Client devices: Download encrypted validation rules and run validation locally without uploading document content.

```mermaid
sequenceDiagram
participant SA as "SaaS Admin"
participant TA as "Tenant App"
participant DS as "DRAFT Service"
participant DB as "PostgreSQL"
SA->>DS : "POST /api/v1/admin/validation-rules"<br/>Authorization : Admin API Key
DS->>DB : "Insert validation rule"
DB-->>DS : "Success"
DS-->>SA : "Rule created"
TA->>DS : "GET /api/v1/tenant/validation-rules"<br/>Authorization : Tenant API Key
DS->>DB : "Query tenant rules"
DB-->>DS : "Rules filtered by tenant"
DS-->>TA : "Tenant rules"
TA->>DS : "GET /api/v1/tenant/analytics"<br/>Authorization : Tenant API Key
DS->>DB : "Aggregate tenant analytics"
DB-->>DS : "Analytics data"
DS-->>TA : "Analytics results"
```

**Diagram sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)

### Centralized Validator Rules Library and Template Library
- Centralized rules: A single validation_rules table stores attorney-defined rules with hierarchical scoping (universal, practice area, specialization, document type, jurisdiction). Admins manage global templates; tenants inherit and customize rules.
- Centralized templates: A templates table stores attorney-created templates (work product) with merge fields and optional tenant ownership. Public templates are shared; private templates belong to specific tenants.
- Benefits:
  - Consistency across tenants
  - Efficient rule distribution to client devices
  - Reduced duplication and improved governance

```mermaid
classDiagram
class ValidationRule {
+uuid id
+integer validator_level
+string validator_name
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+jsonb validator_config
+boolean is_active
+boolean is_required
+integer version
+uuid created_by
+timestamp created_at
+timestamp updated_at
+timestamp archived_at
}
class Template {
+uuid id
+string template_name
+string template_description
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+text template_content
+string template_format
+jsonb merge_fields
+uuid[] validation_rule_ids
+boolean is_active
+boolean is_public
+uuid tenant_id
+integer version
+integer usage_count
+timestamp last_used_at
+uuid created_by
+timestamp created_at
+timestamp updated_at
+timestamp archived_at
}
class APIKey {
+uuid id
+string key_prefix
+string access_level
+uuid tenant_id
+boolean is_active
+timestamp expires_at
+timestamp last_used_at
+integer usage_count
+integer rate_limit_per_minute
+integer rate_limit_per_hour
}
ValidationRule <.. APIKey : "created_by"
Template <.. APIKey : "created_by"
```

**Diagram sources**
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L27-L458)

**Section sources**
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L1-L878)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)

### Zero-Knowledge Architecture and Client-Side Validation
- Zero-knowledge principles:
  - No document content or client data is stored; processing occurs ephemerally in memory.
  - Only metadata (validation results, analytics) and attorney-defined configurations (templates, rules) are persisted.
- Client-side validation:
  - Validation rules are distributed to client devices and decrypted locally.
  - Documents are validated entirely client-side; only aggregated metadata is sent to the service for analytics.

```mermaid
flowchart TD
Start(["Client Action"]) --> FetchRules["Fetch Encrypted Rules"]
FetchRules --> Decrypt["Decrypt Locally"]
Decrypt --> ValidateDoc["Validate Document Locally"]
ValidateDoc --> Aggregate["Aggregate Results"]
Aggregate --> SendMetadata["Send Metadata to DRAFT Service"]
SendMetadata --> End(["Return Results"])
```

**Diagram sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

### API Endpoints and Tenant Analytics
- Admin endpoints: Create, list, update, and archive validation rules and templates; generate compliance reports and analytics.
- Tenant endpoints: Retrieve tenant statistics, list documents processed, fetch detailed validation results, and query analytics filtered by tenant.
- Tenant isolation: All tenant endpoints enforce tenant_id validation and filter data accordingly.

```mermaid
sequenceDiagram
participant TA as "Tenant App"
participant DS as "DRAFT Service"
participant DB as "PostgreSQL"
TA->>DS : "GET /api/v1/tenant/stats?tenant_id={id}"
DS->>DB : "Count validations, compute success rate"
DB-->>DS : "Stats"
DS-->>TA : "Tenant stats"
TA->>DS : "GET /api/v1/tenant/documents?tenant_id={id}&document_type=demand_letter"
DS->>DB : "Filter by tenant and document type"
DB-->>DS : "Documents"
DS-->>TA : "Document list"
```

**Diagram sources**
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L171-L224)

**Section sources**
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L171-L224)

## Dependency Analysis
The DRAFT service exhibits clear separation of concerns:
- Application layer depends on core services for configuration, database, and authentication.
- Endpoint modules depend on business services for rule and template operations.
- Business services depend on the database layer and configuration for runtime behavior.
- Client-side validation depends on the API for encrypted rule distribution.

```mermaid
graph TB
MAIN["app/main.py"] --> CONFIG["app/core/config.py"]
MAIN --> DB["app/core/database.py"]
MAIN --> AUTH["app/core/auth_v2.py"]
ROUTER["app/api/v1/router.py"] --> ADMIN["app/api/v1/endpoints/admin.py"]
ROUTER --> TENANT["app/api/v1/endpoints/tenant_draft.py"]
ADMIN --> RULES["app/services/rules_service_v2.py"]
ADMIN --> TPL["app/services/template_manager.py"]
TENANT --> RULES
RULES --> DB
TPL --> DB
AUTH --> DB
CLIENT["client/browser_extension/validation_engine.js"] --> MAIN
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L1-L878)
- [app/services/template_manager.py](file://app/services/template_manager.py#L1-L323)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

## Performance Considerations
- Database connection pooling: Configurable pool size and overflow with pre-ping to ensure healthy connections.
- Lazy initialization: Database engine is created on first use to support testing and development scenarios.
- Indexing strategy: Dedicated indexes on frequently filtered columns (practice area, document type, jurisdiction, timestamps) improve query performance.
- Caching: Optional caching of validation rules and client tools download links can reduce latency; avoid caching sensitive data or validation history.
- Rate limiting: Built-in rate limits per API key to prevent abuse and ensure fair usage.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Database connectivity: Use the health check endpoint and connection validation utilities to diagnose connectivity issues.
- API key authentication: Verify key format, active status, revocation, and expiration; regenerate keys if necessary.
- Zero-knowledge compliance: Ensure no document content columns exist in the schema and that analytics store only metadata.
- Deployment verification: Follow the deployment guide to validate environment variables, database setup, migrations, and service startup.

**Section sources**
- [app/main.py](file://app/main.py#L221-L234)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)

## Conclusion
The separate service model for DRAFT provides a robust, scalable, and privacy-preserving architecture. By centralizing the validator rules and template libraries, enforcing strict tenant isolation, and implementing a zero-knowledge design, the service enables efficient rule distribution to client devices while maintaining compliance with legal and privacy requirements. The API-first approach and clear service boundaries support independent scaling of SaaS Admin, Tenant Applications, and the DRAFT service, facilitating maintenance, updates, and tenant isolation.

## Appendices

### Deployment Topology and Scaling
- Single DRAFT service instance can serve multiple tenants with a centralized database.
- Horizontal scaling: Multiple instances behind a load balancer; ensure shared database and consistent schema.
- Vertical scaling: Increase database pool size and worker processes; monitor connection usage and query performance.
- Zero-trust network: Enforce HTTPS, restrict CORS origins, and rotate API keys regularly.

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)