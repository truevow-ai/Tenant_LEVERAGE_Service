# API Documentation

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [app/api/v1/endpoints/rule_selection.py](file://app/api/v1/endpoints/rule_selection.py)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py)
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
This document provides comprehensive API documentation for the TrueVow DRAFT™ Service RESTful endpoints. It covers:
- HTTP methods, URL patterns, request/response schemas, and authentication
- Multi-header authentication supporting Bearer tokens and X-API-Key
- Rate limiting, versioning, and backwards compatibility
- Common use cases for tenant applications, SaaS Admin integration, and client-side validation workflows
- Security considerations, request validation, response sanitization, and integration guidelines

## Project Structure
The API is built with FastAPI and organized by versioned routers and feature-based endpoint modules. The main application registers:
- API v1 router under /api/v1
- Health and root endpoints at the application root
- Security middleware for request validation, size limits, timeouts, and audit logging

```mermaid
graph TB
A["app/main.py<br/>FastAPI app, middleware, routes"] --> B["app/api/v1/router.py<br/>API v1 router"]
A --> C["app/api/v1/router_v2.py<br/>API v2 router (deprecated)"]
B --> D["app/api/v1/endpoints/validation.py<br/>Server-side validation"]
B --> E["app/api/v1/endpoints/admin.py<br/>SaaS Admin endpoints"]
B --> F["app/api/v1/endpoints/admin_rule_templates.py<br/>Global templates (Admin)"]
B --> G["app/api/v1/endpoints/tenant_rules.py<br/>Tenant rules"]
B --> H["app/api/v1/endpoints/template_inheritance.py<br/>Template inheritance"]
B --> I["app/api/v1/endpoints/rule_selection.py<br/>Rule selection"]
B --> J["app/api/v1/endpoints/email_validation.py<br/>Email validation"]
A --> K["app/core/security_middleware.py<br/>Security, size/timeouts, audit"]
A --> L["app/core/config.py<br/>Settings and computed keys"]
A --> M["app/core/auth.py<br/>Legacy auth (v1)"]
A --> N["app/core/auth_v2.py<br/>Multi-header auth (v2)"]
A --> O["app/models/validation_rule_v2.py<br/>Models (APIKey, ValidationRule)"]
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L1-L64)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L1-L394)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L1-L300)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L1-L302)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L1-L211)
- [app/api/v1/endpoints/rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L1-L175)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L1-L327)

**Section sources**
- [app/main.py](file://app/main.py#L88-L235)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L84)

## Core Components
- Authentication and Authorization:
  - Legacy v1: Bearer JWT token support and API key validation
  - Current v2: Multi-header support (Bearer and X-API-Key), bcrypt-hashed API keys, tenant isolation helpers, and rate-limit fields
- Security Middleware:
  - Converts X-API-Key to Authorization: Bearer for auth compatibility
  - Validates UUIDs, enforces request size limits, sets timeouts, and logs audit entries
- Configuration:
  - Centralized settings with computed keys for encryption and JWT
  - Environment-driven flags for features and integrations
- Models:
  - APIKey with access levels and rate-limit fields
  - ValidationRule supporting global templates and tenant-specific rules with inheritance

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/config.py](file://app/core/config.py#L150-L260)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

## Architecture Overview
The API follows a versioned routing pattern with feature-based endpoints. Authentication is enforced per endpoint using dependency injectors. Security middleware standardizes cross-cutting concerns.

```mermaid
sequenceDiagram
participant Client as "Client"
participant SecMW as "SecurityMiddleware"
participant Auth as "Auth (v2)"
participant DB as "Database"
participant Handler as "Endpoint Handler"
Client->>SecMW : "HTTP Request (Authorization/X-API-Key)"
SecMW->>SecMW : "Convert X-API-Key to Authorization : Bearer"
SecMW->>Auth : "Extract and validate API key"
Auth->>DB : "Lookup API key (bcrypt hash)"
DB-->>Auth : "API key record"
Auth-->>SecMW : "Access level + tenant_id"
SecMW->>Handler : "Dispatch to endpoint"
Handler-->>Client : "Response"
SecMW-->>Client : "Audit headers (X-Request-ID, security headers)"
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L89-L115)

## Detailed Component Analysis

### Authentication and Authorization
- Multi-header support:
  - Accepts Authorization: Bearer <api_key> or X-API-Key: <api_key>
  - Security middleware injects Authorization: Bearer when X-API-Key is present
- Access levels:
  - admin: Full access to global templates and admin analytics
  - tenant: Access scoped to tenant’s rules and data
- Tenant isolation:
  - Helpers verify tenant access and provide filters for database queries
- Rate limiting:
  - APIKey model includes per-minute and per-hour fields
  - Placeholder function exists for rate limiting (to be implemented with Redis)

