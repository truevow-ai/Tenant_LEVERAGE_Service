# Security Model

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/core/config.py](file://app/core/config.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [docs/AUTHENTICATION_ARCHITECTURE.md](file://docs/AUTHENTICATION_ARCHITECTURE.md)
- [client/browser_extension/background.js](file://client/browser_extension/background.js)
- [client/desktop_app/main.js](file://client/desktop_app/main.js)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js)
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
This document defines the multi-layered security model for the TrueVow DRAFT™ Service. It covers authentication and authorization, API key handling with dual header support, UUID validation, request sanitization, audit logging, request size limits, timeouts, and SSRF prevention. It also explains the zero-knowledge architecture that protects attorney-client privileged information through client-side validation and outlines authentication flows for browser extension, desktop app, and Word add-in clients. Finally, it includes threat modeling, attack surface analysis, and controls for data at rest and in transit, along with compliance considerations for legal professional data handling.

## Project Structure
The security model spans the application entrypoint, middleware, authentication modules, configuration, models, and client integrations. The middleware layer sits early in the request pipeline to normalize headers, enforce size/time limits, sanitize errors, and log audit events. Authentication modules validate API keys and enforce access levels. Clients operate outside the service boundary and rely on zero-knowledge processing to keep sensitive data off the server.

```mermaid
graph TB
subgraph "Application"
A["app/main.py<br/>FastAPI app, middleware, routes"]
B["app/core/security_middleware.py<br/>SecurityMiddleware, audit, size/time limits"]
C["app/core/auth.py<br/>Legacy auth helpers"]
D["app/core/auth_v2.py<br/>API key auth, access control"]
E["app/core/config.py<br/>Settings, zero-knowledge validation"]
F["app/models/validation_rule_v2.py<br/>APIKey model, validation rules"]
G["app/api/v1/router.py<br/>Endpoint aggregation"]
end
subgraph "Clients"
H["browser_extension/background.js<br/>Extension client"]
I["desktop_app/main.js<br/>Desktop app"]
J["word_addin/taskpane.js<br/>Word add-in"]
end
H --> A
I --> A
J --> A
A --> B
A --> C
A --> D
A --> E
A --> F
A --> G
```

**Diagram sources**
- [app/main.py](file://app/main.py#L137-L160)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth.py](file://app/core/auth.py#L140-L198)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)

**Section sources**
- [app/main.py](file://app/main.py#L137-L160)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth.py](file://app/core/auth.py#L140-L198)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)

## Core Components
- SecurityMiddleware: Normalizes headers (X-API-Key to Authorization), enforces request size/time limits, sanitizes errors, adds security headers, and logs audit entries.
- Authentication modules: Legacy auth helpers and modern auth v2 with bcrypt-hashed API keys, access levels, and tenant isolation.
- Configuration: Centralized settings, computed keys, and zero-knowledge compliance checks.
- Models: APIKey schema and validation rules schema supporting tenant scoping and access control.
- Clients: Browser extension, desktop app, and Word add-in operate client-side with zero-knowledge processing.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth.py](file://app/core/auth.py#L140-L198)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

## Architecture Overview
The security architecture layers are:
- Transport security: HTTPS/TLS enforced by deployment and client integrations.
- Identity and access: API key authentication with dual header support and access control.
- Data protection: Zero-knowledge architecture ensuring sensitive data never reaches the server.
- Operational controls: Request size/time limits, audit logging, error sanitization, and SSRF prevention.

```mermaid
sequenceDiagram
participant Client as "Client (Browser/Desk/Word)"
participant App as "FastAPI App"
participant Sec as "SecurityMiddleware"
participant Auth as "Auth v2"
participant DB as "PostgreSQL"
Client->>App : "HTTP Request with Authorization/X-API-Key"
App->>Sec : "Dispatch request"
Sec->>Sec : "Normalize X-API-Key to Authorization"
Sec->>Sec : "Validate request size/time limits"
Sec->>Auth : "Authenticate API key"
Auth->>DB : "Lookup key (bcrypt hash)"
DB-->>Auth : "Key record"
Auth-->>Sec : "Access level + tenant_id"
Sec->>Sec : "Audit log + security headers"
Sec-->>App : "Next handler"
App-->>Client : "Response"
```

**Diagram sources**
- [app/main.py](file://app/main.py#L137-L160)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L390)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

## Detailed Component Analysis

### SecurityMiddleware
SecurityMiddleware centralizes security controls:
- Header normalization: Converts X-API-Key to Authorization when present, enabling SaaS Admin compatibility.
- Request size limits: Enforces global and endpoint-specific limits with 413 responses.
- Timeout configuration: Per-endpoint timeouts to bound processing time.
- Audit logging: Captures request metadata, tenant/api key identifiers, and errors.
- Error sanitization: Maps internal errors to safe messages and attaches request IDs.
- Security headers: Adds X-Content-Type-Options, X-Frame-Options, X-XSS-Protection.
- SSRF prevention: URL whitelist validation for outbound requests.

```mermaid
flowchart TD
Start(["Request enters SecurityMiddleware"]) --> Normalize["Normalize X-API-Key to Authorization"]
Normalize --> SizeCheck{"Has body?"}
SizeCheck --> |Yes| CheckSize["Compute max size per path"]
CheckSize --> TooLarge{"Exceeds limit?"}
TooLarge --> |Yes| Return413["Return 413 + sanitized error"]
TooLarge --> |No| Continue
SizeCheck --> |No| Continue
Continue --> Extract["Extract API key + tenant_id"]
Extract --> Dispatch["Call next handler"]
Dispatch --> Audit["Log audit entry"]
Audit --> Headers["Add security headers"]
Headers --> End(["Return response"])
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L390)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)

### Authentication and Authorization
Two authentication paths coexist:
- Legacy auth helpers: Support encryption/decryption of API keys and JWT utilities.
- Modern auth v2: Uses bcrypt-hashed API keys, access levels (admin/tenant/external), tenant isolation, and dependency-based authorization.

Key capabilities:
- Dual header support: Accepts Authorization Bearer or X-API-Key (normalized by middleware).
- Access control: require_admin_access, require_tenant_access, require_any_access.
- Tenant isolation: verify_tenant_access and get_tenant_filter enforce scoping.
- API key lifecycle: creation, revocation, and usage tracking.

```mermaid
classDiagram
class APIKey {
+uuid id
+string key_hash
+string key_prefix
+string access_level
+uuid tenant_id
+bool is_active
+datetime expires_at
+datetime last_used_at
+int usage_count
+int rate_limit_per_minute
+int rate_limit_per_hour
}
class AuthV2 {
+get_api_key_from_header()
+authenticate_api_key()
+require_admin_access()
+require_tenant_access()
+require_any_access()
+verify_tenant_access()
+get_tenant_filter()
}
AuthV2 --> APIKey : "validates"
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

**Section sources**
- [app/core/auth.py](file://app/core/auth.py#L140-L198)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

### Zero-Knowledge Architecture
The service adheres to a strict zero-knowledge model:
- Document content and client data are processed client-side and never stored on the server.
- Only attorney’s work product (templates, rules) and metadata are stored.
- Validation results are stored as non-sensitive metadata.
- Compliance documentation confirms the zero-knowledge design and ephemeral processing.

```mermaid
flowchart TD
A["Client loads document"] --> B["Client-side extraction"]
B --> C["Client-side validation using cached rules"]
C --> D["Return validation results to client"]
D --> E["Clear memory (ephemeral processing)"]
E --> F["Server stores only templates/rules/metadata"]
```

**Diagram sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L320-L361)

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)

### Client Integrations and Authentication Flows
- Browser Extension: Sends analytics and syncs rules via Authorization Bearer; operates client-side with zero-knowledge processing.
- Desktop App: Electron main process manages file dialogs and settings; integrates with API using Authorization Bearer.
- Word Add-in: Uses Office.js to extract document content and validates client-side; communicates with API using Authorization Bearer.

```mermaid
sequenceDiagram
participant Ext as "Browser Extension"
participant TA as "Tenant App API"
Ext->>TA : "GET /draft/sync/rules<br/>Authorization : Bearer {api_key}"
TA-->>Ext : "200 OK {rules, total_rules}"
participant Desk as "Desktop App"
participant API as "DRAFT Service"
Desk->>API : "POST /draft/validation/log<br/>Authorization : Bearer {api_key}"
API-->>Desk : "200 OK"
participant Word as "Word Add-in"
participant API2 as "DRAFT Service"
Word->>API2 : "GET /draft/sync/rules<br/>Authorization : Bearer {api_key}"
API2-->>Word : "200 OK {rules}"
```

**Diagram sources**
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L202-L229)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L332-L357)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L235-L265)

**Section sources**
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)

### Request Sanitization and Error Handling
- Error sanitization maps internal errors to safe messages and attaches request IDs.
- General exception handlers ensure unhandled errors are sanitized and logged.
- Security headers are added to all responses to mitigate common browser vulnerabilities.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [app/main.py](file://app/main.py#L180-L195)

### Configuration and Compliance Controls
- Centralized settings manage secrets, encryption keys, rate limits, and feature flags.
- Zero-knowledge compliance checks validate that forbidden storage keys are absent.
- Environment-aware computed keys and validation ensure production readiness.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L331-L362)

## Dependency Analysis
Security dependencies and relationships:
- SecurityMiddleware depends on settings, UUID validation helpers, and audit logging.
- Authentication v2 depends on models and database sessions for key verification and tenant scoping.
- Clients depend on API endpoints and Authorization Bearer tokens.
- Configuration underpins encryption keys and zero-knowledge validation.

```mermaid
graph TB
Sec["SecurityMiddleware"] --> Cfg["Settings"]
Sec --> Aud["Audit Logging"]
Sec --> Err["Error Sanitization"]
AuthV2["Auth v2"] --> DB["Database Session"]
AuthV2 --> Models["APIKey Model"]
Clients["Browser/Desk/Word"] --> API["DRAFT Service API"]
API --> Sec
API --> AuthV2
API --> Models
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L24-L27)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L25-L26)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L138-L156)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L335-L342)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L235-L242)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L24-L27)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L25-L26)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L138-L156)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L335-L342)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L235-L242)

## Performance Considerations
- Request size and timeout configurations prevent resource exhaustion and bound latency.
- Audit logging and error sanitization add minimal overhead; ensure structured logging and rotation in production.
- Client-side validation reduces server load and improves responsiveness.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and mitigations:
- Invalid API key or expired key: Ensure keys are generated with the correct format and not expired; verify tenant association for tenant keys.
- Request too large: Reduce payload size or adjust endpoint-specific limits; monitor 413 responses.
- Unexpected internal errors: Review sanitized error responses and attached request IDs; check audit logs for error details.
- CORS or header issues: Confirm allowed origins and that X-API-Key is normalized to Authorization when needed.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L340-L351)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [app/main.py](file://app/main.py#L180-L195)

## Conclusion
The TrueVow DRAFT™ Service employs a robust, layered security model combining strong identity and access controls, zero-knowledge processing, operational safeguards, and client-side validation. The multi-header API key support, UUID validation, request limits, timeouts, audit logging, and error sanitization collectively protect sensitive legal data while maintaining a seamless developer and user experience.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Threat Modeling and Attack Surface
- Transport: Mitigated by TLS termination at deployment boundaries; clients communicate over HTTPS.
- Identity: API keys are hashed (bcrypt) and scoped by tenant; access levels enforced via dependencies.
- Data at rest: Secrets and encryption keys managed via configuration; zero-knowledge prevents storing sensitive content.
- Data in transit: Authorization headers and security headers reduce exposure; client-side processing minimizes data transfer.
- SSRF: Outbound URL whitelist prevents malicious redirection.
- Abuse: Request size/time limits, audit logging, and error sanitization reduce abuse impact.

[No sources needed since this section provides general guidance]

### Compliance Considerations
- Zero-knowledge architecture aligns with legal professional data handling principles and attorney-client privilege.
- Storage restrictions enforced by configuration validation prevent accidental data retention.
- Audit logging supports compliance reporting and incident investigation.

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L303)
- [app/core/config.py](file://app/core/config.py#L331-L362)