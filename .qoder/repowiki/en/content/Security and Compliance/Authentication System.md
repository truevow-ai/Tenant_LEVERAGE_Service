# Authentication System

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [app/core/config.py](file://app/core/config.py)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js)
- [database/migrations/versions/001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [docs/AUTHENTICATION_ARCHITECTURE.md](file://docs/AUTHENTICATION_ARCHITECTURE.md)
- [rules/DRAFT_API_DOCUMENTATION.md](file://rules/DRAFT_API_DOCUMENTATION.md)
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
This document describes the authentication and authorization system for the TrueVow DRAFT™ API. The system implements a multi-layered approach:
- API key authentication for programmatic access (SaaS Admin and Tenant applications)
- Multi-header support allowing either Authorization: Bearer or X-API-Key
- Tenant isolation enforcing that Tenant API keys can only access their own data
- Security middleware handling request validation, audit logging, and error sanitization
- Configuration-driven security keys and rate-limiting hooks
- Integration guidance for client applications and external systems

The system emphasizes zero-knowledge compliance: documents and client data are never stored on the server.

## Project Structure
The authentication system spans several modules:
- Core security middleware for request validation and audit logging
- Authentication modules for API key generation, hashing, and verification
- Database models for API key storage and tenant scoping
- API routers and endpoints demonstrating usage of authentication dependencies
- Configuration management for security keys and runtime settings
- Client integration configurations for SaaS Admin and Tenant App

```mermaid
graph TB
subgraph "Application"
A["app/main.py"]
B["app/core/security_middleware.py"]
C["app/core/auth_v2.py"]
D["app/core/auth.py"]
E["app/models/validation_rule_v2.py"]
F["app/api/v1/router.py"]
G["app/api/v1/endpoints/admin.py"]
H["app/api/v1/endpoints/tenant_rules.py"]
I["app/api/v1/endpoints/validation_rules.py"]
J["app/core/config.py"]
end
subgraph "Clients"
K["config/saas-admin-api-config.ts"]
L["config/tenant-app-api-config.js"]
end
A --> B
A --> F
F --> G
F --> H
F --> I
G --> C
H --> C
I --> D
C --> E
D --> E
B --> J
K --> A
L --> A
```

**Diagram sources**
- [app/main.py](file://app/main.py#L137-L147)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/core/auth.py](file://app/core/auth.py#L140-L197)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L21-L21)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L27-L27)
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L17-L17)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

**Section sources**
- [app/main.py](file://app/main.py#L137-L147)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

## Core Components
- Security Middleware: Converts X-API-Key to Authorization: Bearer, validates request sizes, tracks timing, logs audit entries, sanitizes errors, and adds security headers.
- API Key Authentication v2: Generates secure API keys, hashes with bcrypt, verifies keys, enforces tenant isolation, and supports admin/tenant access checks.
- Legacy API Key Authentication: Provides JWT token creation/verification and encryption/decryption utilities for API keys.
- Database Models: APIKey table stores hashed keys, access levels, tenant associations, and usage tracking.
- Configuration: Centralized settings for secrets, encryption keys, rate limits, and environment controls.
- Client Configurations: Prebuilt configurations for SaaS Admin and Tenant App to integrate with the API.

Key responsibilities:
- Authentication: Accepts Authorization: Bearer or X-API-Key and validates API key format and state.
- Authorization: Enforces access levels (admin vs tenant) and tenant isolation.
- Security: Validates UUIDs, limits request sizes, sanitizes errors, and logs audit events.
- Lifecycle: Supports key creation, rotation, revocation, and usage tracking.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L36-L75)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/core/config.py](file://app/core/config.py#L50-L87)

## Architecture Overview
The authentication architecture combines middleware-driven request handling with application-level authorization and database-backed API key storage.

```mermaid
sequenceDiagram
participant Client as "Client"
participant MW as "SecurityMiddleware"
participant Auth as "Auth v2"
participant DB as "Database"
Client->>MW : "HTTP Request with Authorization or X-API-Key"
MW->>MW : "Convert X-API-Key to Authorization : Bearer"
MW->>Auth : "Extract and verify API key"
Auth->>DB : "Lookup key by prefix and verify hash"
DB-->>Auth : "API key record"
Auth-->>MW : "Key data (access_level, tenant_id)"
MW->>MW : "Validate UUIDs, size limits, timeouts"
MW->>MW : "Audit log and security headers"
MW-->>Client : "Response"
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L327)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L355-L361)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L127)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)

## Detailed Component Analysis

### Security Middleware
Responsibilities:
- Multi-header support: If Authorization header is absent but X-API-Key is present, injects Authorization: Bearer into the request scope.
- Request validation: Enforces content-length limits per endpoint and applies strict UUID validation for identifiers.
- Audit logging: Captures request metadata, status codes, durations, and errors; logs to standard logger and prepares for persistence.
- Error sanitization: Maps internal errors to safe, non-descriptive messages in production; preserves details in development.
- Security headers: Adds X-Content-Type-Options, X-Frame-Options, and X-XSS-Protection to responses.

Operational highlights:
- Request size limits are configurable per endpoint with defaults for general and specialized endpoints.
- Timeout configuration is endpoint-specific to accommodate heavier operations.
- Audit log entries include request_id, method, path, tenant_id, api_key_prefix, status_code, duration_ms, client IP, and user agent.

```mermaid
flowchart TD
Start(["Request Received"]) --> InjectHeader["Inject Authorization: Bearer if X-API-Key present"]
InjectHeader --> ValidateSize["Validate Content-Length vs Path Limits"]
ValidateSize --> ExtractInfo["Extract API Key Prefix and Tenant ID"]
ExtractInfo --> ProcessCall["Invoke Next Handler"]
ProcessCall --> LogAudit["Log Audit Entry"]
LogAudit --> AddHeaders["Add Security Headers"]
AddHeaders --> End(["Response Sent"])
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L327)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L332-L361)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L363-L424)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L190-L248)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L255-L294)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)