```mermaid
flowchart TD
Start(["Incoming Request"]) --> CheckHeaders["Check Authorization/X-API-Key"]
CheckHeaders --> Convert["Convert X-API-Key to Authorization: Bearer"]
Convert --> Extract["Extract API key"]
Extract --> Lookup["Lookup API key in DB (bcrypt hash)"]
Lookup --> Validate["Validate status/expiry"]
Validate --> Scope["Determine access level and tenant_id"]
Scope --> RateLimit["Apply rate limit (placeholder)"]
RateLimit --> Dispatch["Dispatch to endpoint"]
Dispatch --> End(["Response"])
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L328)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L487-L496)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L317)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L487-L496)

### Validation Endpoints
- Purpose: Server-side validation of document text or uploaded files against compliance rules.
- Endpoints:
  - POST /api/v1/validation/validate
  - POST /api/v1/validation/validate-file
  - GET /api/v1/validation/rules
  - POST /api/v1/validation/validate-batch
- Request/response schemas:
  - ValidateDocumentRequest, ValidationResponse, BatchValidationRequest, BatchValidationResponse
- Notes:
  - Server-side validation; for zero-knowledge, use client-side validation with rules sync
  - Batch validation supports up to 100 documents

```mermaid
sequenceDiagram
participant Client as "Client"
participant Router as "Router v1"
participant Validation as "validation.py"
participant Rules as "ValidationRulesSyncService"
participant Engine as "ValidationEngine"
Client->>Router : "POST /api/v1/validation/validate"
Router->>Validation : "validate_document_endpoint"
Validation->>Rules : "get_validation_rules(tenant_id, filters)"
Rules-->>Validation : "rules"
Validation->>Engine : "validate_document(text, rules)"
Engine-->>Validation : "ValidationResponse"
Validation-->>Client : "200 OK"
```

**Diagram sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L31)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)

**Section sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L29-L174)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L176-L319)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L378-L595)

### Admin Endpoints
- Purpose: SaaS Admin manages global validation rules and templates, and retrieves compliance/analytics.
- Endpoints:
  - Validation rules: create, list, update, archive
  - Templates: create, list
  - Compliance and analytics: reports, ABA status, usage stats
- Authentication: require_admin_access

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant Router as "Router v1"
participant AdminEP as "admin.py"
participant DB as "Database"
Admin->>Router : "POST /api/v1/admin/validation-rules"
Router->>AdminEP : "create_validation_rule"
AdminEP->>DB : "Insert ValidationRule"
DB-->>AdminEP : "Created rule"
AdminEP-->>Admin : "201 Created"
```

**Diagram sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L36-L52)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L126)

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L28-L126)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L128-L229)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L235-L320)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L326-L394)

### Admin Rule Templates Endpoints
- Purpose: Manage global rule templates (SaaS Admin only).
- Endpoints:
  - List, get, create, update, archive templates
  - Browse template library (popular, recent, recommended)
- Authentication: require_admin_access

**Section sources**
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L34-L184)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L186-L246)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L248-L284)

### Tenant Rules Endpoints
- Purpose: Manage tenant-specific validation rules.
- Endpoints:
  - List, get, create, update, archive rules
  - List rules by document type
- Authentication: require_tenant_access
- Tenant isolation: Enforced by dependency and service layer

**Section sources**
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L34-L181)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L183-L248)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L250-L286)

### Template Inheritance Endpoints
- Purpose: Browse and inherit global templates as tenant-specific rules.
- Endpoints:
  - Browse available templates
  - Get template detail
  - Inherit template (with optional customization)
- Authentication: require_tenant_access

**Section sources**
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L33-L196)

### Rule Selection Endpoints
- Purpose: Select and enable rules for validation.
- Endpoints:
  - Select rules for validation (returns available and recommended)
  - Get enabled rules for validation
- Authentication: require_tenant_access

**Section sources**
- [app/api/v1/endpoints/rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L32-L107)
- [app/api/v1/endpoints/rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L110-L159)

### Email Validation Endpoints
- Purpose: Provide encrypted validation contexts and privacy-preserving analytics/logs for email attachments.
- Endpoints:
  - POST /api/v1/email/validation-context
  - POST /api/v1/email/validation-log
  - GET /api/v1/email/validation-history
  - GET /api/v1/email/validation-stats
- Authentication: require_tenant_access
- Privacy: Logs only metadata, never content

**Section sources**
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L158)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L212)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L214-L271)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L273-L316)

## Dependency Analysis
- Router composition:
  - v1 router aggregates feature-specific routers and exposes health checks
  - v2 router is documented as deprecated in comments
- Middleware coupling:
  - Security middleware depends on configuration and logs audit entries
  - Converts X-API-Key to Authorization for downstream auth
- Model dependencies:
  - APIKey model defines access levels and rate-limit fields
  - ValidationRule model supports template inheritance and tenant scoping

