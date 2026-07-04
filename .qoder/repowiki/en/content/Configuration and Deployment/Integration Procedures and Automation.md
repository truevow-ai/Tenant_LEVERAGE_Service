# Integration Procedures and Automation

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/endpoints/saas_admin_adapter.py](file://app/api/v1/endpoints/saas_admin_adapter.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/core/config.py](file://app/core/config.py)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js)
- [web/saas-admin/analytics-dashboard-page.tsx](file://web/saas-admin/analytics-dashboard-page.tsx)
- [web/saas-admin/compliance-reports-page.tsx](file://web/saas-admin/compliance-reports-page.tsx)
- [web/draft/draft-client.js](file://web/draft/draft-client.js)
- [scripts/integrate-all.ps1](file://scripts/integrate-all.ps1)
- [scripts/configure-all.ps1](file://scripts/configure-all.ps1)
- [scripts/integrate-saas-admin.ps1](file://scripts/integrate-saas-admin.ps1)
- [scripts/integrate-tenant-app.ps1](file://scripts/integrate-tenant-app.ps1)
- [docs/SAAS_ADMIN_DRAFT_INTEGRATION_GUIDE.md](file://docs/SAAS_ADMIN_DRAFT_INTEGRATION_GUIDE.md)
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
This document provides comprehensive integration procedures and automation for the TrueVow DRAFT™ Service. It covers integration with the SaaS Admin dashboard, tenant applications, and client implementations. It explains automated integration scripts, configuration synchronization, dependency management, and API configuration for authentication, endpoint mapping, and data flow patterns. It also details tenant application integration (template deployment, rule synchronization, and client-side configuration), SaaS Admin integration (administrative dashboards, compliance reporting, and analytics), step-by-step deployment guides, troubleshooting, validation procedures, performance validation, monitoring, webhook/event-driven integrations, and real-time synchronization processes.

## Project Structure
The DRAFT Service is a FastAPI application that exposes REST endpoints under /api/v1. It supports two access levels:
- Admin API keys for SaaS Admin management
- Tenant API keys for law firms to manage tenant-specific rules and access tenant analytics

Key integration areas:
- SaaS Admin dashboards for compliance reporting and analytics
- Tenant application UI components for client-side validation
- Automated PowerShell scripts to copy UI components into target repositories
- Centralized configuration and authentication modules

```mermaid
graph TB
subgraph "DRAFT Service"
A_main["app/main.py"]
A_router["app/api/v1/router.py"]
A_auth["app/core/auth_v2.py"]
A_cfg["app/core/config.py"]
A_admin["app/api/v1/endpoints/admin.py"]
A_saa["app/api/v1/endpoints/saas_admin_adapter.py"]
A_tenant["app/api/v1/endpoints/tenant_draft.py"]
end
subgraph "SaaS Admin"
S_ui["web/saas-admin/analytics-dashboard-page.tsx"]
S_cr["web/saas-admin/compliance-reports-page.tsx"]
S_cfg["config/saas-admin-api-config.ts"]
end
subgraph "Tenant App"
T_cli["web/draft/draft-client.js"]
T_cfg["config/tenant-app-api-config.js"]
end
A_main --> A_router
A_router --> A_admin
A_router --> A_saa
A_router --> A_tenant
A_main --> A_auth
A_main --> A_cfg
S_ui --> S_cfg
S_cr --> S_cfg
T_cli --> T_cfg
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/saas_admin_adapter.py](file://app/api/v1/endpoints/saas_admin_adapter.py#L1-L342)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [web/saas-admin/analytics-dashboard-page.tsx](file://web/saas-admin/analytics-dashboard-page.tsx#L1-L366)
- [web/saas-admin/compliance-reports-page.tsx](file://web/saas-admin/compliance-reports-page.tsx#L1-L457)
- [web/draft/draft-client.js](file://web/draft/draft-client.js#L1-L102)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

## Core Components
- Application entry and lifecycle: initializes logging, validates zero-knowledge compliance, checks database connectivity, registers routers, and sets up middleware and exception handlers.
- API router aggregates all endpoint groups (validation, admin, tenant, SaaS Admin adapter, email validation).
- Authentication and authorization: supports admin and tenant access levels, API key hashing and verification, tenant isolation helpers, and rate-limit-aware dependencies.
- Configuration: loads environment variables, computes database URLs, validates zero-knowledge settings, and exposes computed keys for encryption.

Key responsibilities:
- Enforce Bearer token authentication via Authorization header or X-API-Key header.
- Provide admin-only endpoints for rule/template management and analytics.
- Provide tenant-scoped endpoints for statistics, document lists, and analytics.
- Provide SaaS Admin adapter endpoints that accept tenant_id and forward to tenant-specific logic.

**Section sources**
- [app/main.py](file://app/main.py#L27-L84)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L317)
- [app/core/config.py](file://app/core/config.py#L11-L367)

## Architecture Overview
The DRAFT Service follows a zero-knowledge architecture:
- SaaS Admin manages validation rules and templates and generates compliance/analytics reports.
- Tenant applications consume validation rules and perform client-side validation without uploading documents.
- Real-time and near-real-time integrations are achieved via API endpoints and periodic synchronization.

```mermaid
sequenceDiagram
participant SaaS as "SaaS Admin UI"
participant DASH as "DRAFT Service API"
participant AUTH as "Auth/Key Validation"
participant DB as "Database"
SaaS->>DASH : GET /api/v1/admin/validation-rules
DASH->>AUTH : require_admin_access()
AUTH->>DB : authenticate_api_key()
DB-->>AUTH : key_data
AUTH-->>DASH : access_level=admin
DASH->>DB : query rules
DB-->>DASH : rules[]
DASH-->>SaaS : 200 OK + rules
```

**Diagram sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L126)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L242)

## Detailed Component Analysis

### SaaS Admin Adapter Endpoints
Purpose:
- Provide admin-level access to manage tenant-specific rules.
- Accept tenant_id via query parameter or request body.
- Forward to tenant-specific services while enforcing admin privileges.

Key endpoints:
- List tenant rules
- Create tenant rule
- Get tenant rule
- Update tenant rule
- Delete (archive) tenant rule

Data flow:
- Admin API key verified.
- Tenant access validated (admin can access any tenant).
- Service translates SaaS Admin request format to internal rule format and vice versa.

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant API as "SaaS Admin Adapter"
participant SVC as "TenantRulesService"
participant DB as "Database"
Admin->>API : POST /tenant/rules (tenant_id, rule payload)
API->>API : verify_tenant_access(admin)
API->>SVC : create_rule(rule_data)
SVC->>DB : insert rule
DB-->>SVC : rule
SVC-->>API : rule
API-->>Admin : 201 Created + RuleResponse
```

**Diagram sources**
- [app/api/v1/endpoints/saas_admin_adapter.py](file://app/api/v1/endpoints/saas_admin_adapter.py#L140-L190)

**Section sources**
- [app/api/v1/endpoints/saas_admin_adapter.py](file://app/api/v1/endpoints/saas_admin_adapter.py#L1-L342)

### Admin Management Endpoints
Purpose:
- CRUD for validation rules and templates.
- Compliance and analytics endpoints for SaaS Admin dashboards.

Key endpoints:
- Create/update/archive validation rules
- Create/list templates
- Generate compliance report
- Get ABA compliance status
- Get validation usage analytics

```mermaid
flowchart TD
Start(["Admin Request"]) --> CheckAuth["require_admin_access()"]
CheckAuth --> Route{"Endpoint"}
Route --> |Validation Rules| VR["Create/Update/Archive Rules"]
Route --> |Templates| TM["Create/List Templates"]
Route --> |Compliance| CR["Generate Compliance Report"]
Route --> |Analytics| AN["Get Validation Usage"]
VR --> DB["Database Operations"]
TM --> DB
CR --> DB
AN --> DB
DB --> Resp["Return JSON Response"]
Resp --> End(["Done"])
```

**Diagram sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L228)

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)

### Tenant Analytics and Statistics
Purpose:
- Provide tenant-specific analytics and document validation history.
- Enforce tenant access via require_tenant_access.

Key endpoints:
- Get tenant DRAFT statistics
- List tenant documents with filters and pagination
- Get document validation details
- Get tenant analytics (by document type, practice area, timeline)

```mermaid
sequenceDiagram
participant Tenant as "Tenant App"
participant API as "Tenant Draft API"
participant AUTH as "require_tenant_access"
participant DB as "Database"
Tenant->>API : GET /tenant/draft/stats?tenant_id=...
API->>AUTH : verify tenant_id
AUTH-->>API : tenant_id matched
API->>DB : aggregate stats
DB-->>API : counts
API-->>Tenant : 200 OK + stats
```

**Diagram sources**
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L24-L95)

**Section sources**
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)

### Authentication and Authorization
- API key extraction supports Bearer token and X-API-Key headers.
- Admin vs tenant access enforced via access_level.
- Tenant isolation helpers ensure admin can access all tenants while tenant keys are restricted to their tenant_id.
- API key hashing and verification using bcrypt.

```mermaid
flowchart TD
Req["Incoming Request"] --> GetKey["get_api_key_from_header()"]
GetKey --> Auth["authenticate_api_key()"]
Auth --> CheckActive{"is_active?"}
CheckActive --> |No| Deny["401 Unauthorized"]
CheckActive --> |Yes| CheckRevoked{"revoked_at?"}
CheckRevoked --> |Yes| Deny
CheckRevoked --> |No| CheckExpire{"expires_at?"}
CheckExpire --> |Expired| Deny
CheckExpire --> |Valid| Allow["Allow Access"]
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)

### Configuration Management
- Loads environment variables and provides computed properties for database URLs, encryption keys, and CORS settings.
- Validates zero-knowledge compliance by rejecting forbidden configuration keys.
- Provides environment-aware behavior for development vs production.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L367)

### SaaS Admin UI Integration
- Analytics dashboard page fetches analytics data from DRAFT service using Bearer token authentication.
- Compliance reports page generates and exports reports via DRAFT service endpoints.
- API configuration centralizes DRAFT service URL and API key retrieval.

**Section sources**
- [web/saas-admin/analytics-dashboard-page.tsx](file://web/saas-admin/analytics-dashboard-page.tsx#L1-L366)
- [web/saas-admin/compliance-reports-page.tsx](file://web/saas-admin/compliance-reports-page.tsx#L1-L457)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)

### Tenant App Client Integration
- DraftClient encapsulates API calls for validation, rule retrieval, and history.
- Supports document text validation and file upload validation.
- Uses Bearer token and X-API-Key headers.

**Section sources**
- [web/draft/draft-client.js](file://web/draft/draft-client.js#L1-L102)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

### Automated Integration Scripts
- integrate-all.ps1 orchestrates tenant app and SaaS Admin integration steps.
- integrate-tenant-app.ps1 copies UI assets to the Tenant Application repository.
- integrate-saas-admin.ps1 copies compliance reports UI to the SaaS Admin repository.
- configure-all.ps1 coordinates API endpoint and routing configuration for both integrations.

```mermaid
flowchart TD
Start(["Run integrate-all.ps1"]) --> TA["integrate-tenant-app.ps1"]
TA --> SA["integrate-saas-admin.ps1"]
SA --> Done(["Integration Complete"])
```

**Diagram sources**
- [scripts/integrate-all.ps1](file://scripts/integrate-all.ps1#L1-L39)
- [scripts/integrate-tenant-app.ps1](file://scripts/integrate-tenant-app.ps1#L1-L71)
- [scripts/integrate-saas-admin.ps1](file://scripts/integrate-saas-admin.ps1#L1-L54)

**Section sources**
- [scripts/integrate-all.ps1](file://scripts/integrate-all.ps1#L1-L39)
- [scripts/integrate-tenant-app.ps1](file://scripts/integrate-tenant-app.ps1#L1-L71)
- [scripts/integrate-saas-admin.ps1](file://scripts/integrate-saas-admin.ps1#L1-L54)
- [scripts/configure-all.ps1](file://scripts/configure-all.ps1#L1-L39)

## Dependency Analysis
- app/main.py depends on core configuration, database connectivity, security middleware, and API router.
- API router aggregates endpoint modules and exposes them under /api/v1.
- Endpoint modules depend on authentication dependencies and database sessions.
- SaaS Admin and Tenant App UI components depend on centralized API configuration files.

```mermaid
graph TB
M["app/main.py"] --> R["app/api/v1/router.py"]
R --> EA["app/api/v1/endpoints/admin.py"]
R --> ES["app/api/v1/endpoints/saas_admin_adapter.py"]
R --> ET["app/api/v1/endpoints/tenant_draft.py"]
M --> A["app/core/auth_v2.py"]
M --> C["app/core/config.py"]
S1["web/saas-admin/analytics-dashboard-page.tsx"] --> CS["config/saas-admin-api-config.ts"]
S2["web/saas-admin/compliance-reports-page.tsx"] --> CS
T1["web/draft/draft-client.js"] --> CT["config/tenant-app-api-config.js"]
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/saas_admin_adapter.py](file://app/api/v1/endpoints/saas_admin_adapter.py#L1-L342)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L1-L400)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [web/saas-admin/analytics-dashboard-page.tsx](file://web/saas-admin/analytics-dashboard-page.tsx#L1-L366)
- [web/saas-admin/compliance-reports-page.tsx](file://web/saas-admin/compliance-reports-page.tsx#L1-L457)
- [web/draft/draft-client.js](file://web/draft/draft-client.js#L1-L102)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

## Performance Considerations
- Database URL computation prioritizes external pooler URL for better DNS resolution and connection pooling.
- Analytics batching and flush intervals configurable to balance performance and latency.
- Rate limiting configurable per minute/hour for API keys.
- Logging rotation and retention configurable for operational performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- API key validation failures: verify key format, active status, revocation, and expiration.
- Database connectivity: confirm computed database URL and network access; check logs for connection errors.
- CORS issues: ensure ALLOWED_ORIGINS includes client origins and headers include X-API-Key.
- Zero-knowledge compliance violations: avoid configuring document storage paths; rely on ephemeral processing.

Operational checks:
- Health endpoints: use root and health endpoints to validate service status.
- Request logging: enable request logging for debugging API traffic.
- Exception handling: standardized error responses with sanitized details.

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)
- [app/main.py](file://app/main.py#L221-L234)
- [app/core/config.py](file://app/core/config.py#L331-L362)

## Conclusion
The TrueVow DRAFT™ Service provides a robust, zero-knowledge architecture with clear separation of concerns between SaaS Admin management, tenant analytics, and client-side validation. The provided scripts, configuration files, and endpoint modules enable streamlined integration across SaaS Admin dashboards, tenant applications, and client implementations. Following the documented procedures ensures secure, scalable, and maintainable integrations with reliable authentication, configuration synchronization, and comprehensive analytics.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Step-by-Step Integration Guides

#### SaaS Admin Integration
- Copy compliance reports UI to SaaS Admin repository using integrate-saas-admin.ps1.
- Configure API endpoints and authentication in SaaS Admin using config/saas-admin-api-config.ts.
- Implement analytics dashboard page to call DRAFT service analytics endpoints.
- Generate and export compliance reports via DRAFT service endpoints.

**Section sources**
- [scripts/integrate-saas-admin.ps1](file://scripts/integrate-saas-admin.ps1#L1-L54)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [web/saas-admin/analytics-dashboard-page.tsx](file://web/saas-admin/analytics-dashboard-page.tsx#L1-L366)
- [web/saas-admin/compliance-reports-page.tsx](file://web/saas-admin/compliance-reports-page.tsx#L1-L457)

#### Tenant Application Integration
- Copy customer portal UI files to Tenant Application using integrate-tenant-app.ps1.
- Configure API endpoints and tenant ID retrieval in config/tenant-app-api-config.js.
- Integrate DraftClient in web/draft/draft-client.js to call validation and rule endpoints.
- Implement routing and UI components for validation and rule synchronization.

**Section sources**
- [scripts/integrate-tenant-app.ps1](file://scripts/integrate-tenant-app.ps1#L1-L71)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)
- [web/draft/draft-client.js](file://web/draft/draft-client.js#L1-L102)

#### Automated Integration Execution
- Run integrate-all.ps1 to orchestrate tenant app and SaaS Admin integration steps.
- Use configure-all.ps1 to set up API endpoints and routing for both integrations.

**Section sources**
- [scripts/integrate-all.ps1](file://scripts/integrate-all.ps1#L1-L39)
- [scripts/configure-all.ps1](file://scripts/configure-all.ps1#L1-L39)

### API Configuration and Authentication
- Authentication: Bearer token via Authorization header or X-API-Key header.
- Admin endpoints: require admin API key; tenant endpoints: require tenant API key.
- Tenant isolation: admin keys can access any tenant; tenant keys are restricted to their tenant_id.

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L317)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

### Data Flow Patterns
- Admin management: SaaS Admin calls admin endpoints to manage rules/templates and analytics.
- Tenant analytics: Tenant App calls tenant endpoints to retrieve statistics and document history.
- Client-side validation: Tenant App calls validation endpoints to validate documents locally.

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L326-L393)
- [app/api/v1/endpoints/tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L24-L397)
- [web/draft/draft-client.js](file://web/draft/draft-client.js#L34-L99)

### Webhook and Event-Driven Integrations
- The current codebase does not implement webhooks or event-driven integrations.
- Recommended approach: implement server-sent events (SSE) or asynchronous task queues for real-time notifications.
- Ensure event payloads exclude document content and client data to maintain zero-knowledge compliance.

[No sources needed since this section provides general guidance]

### Monitoring Integration Health
- Use health endpoints to validate service status.
- Enable request logging for debugging.
- Monitor analytics endpoints for validation usage trends.
- Track API key usage and revocations via admin endpoints.

**Section sources**
- [app/main.py](file://app/main.py#L221-L234)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L371-L393)

### Integration Testing Procedures
- Validate authentication with admin and tenant API keys.
- Test rule creation, update, and archival flows.
- Verify analytics and compliance report generation.
- Confirm tenant analytics and document history retrieval.
- Perform end-to-end validation using DraftClient.

**Section sources**
- [docs/SAAS_ADMIN_DRAFT_INTEGRATION_GUIDE.md](file://docs/SAAS_ADMIN_DRAFT_INTEGRATION_GUIDE.md#L394-L762)
- [web/draft/draft-client.js](file://web/draft/draft-client.js#L34-L99)