### API Key Authentication v2
Responsibilities:
- Key generation: Creates cryptographically strong API keys with a fixed prefix format.
- Hashing and verification: Uses bcrypt to hash keys at rest; compares provided key against stored hash.
- Lookup: Uses the first 12 characters of the key as a prefix to efficiently locate candidate records.
- Authentication: Validates active state, revocation, and expiration; updates usage counters.
- Authorization: Provides dependency functions to require admin, tenant, or any access level; enforces tenant isolation.

Tenant isolation helpers:
- verify_tenant_access: Ensures admin keys can access all tenants; tenant keys can only access their own tenant.
- get_tenant_filter: Returns None for admin (no filter) or the tenant_id for tenant-scoped queries.

API key lifecycle (admin-only):
- create_tenant_api_key: Generates a new tenant API key, hashes it, sets optional expiration, and persists the record.
- create_admin_api_key: Similar for SaaS Admin keys (no tenant association).
- revoke_api_key: Marks a key inactive and records revocation timestamp.

```mermaid
flowchart TD
A["Extract API Key from Header"] --> B["Lookup by Key Prefix"]
B --> C{"Hash Matches?"}
C -- "No" --> E["Reject Unauthorized"]
C -- "Yes" --> D["Validate Active/Revoked/Expired"]
D --> F["Update Usage Counters"]
F --> G["Return Key Data"]
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L127)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L36-L87)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L316)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L323-L386)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L393-L518)

### Legacy API Key Authentication (JWT + Encryption)
This module provides complementary capabilities:
- JWT token creation and verification for short-lived sessions.
- Encryption/decryption utilities for API keys (legacy approach; v2 uses bcrypt hashing).
- Placeholder rate limiting hook for future Redis-backed implementation.

Operational notes:
- Token creation encodes issuer data with expiration; verification decodes and validates signature.
- Encryption uses Fernet symmetric encryption; decryption reverses the process.
- Rate limiting is currently a no-op and marked for Redis implementation.

**Section sources**
- [app/core/auth.py](file://app/core/auth.py#L24-L81)
- [app/core/auth.py](file://app/core/auth.py#L87-L124)
- [app/core/auth.py](file://app/core/auth.py#L298-L316)

### Database Models: APIKey
The APIKey table stores:
- key_hash: bcrypt-hashed API key (not encrypted)
- key_prefix: first 12 characters for efficient lookup
- access_level: tenant, admin, or external
- tenant_id: associated tenant (null for admin keys)
- status: is_active, expires_at, revoked_at
- usage tracking: last_used_at, usage_count
- rate limits: per minute and per hour
- administrative fields: created_by, created_at

Constraints ensure:
- Access level semantics (tenant must have tenant_id; admin must not)
- Indexes for tenant_id, is_active, access_level, expires_at, and key_prefix

**Section sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [database/migrations/versions/001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L141-L161)

### Configuration Management
Settings include:
- Secrets and algorithms for JWT tokens
- API key encryption keys and rules encryption keys
- Rate limits and CORS settings
- Database URLs and connection pooling
- Monitoring and logging toggles

Computed properties:
- secret_key_computed: resolves SECRET_KEY or falls back to DRAFT_SERVICE_API_KEY
- api_key_encryption_key_computed and rules_encryption_key_computed: derive keys with safe development fallbacks

**Section sources**
- [app/core/config.py](file://app/core/config.py#L50-L87)
- [app/core/config.py](file://app/core/config.py#L202-L260)

### Client Integration Configurations
- SaaS Admin configuration: Provides API base URL and a function to retrieve the API key from environment or auth system, along with endpoint definitions.
- Tenant App configuration: Supplies API base URL and a function to retrieve the API key from environment, window, auth system, or localStorage, plus tenant ID retrieval.

These configs guide clients on how to attach Authorization headers and integrate with the API.

**Section sources**
- [config/saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [config/tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

### API Endpoints and Authentication Dependencies
- Admin endpoints: Require admin access using require_admin_access dependency.
- Tenant endpoints: Require tenant access using require_tenant_access dependency.
- Validation rules sync: Demonstrates tenant-only access for rule synchronization.

These endpoints illustrate how authentication dependencies are applied to route handlers.

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L126)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L89-L115)
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)

## Dependency Analysis
The authentication system exhibits clear separation of concerns:
- app/main.py registers SecurityMiddleware before CORS and wires up routers.
- SecurityMiddleware depends on configuration and performs cross-cutting validations.
- Authentication v2 depends on database sessions and models for key verification and tenant isolation.
- Endpoints depend on authentication dependencies to enforce access levels.

```mermaid
graph LR
Main["app/main.py"] --> SecMW["app/core/security_middleware.py"]
Main --> Router["app/api/v1/router.py"]
Router --> AdminEP["app/api/v1/endpoints/admin.py"]
Router --> TenantEP["app/api/v1/endpoints/tenant_rules.py"]
Router --> SyncEP["app/api/v1/endpoints/validation_rules.py"]
AdminEP --> AuthV2["app/core/auth_v2.py"]
TenantEP --> AuthV2
SyncEP --> AuthLegacy["app/core/auth.py"]
AuthV2 --> Models["app/models/validation_rule_v2.py"]
SecMW --> Config["app/core/config.py"]
```

**Diagram sources**
- [app/main.py](file://app/main.py#L137-L147)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L15-L21)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L23-L27)
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L14-L17)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L201)
- [app/core/auth.py](file://app/core/auth.py#L140-L197)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/core/config.py](file://app/core/config.py#L1-L367)

**Section sources**
- [app/main.py](file://app/main.py#L137-L147)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

## Performance Considerations
- Key lookup efficiency: Using key_prefix reduces database scans to a small subset.
- Hash verification cost: bcrypt verification is CPU-intensive; minimize unnecessary checks by validating presence and state early.
- Request size limits: Prevent large payloads from overwhelming downstream services.
- Audit logging: Keep audit entries minimal and avoid heavy computation in hot paths.
- Rate limiting: The current implementation is a no-op; plan to integrate Redis-backed counters for production.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Invalid API key or missing authorization header: Ensure the client sends Authorization: Bearer <api_key> or X-API-Key: <api_key>.
- Invalid API key format: Keys must match the expected prefix format; reject malformed keys early.
- Expired or revoked key: Confirm key expiration and revocation timestamps; regenerate or revoke as needed.
- Insufficient permissions: Admin endpoints require admin access; tenant endpoints require tenant access.
- Tenant isolation violation: Tenant keys cannot access other tenants’ data; verify tenant_id matching.
- Request too large: Respect endpoint-specific size limits; reduce payload or split operations.
- Unexpected errors: Review sanitized error responses and internal logs; production hides internal details.

Error handling procedures:
- SecurityMiddleware sanitizes errors and logs internal exceptions with request_id for correlation.
- General exception handlers map unhandled errors to sanitized JSON responses with error_code and request_id.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L395-L424)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L161-L187)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L323-L355)
- [rules/DRAFT_API_DOCUMENTATION.md](file://rules/DRAFT_API_DOCUMENTATION.md#L652-L710)

## Conclusion
The TrueVow DRAFT™ API employs a robust, layered authentication system:
- Multi-header support enables flexible client integration.
- Strong API key management with hashing, tenant isolation, and lifecycle controls.
- Comprehensive security middleware for validation, auditing, and error handling.
- Clear separation of concerns and modular design supporting maintainability and extensibility.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Authentication Flow Diagrams

#### Multi-Header Support Flow
```mermaid
flowchart TD
A["Client sends Authorization or X-API-Key"] --> B{"Has Authorization?"}
B -- "No" --> C["Has X-API-Key?"]
C -- "Yes" --> D["Inject Authorization: Bearer into request scope"]
C -- "No" --> E["Reject Missing Credentials"]
B -- "Yes" --> F["Proceed to Auth"]
D --> F
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L327)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L355-L361)

