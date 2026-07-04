# API Authentication

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py)
- [app/core/config.py](file://app/core/config.py)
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
This document describes the API authentication system for the TrueVow DRAFT™ Service. It explains how the service supports multi-header authentication using Bearer tokens and X-API-Key headers, validates API keys and UUIDs, sanitizes errors, and enforces access control across endpoint categories (validation, admin, tenant). It also covers token expiration handling, API key scopes, rate limiting headers, and security considerations.

## Project Structure
The authentication system spans several modules:
- Application bootstrap and middleware registration
- Security middleware for header normalization, request size/timeouts, audit logging, and error sanitization
- Authentication and authorization logic for API keys
- Data models for API keys and validation rules
- API routers and endpoints grouped by functional category

```mermaid
graph TB
subgraph "Application"
MAIN["app/main.py"]
ROUTER["app/api/v1/router.py"]
ROUTER_V2["app/api/v1/router_v2.py"]
end
subgraph "Security"
SEC_MW["app/core/security_middleware.py"]
end
subgraph "Auth"
AUTH_V2["app/core/auth_v2.py"]
MODELS["app/models/validation_rule_v2.py"]
end
subgraph "Endpoints"
ADMIN["app/api/v1/endpoints/admin.py"]
ADMIN_TEMPLATES["app/api/v1/endpoints/admin_rule_templates.py"]
TENANT_RULES["app/api/v1/endpoints/tenant_rules.py"]
TEMPLATE_INHERIT["app/api/v1/endpoints/template_inheritance.py"]
VALIDATION["app/api/v1/endpoints/validation.py"]
end
MAIN --> SEC_MW
MAIN --> ROUTER
MAIN --> ROUTER_V2
ROUTER --> ADMIN
ROUTER --> ADMIN_TEMPLATES
ROUTER --> TENANT_RULES
ROUTER --> TEMPLATE_INHERIT
ROUTER --> VALIDATION
SEC_MW --> AUTH_V2
AUTH_V2 --> MODELS
```

**Diagram sources**
- [app/main.py](file://app/main.py#L137-L147)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L20-L64)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L21-L22)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L27-L27)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L27-L27)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L26-L26)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L22-L22)

**Section sources**
- [app/main.py](file://app/main.py#L137-L147)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L20-L64)

## Core Components
- Multi-header authentication: Accepts either Authorization: Bearer <api_key> or X-API-Key: <api_key>. The middleware injects Authorization: Bearer when X-API-Key is provided.
- API key validation: Extracts the key, verifies format, hashes and compares against stored bcrypt hashes, checks activation, revocation, and expiration.
- Access control: Enforces admin-only, tenant-only, or any-access endpoints via dependency decorators.
- UUID validation: Strict RFC 4122 validation for path/query parameters and headers.
- Request sanitization: Error responses are sanitized to avoid leaking internal details.
- Rate limit headers: Response headers indicate limits and remaining quota.
- Audit logging: Structured audit entries capture request metadata and outcomes.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L316)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L41-L77)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L478-L496)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L255-L294)

## Architecture Overview
The authentication flow integrates middleware and endpoint dependencies:

```mermaid
sequenceDiagram
participant Client as "Client"
participant MW as "SecurityMiddleware"
participant Auth as "auth_v2"
participant DB as "Database"
participant Handler as "Endpoint Handler"
Client->>MW : "HTTP Request<br/>Headers : Authorization or X-API-Key"
MW->>MW : "Inject Authorization : Bearer if X-API-Key present"
MW->>Auth : "get_api_key_from_header()"
Auth-->>MW : "Raw API key"
MW->>Auth : "authenticate_api_key(api_key)"
Auth->>DB : "Lookup by key_prefix"
DB-->>Auth : "APIKey record"
Auth->>Auth : "Verify hash, status, expiry"
Auth-->>MW : "Key data {access_level, tenant_id, limits}"
MW->>Handler : "Call endpoint with api_key_data"
Handler-->>Client : "Response + Rate Limit Headers"
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L327)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)

## Detailed Component Analysis

### Multi-Header Authentication
- Header support:
  - Authorization: Bearer <api_key>
  - X-API-Key: <api_key> (converted to Authorization: Bearer by middleware)
- Key extraction and validation:
  - Validates key format (draft_live_* prefix)
  - Uses bcrypt to compare hashed keys stored in the database
  - Checks active, revoked, and expiration status
- Response:
  - On success, returns key metadata including access level and tenant_id
  - On failure, raises HTTP 401/403 with sanitized details

```mermaid
flowchart TD
Start(["Request Received"]) --> CheckAuth["Check Authorization header"]
CheckAuth --> HasAuth{"Has Authorization?"}
HasAuth --> |Yes| ParseAuth["Parse Bearer token"]
HasAuth --> |No| CheckXAPIKey["Check X-API-Key header"]
CheckXAPIKey --> HasXAPIKey{"Has X-API-Key?"}
HasXAPIKey --> |Yes| InjectAuth["Inject Authorization: Bearer"]
HasXAPIKey --> |No| Reject["Reject: Missing auth header"]
InjectAuth --> ValidateFormat["Validate key format (draft_live_)"]
ValidateFormat --> ValidFormat{"Valid format?"}
ValidFormat --> |No| Reject
ValidFormat --> |Yes| Lookup["Lookup by key_prefix"]
Lookup --> Found{"Record found?"}
Found --> |No| Reject
Found --> |Yes| VerifyHash["Verify bcrypt hash"]
VerifyHash --> HashOK{"Hash matches?"}
HashOK --> |No| Reject
HashOK --> CheckStatus["Check active, revoked, expiry"]
CheckStatus --> StatusOK{"All good?"}
StatusOK --> |No| Reject
StatusOK --> ReturnData["Return key data"]
Reject --> End(["Unauthorized"])
ReturnData --> End
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)

