# API Keys Table

<cite>
**Referenced Files in This Document**
- [auth_v2.py](file://app/core/auth_v2.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [security_middleware.py](file://app/core/security_middleware.py)
- [config.py](file://app/core/config.py)
- [DRAFT_API_DOCUMENTATION.md](file://rules/DRAFT_API_DOCUMENTATION.md)
- [router.py](file://app/api/v1/router.py)
- [background.js](file://client/browser_extension/background.js)
- [main.js](file://client/desktop_app/main.js)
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
This document provides comprehensive coverage of the API keys table implementation, focusing on authentication and authorization, key hashing, access level classification, tenant association, rate limiting, lifecycle management, usage tracking, and security considerations. It also explains integration with the security middleware and how API keys are validated across client implementations.

## Project Structure
The API key system spans several modules:
- Core authentication and authorization logic
- ORM model definition for the API keys table
- Database migration defining the schema
- Security middleware for header normalization and audit logging
- Configuration management for encryption keys and rate limits
- Client integrations demonstrating API key usage

```mermaid
graph TB
subgraph "Core"
A["auth_v2.py<br/>Authentication & Authorization"]
C["config.py<br/>Configuration & Keys"]
M["security_middleware.py<br/>Header Normalization & Audit"]
end
subgraph "Data Layer"
B["validation_rule_v2.py<br/>APIKey Model"]
D["001_initial_schema_v2.py<br/>DB Migration"]
end
subgraph "Clients"
E["background.js<br/>Browser Extension"]
F["main.js<br/>Desktop App"]
end
A --> B
A --> C
M --> A
B --> D
E --> A
F --> A
```

**Diagram sources**
- [auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L134-L173)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L51-L100)
- [background.js](file://client/browser_extension/background.js#L138-L157)
- [main.js](file://client/desktop_app/main.js#L334-L342)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L134-L173)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L51-L100)
- [router.py](file://app/api/v1/router.py#L1-L84)

## Core Components
- APIKey model: Defines the schema, constraints, indexes, and fields for API keys.
- Authentication and authorization helpers: Generate keys, hash with bcrypt, authenticate, enforce access levels, and manage lifecycle.
- Security middleware: Converts X-API-Key to Authorization header, validates UUIDs, enforces request size limits, and logs audit entries.
- Configuration: Manages encryption keys for zero-knowledge compliance and rate limit defaults.
- Clients: Demonstrate Authorization header usage and endpoint integration.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [auth_v2.py](file://app/core/auth_v2.py#L36-L201)
- [security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [config.py](file://app/core/config.py#L51-L100)

## Architecture Overview
The API key system follows a zero-knowledge architecture:
- Keys are hashed with bcrypt (not encrypted) and stored as key_hash.
- Access levels classify keys as tenant, admin, or external.
- Tenant association is enforced via constraints ensuring tenant keys have tenant_id and admin keys do not.
- Usage tracking records last_used_at and usage_count per key.
- Rate limits are configurable per key and exposed via response headers.
- Security middleware normalizes headers and logs audit events.

```mermaid
sequenceDiagram
participant Client as "Client"
participant MW as "SecurityMiddleware"
participant Auth as "auth_v2.authenticate_api_key"
participant DB as "PostgreSQL APIKey"
Client->>MW : "Request with Authorization/X-API-Key"
MW->>MW : "Normalize X-API-Key to Authorization"
MW->>Auth : "Invoke authentication"
Auth->>DB : "Lookup by key_prefix"
DB-->>Auth : "APIKey record"
Auth->>Auth : "Verify bcrypt hash"
Auth->>DB : "Update last_used_at, usage_count"
Auth-->>MW : "Key data (access_level, tenant_id)"
MW-->>Client : "Response with rate limit headers"
```

**Diagram sources**
- [security_middleware.py](file://app/core/security_middleware.py#L320-L327)
- [auth_v2.py](file://app/core/auth_v2.py#L130-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L464-L466)

## Detailed Component Analysis

### API Keys Table Schema and Model
The API keys table stores:
- key_hash: bcrypt-hashed API key (unique)
- key_prefix: first 12 characters for efficient lookup
- access_level: tenant, admin, or external
- tenant_id: associated tenant (nullable for admin)
- Status fields: is_active, revoked_at, expires_at
- Usage tracking: last_used_at, usage_count
- Rate limiting: rate_limit_per_minute, rate_limit_per_hour
- Administrative: created_by, created_at

Constraints ensure:
- access_level is one of tenant/admin/external
- tenant keys have tenant_id; admin keys do not
- Indexes on tenant_id, is_active, access_level, expires_at, key_prefix

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L134-L173)

### Authentication and Authorization
- Key generation: Random 40-character suffix prefixed with a constant.
- Hashing: bcrypt with gensalt; verification uses bcrypt.checkpw.
- Header extraction: Accepts Authorization: Bearer <api_key> or X-API-Key (normalized by middleware).
- Authentication flow: Lookup by key_prefix, verify hash, check active/revoked/expired, update usage counters.
- Authorization dependencies: require_admin_access, require_tenant_access, require_any_access.
- Tenant isolation helpers: verify_tenant_access and get_tenant_filter enforce access boundaries.

```mermaid
flowchart TD
Start(["Authenticate API Key"]) --> GetPrefix["Extract key_prefix from raw key"]
GetPrefix --> Lookup["Query APIKey by key_prefix"]
Lookup --> Found{"Record found?"}
Found --> |No| Invalid["401 Invalid API key"]
Found --> |Yes| VerifyHash["bcrypt.checkpw against key_hash"]
VerifyHash --> HashMatch{"Matches?"}
HashMatch --> |No| Invalid
HashMatch --> CheckActive["Check is_active"]
CheckActive --> Active{"Active?"}
Active --> |No| Inactive["401 Inactive"]
Active --> CheckRevoked["Check revoked_at"]
CheckRevoked --> Revoked{"Revoked?"}
Revoked --> |Yes| RevokedErr["401 Revoked"]
Revoked --> CheckExpiry["Check expires_at"]
CheckExpiry --> Expired{"Expired?"}
Expired --> |Yes| ExpiredErr["401 Expired"]
Expired --> UpdateUsage["Update last_used_at, usage_count"]
UpdateUsage --> ReturnData["Return key data"]
```

**Diagram sources**
- [auth_v2.py](file://app/core/auth_v2.py#L130-L201)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L36-L201)

### Access Level Classification and Tenant Association
- Access levels:
  - tenant: scoped to a tenant_id
  - admin: global access, no tenant_id
  - external: non-customers (pay-per-use)
- Tenant association:
  - Tenant keys must have tenant_id
  - Admin keys must not have tenant_id
- Authorization dependencies:
  - require_admin_access: enforces admin-only
  - require_tenant_access: enforces tenant-only and validates tenant_id presence
  - require_any_access: accepts any valid key

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L441-L452)
- [auth_v2.py](file://app/core/auth_v2.py#L208-L316)

### Rate Limiting System
- Per-key rate limits: rate_limit_per_minute and rate_limit_per_hour are stored per APIKey.
- Default limits are defined in documentation and configuration.
- Response headers: X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset are added by middleware.
- Current implementation: Placeholder for Redis-backed enforcement; future enhancement planned.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L487-L489)
- [DRAFT_API_DOCUMENTATION.md](file://rules/DRAFT_API_DOCUMENTATION.md#L692-L711)
- [security_middleware.py](file://app/core/security_middleware.py#L478-L496)
- [config.py](file://app/core/config.py#L83-L87)

### Key Lifecycle Management
- Creation:
  - create_tenant_api_key: generates key, hashes it, sets access_level=tenant, associates tenant_id, optional expiry, created_by.
  - create_admin_api_key: similar but access_level=admin and tenant_id=None.
- Activation: is_active defaults to True; revoked_at remains None.
- Revocation: revoke_api_key sets is_active=False and records revoked_at.
- Expiration tracking: expires_at is optional; expired keys are rejected during authentication.

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L393-L518)

### Usage Tracking
- last_used_at: updated on successful authentication.
- usage_count: incremented on successful authentication.
- These fields enable monitoring of key utilization.

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L189-L192)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L484-L485)

### Security Considerations
- Key storage: bcrypt hashes only; raw key is never stored.
- Encryption keys: Separate Fernet keys for zero-knowledge rule encryption and API key encryption are managed via configuration.
- Header normalization: Middleware converts X-API-Key to Authorization: Bearer for unified auth handling.
- Audit logging: Middleware logs request_id, method, path, tenant_id, api_key_prefix, status_code, duration_ms, and error details.
- Request size limits: Enforced per endpoint to prevent abuse.
- UUID validation: Strict validation prevents malformed identifiers.

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L50-L74)
- [config.py](file://app/core/config.py#L59-L67)
- [security_middleware.py](file://app/core/security_middleware.py#L320-L327)
- [security_middleware.py](file://app/core/security_middleware.py#L190-L216)
- [security_middleware.py](file://app/core/security_middleware.py#L50-L78)

### Integration with Security Middleware
- Header conversion: If X-API-Key is present and Authorization is not, middleware injects Authorization: Bearer <api_key>.
- Audit logging: Captures request metadata and errors for compliance.
- Error sanitization: Prevents information disclosure in error responses.

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

### Client Integration Examples
- Browser Extension:
  - Uses Authorization: Bearer <api_key> header for analytics logging and rule sync.
  - Demonstrates X-Client-Version header usage.
- Desktop App:
  - Reads apiKey from persistent storage and sends Authorization header.
  - Integrates with main process for settings and notifications.

**Section sources**
- [background.js](file://client/browser_extension/background.js#L138-L157)
- [background.js](file://client/browser_extension/background.js#L202-L229)
- [main.js](file://client/desktop_app/main.js#L334-L342)

## Dependency Analysis
The authentication and authorization logic depends on:
- SQLAlchemy ORM model for APIKey
- Database session for persistence
- bcrypt for hashing and verification
- FastAPI security for HTTP Bearer handling
- Configuration for computed keys and rate limits

```mermaid
graph LR
Auth["auth_v2.py"] --> Model["APIKey (validation_rule_v2.py)"]
Auth --> Config["config.py"]
Auth --> DB["PostgreSQL"]
MW["security_middleware.py"] --> Auth
Client["Clients"] --> MW
```

**Diagram sources**
- [auth_v2.py](file://app/core/auth_v2.py#L25-L26)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L427)
- [config.py](file://app/core/config.py#L51-L100)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L25-L26)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L427)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

## Performance Considerations
- Hashing cost: bcrypt with gensalt balances security and performance; consider tuning parameters in production.
- Lookup strategy: Using key_prefix reduces hash comparison overhead by narrowing candidates.
- Indexes: Ensure optimal performance on key_prefix, tenant_id, access_level, is_active, expires_at.
- Rate limiting: Placeholder implementation should be backed by Redis for distributed enforcement.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Invalid API key format: Ensure the key starts with the expected prefix and is sent via Authorization: Bearer or X-API-Key.
- Invalid API key: Key not found by prefix or hash mismatch.
- Inactive or revoked: Check is_active and revoked_at fields.
- Expired key: Verify expires_at is in the future.
- Insufficient permissions: Confirm access_level meets endpoint requirements.
- Rate limit exceeded: Monitor X-RateLimit-* headers and adjust limits.

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L113-L127)
- [auth_v2.py](file://app/core/auth_v2.py#L155-L187)
- [DRAFT_API_DOCUMENTATION.md](file://rules/DRAFT_API_DOCUMENTATION.md#L652-L667)

## Conclusion
The API keys table implementation provides a robust, zero-knowledge authentication and authorization system with strong tenant isolation, usage tracking, and extensible rate limiting. The design integrates seamlessly with the security middleware and supports multiple client implementations while maintaining strict security and compliance standards.

## Appendices

### API Key Creation Examples
- Tenant API key: Generated with access_level=tenant and tenant_id set; optional expiry and created_by.
- Admin API key: Generated with access_level=admin and tenant_id=None; optional expiry and created_by.
- External API key: Supported by access_level=external; rate limits differ per level.

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L393-L486)
- [DRAFT_API_DOCUMENTATION.md](file://rules/DRAFT_API_DOCUMENTATION.md#L696-L700)

### Endpoint Integration Notes
- Router registration includes DRAFT endpoints under /api/v1/draft/.
- Clients demonstrate Authorization header usage and endpoint prefixes.

**Section sources**
- [router.py](file://app/api/v1/router.py#L60-L65)
- [background.js](file://client/browser_extension/background.js#L12-L14)
- [main.js](file://client/desktop_app/main.js#L334-L342)