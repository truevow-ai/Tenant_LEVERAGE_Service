# Security and Compliance

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/core/config.py](file://app/core/config.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/services/compliance.py](file://app/services/compliance.py)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md)
- [docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md](file://docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md)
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
This document provides comprehensive security and compliance documentation for the TrueVow DRAFT™ Service. It explains the zero-knowledge architecture, privacy protections, and data handling policies that preserve attorney-client privilege. It details the multi-layered security approach including API authentication, request validation, response sanitization, and audit logging. It aligns the system with ABA Model Rules 1.1 (competence) and 5.5 (unauthorized practice of law), and documents the compliance framework, encryption strategies, secure communication protocols, threat modeling, vulnerability assessment, incident response, regulatory compliance, data retention, audit trails, access control, rate limiting, and input validation. It concludes with security testing, penetration testing guidelines, and continuous monitoring recommendations.

## Project Structure
The DRAFT™ Service is a FastAPI application with layered security and compliance controls:
- Application entry and lifecycle management
- Security middleware for request validation, rate-limit headers, audit logging, and error sanitization
- Authentication and authorization modules supporting two access levels (admin and tenant)
- Configuration management enforcing zero-knowledge compliance
- Models defining validation rules and API keys with strict constraints
- Compliance service and admin endpoints for reporting and audit trails
- Database row-level security (RLS) policies for tenant isolation and audit integrity
- Extensive documentation establishing zero-knowledge architecture and legal compliance

```mermaid
graph TB
subgraph "Application Layer"
MAIN["app/main.py"]
SEC["app/core/security_middleware.py"]
AUTH["app/core/auth_v2.py"]
AUTH_LEGACY["app/core/auth.py"]
CFG["app/core/config.py"]
end
subgraph "Domain Models"
MODELS["app/models/validation_rule_v2.py"]
end
subgraph "Services"
COMP["app/services/compliance.py"]
end
subgraph "API Endpoints"
ADM["app/api/v1/endpoints/admin_compliance.py"]
end
subgraph "Database"
RLS["supabase/migrations/999_rls_policies_draft_service.sql"]
end
MAIN --> SEC
MAIN --> AUTH
MAIN --> CFG
SEC --> AUTH
SEC --> AUTH_LEGACY
SEC --> MODELS
COMP --> MODELS
ADM --> COMP
RLS --> MODELS
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L1-L571)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L1-L571)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

## Core Components
- Security middleware: Enforces X-API-Key to Bearer conversion, request size limits, timeouts, audit logging, error sanitization, URL whitelisting, and rate limit headers.
- Authentication and authorization: Two-tier authentication supporting admin and tenant access levels, API key hashing, tenant isolation helpers, and rate-limit placeholders.
- Configuration: Centralized settings with computed keys, zero-knowledge compliance checks, and environment-aware defaults.
- Models: Validation rules and API keys with strict constraints ensuring zero-knowledge alignment and tenant scoping.
- Compliance service: Generates compliance reports, monitors validation failures, tracks ABA Model Rules compliance, and checks zero-knowledge adherence.
- Admin compliance endpoints: Provide dashboards, report generation, exports, and audit trails for compliance monitoring.
- Database RLS: Enforce tenant isolation, admin access, immutability of analytics, and public template visibility.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L1-L571)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

## Architecture Overview
The DRAFT™ Service enforces a zero-knowledge architecture where document content is never uploaded or stored. Validation occurs client-side, and only metadata and anonymized analytics are recorded. The system integrates:
- Zero-knowledge enforcement via configuration validation and documentation
- Multi-layered authentication and authorization
- Request validation, rate-limit headers, and audit logging
- Database RLS for tenant isolation and audit integrity
- Compliance monitoring and reporting

```mermaid
sequenceDiagram
participant Client as "Client Device"
participant API as "FastAPI App"
participant Sec as "Security Middleware"
participant Auth as "Auth v2"
participant DB as "PostgreSQL (RLS)"
participant Comp as "Compliance Service"
Client->>API : "HTTP Request (Authorization : Bearer/X-API-Key)"
API->>Sec : "Dispatch()"
Sec->>Sec : "Convert X-API-Key to Bearer<br/>Validate size/timeouts<br/>Whitelist URLs"
Sec->>Auth : "Validate API key and tenant isolation"
Auth->>DB : "Query APIKey/ValidationRules"
DB-->>Auth : "Results (tenant-scoped)"
Auth-->>Sec : "Authenticated API key data"
Sec->>Comp : "Log audit entry"
Sec-->>API : "Sanitized response + security headers"
API-->>Client : "Response (no document content)"
```

**Diagram sources**
- [app/main.py](file://app/main.py#L137-L160)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/services/compliance.py](file://app/services/compliance.py#L20-L132)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L159-L272)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)

## Detailed Component Analysis

### Zero-Knowledge Architecture and Privacy
- Document content and client data are processed ephemerally and not stored.
- Templates, validation rules, and metadata are stored (encrypted) and treated as attorney’s work product.
- Validation results are stored as metadata (not document content).
- Configuration validation ensures no document storage paths are configured.

```mermaid
flowchart TD
Start(["Document Validation"]) --> RetrieveRules["Retrieve Stored Rules (Encrypted)"]
RetrieveRules --> ValidateEphemeral["Validate in Memory (Ephemeral)"]
ValidateEphemeral --> StoreResults["Store Validation Results (Metadata)"]
StoreResults --> ReturnResults["Return Results to Attorney"]
ReturnResults --> ClearMemory["Clear Memory (No Storage)"]
ClearMemory --> End(["Zero-Knowledge Complete"])
```

**Diagram sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L320-L362)

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [app/core/config.py](file://app/core/config.py#L327-L367)

### Security Middleware
- Converts X-API-Key to Authorization header for compatibility.
- Validates request size and sets per-endpoint timeouts.
- Logs audit entries with request ID, method, path, tenant, API key prefix, status, duration, IP, and user agent.
- Sanitizes errors to prevent information disclosure.
- Adds security headers to responses.
- Whitelists external URLs to prevent SSRF.
- Provides helpers for UUID validation and rate limit headers.

```mermaid
classDiagram
class SecurityMiddleware {
+dispatch(request, call_next) Response
+get_api_key_from_request(request) str?
+sanitize_error(error, include_trace) dict
+get_size_limit_for_path(path) int
+get_timeout_for_path(path) int
+log_audit_entry(entry) void
+is_url_allowed(url) bool
+add_rate_limit_headers(response, limit, remaining, reset) void
}
class AuditLogEntry {
+timestamp : str
+request_id : str
+method : str
+path : str
+tenant_id : str?
+user_id : str?
+api_key_prefix : str?
+status_code : int
+duration_ms : int
+client_ip : str?
+user_agent : str?
+error : str?
}
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L255-L294)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)