### Access Control Patterns
- Admin-only endpoints:
  - require_admin_access enforces access_level == "admin"
  - Used by admin endpoints (e.g., global rule templates)
- Tenant-only endpoints:
  - require_tenant_access enforces access_level == "tenant" and tenant_id is present
  - Used by tenant-specific endpoints (e.g., tenant rules, template inheritance)
- Any-access endpoints:
  - require_any_access accepts any valid API key
  - Used by health checks and low-sensitivity endpoints

```mermaid
flowchart TD
A["require_admin_access"] --> CheckLevel{"access_level == 'admin'?"}
CheckLevel --> |No| Deny403["HTTP 403 Forbidden"]
CheckLevel --> |Yes| AllowAdmin["Proceed"]
T["require_tenant_access"] --> CheckTenant{"access_level == 'tenant' and tenant_id present?"}
CheckTenant --> |No| Deny403
CheckTenant --> |Yes| AllowTenant["Proceed"]
ANY["require_any_access"] --> ValidateKey["authenticate_api_key"]
ValidateKey --> AnyAllow["Proceed"]
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L316)

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L316)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L98-L98)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L95-L95)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L93-L93)

### Endpoint Categories and Authentication
- Admin endpoints:
  - Managed under /api/v1/admin/*
  - Protected by require_admin_access
  - Examples: global rule templates, admin analytics, compliance
- Tenant endpoints:
  - Managed under /api/v1/tenant/*
  - Protected by require_tenant_access
  - Examples: tenant rules, template inheritance, tenant draft
- Validation endpoints:
  - Managed under /api/v1/validation/*
  - Current implementation does not enforce tenant access (commented)
  - Future: add require_tenant_access for server-side validation

```mermaid
graph LR
subgraph "Admin"
A1["/admin/*"] --> ADep["require_admin_access"]
end
subgraph "Tenant"
T1["/tenant/rules/*"] --> TDep["require_tenant_access"]
T2["/tenant/rule-templates/*"] --> TDep
end
subgraph "Validation"
V1["/validation/*"] --> VDep["require_tenant_access (future)"]
end
```

**Diagram sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L34-L65)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L27-L27)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L27-L27)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L26-L26)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L22-L22)

**Section sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L34-L65)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L27-L27)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L27-L27)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L26-L26)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L22-L22)

### UUID Verification and Request Sanitization
- UUID validation:
  - Strict RFC 4122 regex validation for path/query parameters and headers
  - Helper functions validate_path_uuid and validate_query_uuid
- Request sanitization:
  - Middleware converts X-API-Key to Authorization: Bearer for auth pipeline
  - Error sanitizer maps internal errors to safe messages and attaches request_id
  - Audit logging captures request metadata and outcomes

```mermaid
flowchart TD
UStart["Incoming Request"] --> UValidate["Validate UUID in path/query/header"]
UValidate --> UUIDOK{"Valid UUID?"}
UUIDOK --> |No| UErr["HTTP 400 Bad Request"]
UUIDOK --> |Yes| UContinue["Continue processing"]
EStart["Exception raised"] --> ESanitize["sanitize_error()"]
ESanitize --> EResp["Return sanitized JSONResponse"]
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L41-L77)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L41-L77)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)