#### Tenant Isolation Enforcement
```mermaid
flowchart TD
A["API Key Data"] --> B{"Access Level"}
B --> |admin| C["Allow All Tenants"]
B --> |tenant| D["Compare tenant_id"]
D --> |Match| E["Allow"]
D --> |Mismatch| F["Deny"]
B --> |external| G["Deny"]
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L323-L355)

### API Key Lifecycle Management
- Generation: Use secure random generation with a fixed prefix.
- Rotation: Create a new key, update references, and revoke old key.
- Revocation: Mark as inactive and record revocation timestamp.
- Access control: Enforce via dependencies and tenant isolation helpers.

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L393-L518)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

### Security Best Practices
- Store API keys securely in environment variables or secret managers.
- Transmit keys over HTTPS/TLS only.
- Rotate keys regularly and revoke compromised keys immediately.
- Monitor audit logs for unusual patterns and implement alerting.
- Validate all inputs and sanitize error responses to avoid information disclosure.

[No sources needed since this section provides general guidance]

### Security Testing Procedures
- Unit tests for authentication dependencies and tenant isolation.
- Integration tests validating multi-header support and request size limits.
- Load tests to evaluate rate limiting behavior and error handling under stress.
- Penetration testing to validate middleware protections and error sanitization.

[No sources needed since this section provides general guidance]

### Monitoring Approaches
- Enable audit logging for all requests and responses.
- Track rate limits and threshold alerts.
- Correlate request_id across logs for incident investigations.
- Monitor error rates and sanitize error responses for production visibility.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L255-L294)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L363-L424)