```mermaid
graph LR
V1["router.py"] --> VAL["validation.py"]
V1 --> ADM["admin.py"]
V1 --> ART["admin_rule_templates.py"]
V1 --> TR["tenant_rules.py"]
V1 --> TI["template_inheritance.py"]
V1 --> RS["rule_selection.py"]
V1 --> EV["email_validation.py"]
SEC["security_middleware.py"] --> AUTH["auth_v2.py"]
SEC --> CFG["config.py"]
AUTH --> MOD["models/validation_rule_v2.py"]
```

**Diagram sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L71)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

**Section sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L71)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L20-L62)

## Performance Considerations
- Request size limits:
  - Default: 5MB; endpoint-specific overrides (e.g., rule sync 1MB, validation log 100KB)
- Timeouts:
  - Defaults: 10s; endpoint-specific overrides (e.g., compliance report 60s)
- Recommendations:
  - Use batch validation judiciously (max 100 documents)
  - Prefer client-side validation to reduce server load
  - Implement rate limiting with Redis for production

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L194-L249)

## Troubleshooting Guide
- Authentication failures:
  - Ensure Authorization: Bearer <api_key> or X-API-Key: <api_key> is present
  - Confirm API key format starts with draft_live_
  - Verify key is active, not revoked, and not expired
- UUID validation errors:
  - Use valid RFC 4122 UUIDs for resource IDs and tenant IDs
- Request size errors:
  - Reduce payload size below configured limits
- Unexpected errors:
  - Check sanitized error responses and X-Request-ID for correlation
  - Review audit logs emitted by security middleware

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L41-L78)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L340-L354)
- [app/main.py](file://app/main.py#L165-L196)

## Conclusion
The TrueVow DRAFT™ Service provides a robust, zero-knowledge API with multi-header authentication, tenant isolation, and privacy-preserving analytics. The documented endpoints and security controls enable seamless integration for tenant applications, SaaS Admin dashboards, and client-side validation workflows.

## Appendices

### API Reference Summary

- Base URL
  - /api/v1 (versioned)
  - Root endpoints: /, /health

- Authentication
  - Header: Authorization: Bearer <api_key> or X-API-Key: <api_key>
  - Access levels: admin, tenant
  - Tenant isolation: Enforced by dependency injectors

- Validation Endpoints
  - POST /api/v1/validation/validate
  - POST /api/v1/validation/validate-file
  - GET /api/v1/validation/rules
  - POST /api/v1/validation/validate-batch

- Admin Endpoints
  - Validation rules: POST/GET/PUT/DELETE under /api/v1/admin/validation-rules
  - Templates: POST/GET under /api/v1/admin/templates
  - Compliance and analytics: GET under /api/v1/admin/draft/compliance and /api/v1/admin/analytics

- Tenant Endpoints
  - Rules: POST/GET/PUT/DELETE under /api/v1/tenant/rules
  - Templates: GET/POST under /api/v1/tenant/rule-templates
  - Rule selection: POST/GET under /api/v1/tenant/validate

- Email Validation Endpoints
  - POST /api/v1/email/validation-context
  - POST /api/v1/email/validation-log
  - GET /api/v1/email/validation-history
  - GET /api/v1/email/validation-stats

- Security Headers and Audit
  - X-Request-ID, X-Content-Type-Options, X-Frame-Options, X-XSS-Protection
  - Audit logging includes method, path, status, duration, tenant, and error details

**Section sources**
- [app/main.py](file://app/main.py#L202-L235)
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L71)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L383-L389)

### Versioning and Backwards Compatibility
- API v1 is the current stable version under /api/v1
- API v2 router exists but is marked as deprecated in comments
- Backwards compatibility: Prefer v1 endpoints for production stability

**Section sources**
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L1-L10)
- [app/api/v1/router_v2.py](file://app/api/v1/router_v2.py#L53-L62)

### Rate Limiting
- APIKey model includes rate-limit fields (per minute and per hour)
- Placeholder function exists for rate limiting; implement with Redis in production

**Section sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L487-L496)
- [app/core/auth.py](file://app/core/auth.py#L298-L316)

### Security Considerations
- Zero-knowledge architecture: Rules and validation occur client-side; server logs only metadata
- Error sanitization: Internal errors are sanitized; request ID included for traceability
- Request validation: UUID strict validation, request size limits, and timeouts
- CORS: Configured with allowed origins and headers including X-API-Key

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L194-L249)
- [app/main.py](file://app/main.py#L140-L147)

### Integration Guidelines
- Client implementations:
  - Use Authorization: Bearer <api_key> or X-API-Key: <api_key>
  - For client-side validation, fetch encrypted rules and decrypt locally
  - Respect request size limits and timeouts
- SaaS Admin:
  - Use admin endpoints to manage global templates and compliance/analytics
- Tenant Applications:
  - Manage tenant rules, inherit templates, and select rules for validation

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L94-L128)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L119-L138)