### Token Expiration Handling and API Key Scopes
- API key expiration:
  - Keys can be configured with expires_at timestamps
  - authenticate_api_key checks expiry and rejects expired keys
- Access scopes:
  - admin: access_level "admin", tenant_id None
  - tenant: access_level "tenant", tenant_id UUID
  - external: access_level "external", tenant_id None (not used in current model)
- Usage tracking:
  - last_used_at and usage_count updated on successful authentication

```mermaid
flowchart TD
KStart["authenticate_api_key"] --> CheckActive{"is_active?"}
CheckActive --> |No| KErr["HTTP 401 Invalid API key"]
CheckActive --> |Yes| CheckRevoked{"revoked_at set?"}
CheckRevoked --> |Yes| KErr
CheckRevoked --> |No| CheckExpiry{"expires_at < now?"}
CheckExpiry --> |Yes| KErr
CheckExpiry --> |No| UpdateStats["Update last_used_at and usage_count"]
UpdateStats --> KDone["Return key data"]
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

### Rate Limiting and Response Headers
- Rate limit headers:
  - add_rate_limit_headers sets X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset
- Per-key limits:
  - APIKey model includes rate_limit_per_minute and rate_limit_per_hour
- Implementation note:
  - Current middleware does not enforce rate limits; use these headers to inform clients

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L478-L496)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L487-L489)

## Dependency Analysis
- Middleware dependency chain:
  - SecurityMiddleware wraps all requests, normalizes headers, validates sizes/timeouts, logs audits, and sanitizes errors
  - Authentication depends on SecurityMiddleware’s normalized Authorization header
- Endpoint dependency chain:
  - Endpoints depend on auth_v2 decorators to enforce access control
  - Endpoints depend on database sessions and services
- Data model dependency:
  - APIKey model stores bcrypt hashes and metadata used by authentication

```mermaid
graph TB
SEC["SecurityMiddleware"] --> AUTH["auth_v2"]
AUTH --> MODELS["APIKey model"]
ROUTER["API Router"] --> ENDPOINTS["Endpoint Handlers"]
ENDPOINTS --> AUTH
ENDPOINTS --> DB["Database Session"]
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

## Performance Considerations
- Key lookup optimization:
  - Lookup by key_prefix reduces bcrypt comparisons to a small subset
- Request size/timeouts:
  - Middleware enforces per-endpoint size and timeout thresholds to protect resources
- Audit logging overhead:
  - Structured logging is lightweight; consider batching in production if needed

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common authentication issues and resolutions:
- Missing or invalid Authorization header:
  - Ensure Authorization: Bearer <api_key> or X-API-Key: <api_key>
  - The middleware will normalize X-API-Key to Authorization: Bearer
- Invalid API key format:
  - Keys must start with the expected prefix; otherwise rejected with 401
- Invalid API key or wrong credentials:
  - Hash mismatch or incorrect key results in 401
- Inactive or revoked key:
  - Keys marked inactive or revoked are rejected with 401
- Expired key:
  - Keys with expires_at in the past are rejected with 401
- Admin access required:
  - Attempting admin-only endpoints with tenant key yields 403
- Tenant access required:
  - Attempting tenant-only endpoints with admin key requires tenant_id presence
- Invalid UUID:
  - Path/query/header UUIDs must match RFC 4122; otherwise 400
- Unexpected error:
  - Internal errors are sanitized and include request_id for correlation

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L316)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L41-L77)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)

## Conclusion
The TrueVow DRAFT™ Service employs a robust multi-header authentication system with strict API key validation, access control enforcement, and comprehensive request sanitization. The architecture supports both Bearer tokens and X-API-Key headers, enforces tenant isolation, and provides structured audit logging and rate limit headers. By following the patterns and guidelines outlined here, integrators can securely and reliably authenticate across admin, tenant, and validation endpoints.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Best Practices for Secure API Integration
- Prefer Authorization: Bearer <api_key> for clarity and standardization
- Rotate API keys regularly and revoke unused keys
- Monitor rate limit headers and implement client-side throttling
- Validate all UUID inputs using provided helpers
- Log request_id for correlation and include it in support tickets
- Use HTTPS in production to protect headers and payloads

[No sources needed since this section provides general guidance]

### Configuration Notes
- JWT secret and encryption keys are managed via settings
- Zero-knowledge compliance is validated at startup
- CORS allows X-API-Key and X-Tenant-ID headers

**Section sources**
- [app/core/config.py](file://app/core/config.py#L53-L67)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/main.py](file://app/main.py#L140-L147)