### Authentication and Authorization
- Admin API keys: Full access to global templates and compliance reporting.
- Tenant API keys: Access scoped to tenant-specific rules and analytics.
- API keys are hashed (bcrypt), not encrypted, with prefixes for identification.
- Tenant isolation helpers enforce access rules and filtering.
- Rate limiting is supported conceptually with placeholders for Redis.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Auth as "Auth v2"
participant DB as "DB (RLS)"
Client->>Auth : "Authorization : Bearer <api_key>"
Auth->>Auth : "Extract key (draft_live_*)"
Auth->>DB : "Lookup by key prefix"
DB-->>Auth : "Hash match + tenant info"
Auth-->>Client : "Access granted (admin/tenant)"
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)

### Configuration and Zero-Knowledge Compliance
- Centralized settings with computed keys for encryption and JWT.
- Zero-knowledge compliance checks validate configuration and reject forbidden keys.
- Environment-aware defaults and feature flags.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L327-L367)

### Models: Validation Rules and API Keys
- ValidationRule supports global templates and tenant-specific rules with hierarchical scoping and constraints.
- APIKey stores hashed keys, access levels, tenant associations, and rate limits.
- Constraints and indexes enforce data integrity and performance.

**Section sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)

### Compliance Monitoring and Reporting
- ComplianceService generates reports, tracks failures, and computes scores.
- Checks zero-knowledge compliance by inspecting analytics notes.
- Provides ABA Model Rules 1.1 and 5.5 compliance status.

```mermaid
flowchart TD
Start(["Compliance Report Request"]) --> Query["Query Analytics (date range, tenant)"]
Query --> Aggregate["Aggregate totals, failures, issues"]
Aggregate --> Score["Compute compliance score"]
Score --> Breakdown["Practice area breakdown"]
Breakdown --> Recommendations["Generate recommendations"]
Recommendations --> Return(["Return report"])
```

**Diagram sources**
- [app/services/compliance.py](file://app/services/compliance.py#L39-L132)

**Section sources**
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)

### Admin Compliance Endpoints
- Dashboard statistics, report listing, generation, export, and audit trail retrieval.
- Admin-only access enforced via dependency.

**Section sources**
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L1-L571)

### Database Row Level Security (RLS)
- Enables RLS on validation rules, analytics, and templates.
- Policies:
  - Global templates readable by all authenticated users.
  - SaaS Admin manages global templates.
  - Team members can read/update/delete tenant rules and templates.
  - Admins can read all analytics for compliance.
  - Analytics immutable (enforces audit trail integrity).

**Section sources**
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

## Dependency Analysis
The system exhibits strong separation of concerns:
- Application entry depends on security middleware, configuration, and routers.
- Security middleware depends on configuration and auth modules.
- Auth modules depend on models and database sessions.
- Compliance service depends on analytics and validation rule models.
- Admin endpoints depend on compliance service and database.

```mermaid
graph LR
MAIN["app/main.py"] --> SEC["app/core/security_middleware.py"]
MAIN --> AUTH["app/core/auth_v2.py"]
MAIN --> CFG["app/core/config.py"]
SEC --> AUTH
SEC --> MODELS["app/models/validation_rule_v2.py"]
COMP["app/services/compliance.py"] --> MODELS
ADM["app/api/v1/endpoints/admin_compliance.py"] --> COMP
RLS["supabase RLS"] --> MODELS
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L1-L571)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/services/compliance.py](file://app/services/compliance.py#L1-L314)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L1-L571)
- [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

## Performance Considerations
- Request size limits and per-endpoint timeouts reduce resource exhaustion risks.
- Audit logging and sanitization add minimal overhead; ensure structured logging and asynchronous writes for high throughput.
- Database RLS adds query overhead; use indexes and constraints as defined in models and migrations.
- Encryption/decryption for rules and API keys should be cached or minimized in hot paths.
- Consider Redis-backed rate limiting for production to offload counters.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Zero-knowledge compliance failures: Verify configuration does not include document storage keys and that zero-knowledge checks pass.
- Authentication errors: Confirm API key format starts with the expected prefix and that hashing matches stored hashes.
- Request too large or timeouts: Adjust endpoint-specific limits and timeouts; validate client-side payload sizes.
- Audit trail anomalies: Review sanitized error logs and audit entries for anomalies; ensure request IDs correlate across logs.
- Compliance report discrepancies: Validate analytics timestamps and tenant scoping; confirm RLS policies apply correctly.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L327-L367)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L186-L249)
- [app/services/compliance.py](file://app/services/compliance.py#L235-L264)

## Conclusion
The TrueVow DRAFT™ Service implements a robust zero-knowledge architecture with multi-layered security and compliance controls. It aligns with ABA Model Rules 1.1 and 5.5, enforces tenant isolation via RLS, and provides comprehensive audit logging and compliance reporting. The documented security middleware, authentication, encryption strategies, and operational safeguards enable secure, privacy-preserving validation workflows while maintaining attorney-client privilege.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### ABA Model Rules Alignment
- Rule 1.1 (Competence): The system supports competence by providing required fields validation, completeness checks, and a pre-filing checklist. See:
  - [docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md](file://docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md#L178-L227)
  - [docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L117-L198)
- Rule 5.5 (Unauthorized Practice of Law): Client-side validation and attorney-controlled templates ensure no unauthorized practice. See:
  - [docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L145-L211)
  - [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)

### Data Handling and Retention
- Zero-knowledge: Document content and client data are not stored; only metadata and anonymized analytics are persisted.
- Retention: Attorneys maintain their own records per state bar requirements; optional storage is available with explicit opt-in.
- See:
  - [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L503-L510)
  - [docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L503-L510)

### Access Control and Rate Limiting
- Access control: Admin and tenant scopes with tenant isolation helpers; RLS policies enforce tenant boundaries.
- Rate limiting: Placeholder for Redis-based rate limiting; middleware exposes rate limit headers.
- See:
  - [app/core/auth_v2.py](file://app/core/auth_v2.py#L323-L387)
  - [supabase/migrations/999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L159-L351)
  - [app/core/security_middleware.py](file://app/core/security_middleware.py#L478-L496)

### Security Testing and Penetration Testing
- Input validation: UUID validation, URL whitelisting, request size/timeouts.
- Authentication: API key hashing, tenant isolation, admin-only endpoints.
- Encryption: Fernet-based encryption for validation rules; JWT for tokens; bcrypt for API keys.
- Recommendations:
  - PenTest: Validate middleware conversions, SSRF mitigations, and RLS bypass attempts.
  - Static/Dynamic Analysis: Scan for hardcoded secrets, weak crypto, and insecure headers.
  - Load Testing: Validate timeouts, rate limit headers, and audit logging under load.
  - Compliance Audits: Verify zero-knowledge adherence and retention policies.

[No sources needed since this section provides general guidance]