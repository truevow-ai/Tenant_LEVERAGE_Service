# Tenant Management Endpoints

<cite>
**Referenced Files in This Document**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py)
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py)
- [router.py](file://app/api/v1/router.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [auth_v2.py](file://app/core/auth_v2.py)
- [validation_engine.js](file://client/browser_extension/validation_engine.js)
- [TENANT_APP_DRAFT_INTEGRATION_GUIDE.md](file://docs/handoff/TENANT_APP_DRAFT_INTEGRATION_GUIDE.md)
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
This document provides comprehensive API documentation for tenant-specific management endpoints in the TrueVow DRAFT™ Service. It covers rule management, template inheritance, DRAFT document analytics, and rule selection. It explains parameter specifications for tenant configuration, rule filtering by practice area and jurisdiction, and template inheritance hierarchies. It also includes examples of tenant onboarding workflows, rule synchronization processes, and document validation for specific jurisdictions, along with integration patterns for tenant applications and multi-tenant architecture considerations.

## Project Structure
The tenant-focused APIs are grouped under the v1 API router and exposed via FastAPI routers. The tenant endpoints include:
- Tenant Rules Management: create, update, list, and archive tenant-specific rules
- Template Inheritance: browse and inherit global templates into tenant-specific rules
- Rule Selection: select and enable rules for validation
- DRAFT Analytics: tenant statistics, document lists, and analytics

```mermaid
graph TB
subgraph "API v1"
TR["Tenant Rules<br/>GET/POST/PUT/DELETE"]
TI["Template Inheritance<br/>GET/POST"]
RS["Rule Selection<br/>POST/GET"]
TD["Tenant DRAFT Analytics<br/>GET"]
end
subgraph "Services"
S1["TenantRulesService"]
S2["TemplateInheritanceService"]
S3["RuleSelectionService"]
S4["ValidationRulesSyncService"]
end
subgraph "Models"
M1["ValidationRule"]
M2["ValidationAnalytics"]
end
TR --> S1
TI --> S2
RS --> S3
TD --> M2
S1 --> M1
S2 --> M1
S3 --> M1
S4 --> M1
```

**Diagram sources**
- [router.py](file://app/api/v1/router.py#L55-L65)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L27)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L26)
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L25)
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L21)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L306-L549)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

**Section sources**
- [router.py](file://app/api/v1/router.py#L55-L65)

## Core Components
- Tenant Rules Management: CRUD operations for tenant-specific validation rules with filtering and pagination.
- Template Inheritance: Browse global templates and inherit them as tenant-specific rules with optional customization.
- Rule Selection: Select rules for validation and retrieve enabled rules for client-side validation.
- DRAFT Analytics: Retrieve tenant statistics, document validation history, and analytics.

**Section sources**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L69-L302)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L61-L211)
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L58-L175)
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L24-L400)

## Architecture Overview
The system enforces tenant isolation using API keys with access levels. Tenant endpoints are protected by a tenant-scoped authentication dependency that ensures requests operate within the authenticated tenant’s scope. The rule hierarchy follows a five-level model (universal to jurisdiction-specific), enabling precise targeting of validation logic.

```mermaid
sequenceDiagram
participant Client as "Tenant App"
participant API as "FastAPI Router"
participant Auth as "require_tenant_access"
participant Service as "TenantRulesService"
participant DB as "PostgreSQL"
Client->>API : "POST /api/v1/tenant/rules"
API->>Auth : "Validate API key and tenant"
Auth-->>API : "api_key_data with tenant_id"
API->>Service : "create_rule(rule_data)"
Service->>DB : "INSERT ValidationRule"
DB-->>Service : "New rule record"
Service-->>API : "Rule metadata"
API-->>Client : "201 Created with rule id"
```

**Diagram sources**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L163-L181)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L391-L431)
- [auth_v2.py](file://app/core/auth_v2.py#L302-L317)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L323-L356)

## Detailed Component Analysis

### Tenant Rules Management
- Endpoint: `/api/v1/tenant/rules`
- Methods:
  - GET: List tenant rules with filters and pagination
  - GET: `/{id}`: Get tenant rule details
  - POST: Create tenant rule
  - PUT: `/{id}`: Update tenant rule (auto-mark inherited rules as customized when validator_config is modified)
  - DELETE: `/{id}`: Archive tenant rule
  - GET: `/by-document-type`: List rules grouped by document type with jurisdiction filters

Parameters and schemas:
- CreateTenantRuleRequest: rule_name, validator_level, validator_name, validator_type, practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county, jurisdiction_court, validator_config, error_message, warning_message, info_message, severity
- UpdateTenantRuleRequest: rule_name, validator_config, error_message, warning_message, info_message, severity, is_active, is_enabled_for_validation

Behavior highlights:
- Tenant isolation: All operations scoped to authenticated tenant
- Archive behavior: Mark as inactive; can be reactivated
- Inheritance tracking: Updating inherited rules sets is_customized automatically

```mermaid
flowchart TD
Start(["Create Tenant Rule"]) --> Validate["Validate Request Schema"]
Validate --> Scope["Scope to Tenant"]
Scope --> Persist["Persist ValidationRule"]
Persist --> Return["Return Created Rule Metadata"]
```

**Diagram sources**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L163-L181)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L391-L431)

**Section sources**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L69-L302)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L306-L549)

### Template Inheritance
- Endpoint: `/api/v1/tenant/rule-templates`
- Methods:
  - GET: List available global templates with inheritance status
  - GET: `/{id}`: Get template detail with inheritance status
  - POST: `/{id}/inherit`: Inherit template as tenant rule with optional customization

Request schema:
- InheritTemplateRequest: customize (boolean), customizations (optional dict)

Behavior highlights:
- Prevents duplicate inheritance
- Copies template metadata and validator configuration
- Tracks inheritance with inherited_from_template_id and template_version

```mermaid
sequenceDiagram
participant Client as "Tenant App"
participant API as "Template Inheritance API"
participant Service as "TemplateInheritanceService"
participant DB as "PostgreSQL"
Client->>API : "POST /{id}/inherit {customize, customizations}"
API->>Service : "inherit_template(template_id, customize, customizations)"
Service->>DB : "SELECT template"
Service->>DB : "CHECK existing inheritance"
Service->>DB : "INSERT tenant rule from template"
DB-->>Service : "New rule"
Service-->>API : "Rule with inheritance metadata"
API-->>Client : "201 Created with rule_id, template_id, inherited_at, is_customized"
```

**Diagram sources**
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)

**Section sources**
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L61-L211)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L745)

### Rule Selection
- Endpoint: `/api/v1/tenant/validate`
- Methods:
  - POST: `/select-rules`: Get available and recommended rules for validation based on document type, practice area, and jurisdiction
  - GET: `/enabled-rules`: Get enabled rules for actual validation

Behavior highlights:
- Zero-knowledge compliance: Document content is not sent; only selection metadata is logged
- Filtering: Universal rules plus Level 2–5 rules based on context
- Ordering: Rules ordered by validator level (1–5)

```mermaid
flowchart TD
Start(["Select Rules for Validation"]) --> Build["Build Query by Context"]
Build --> Universal["Include Universal Rules"]
Build --> Practice["Include Practice Area Rules"]
Build --> Document["Include Document Type Rules"]
Build --> Jurisdiction["Include Jurisdiction Rules"]
Universal --> Merge["Merge and Deduplicate"]
Practice --> Merge
Document --> Merge
Jurisdiction --> Merge
Merge --> Return["Return Available and Recommended Rules"]
```

**Diagram sources**
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L92-L106)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L800)

**Section sources**
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L58-L175)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L752-L800)

### DRAFT Analytics and Document Validation
- Endpoint: `/tenant/draft` (prefixed)
- Methods:
  - GET: `/stats`: Tenant statistics (validations, success rate, active rules, documents processed)
  - GET: `/documents`: List documents processed by tenant with filters and pagination
  - GET: `/documents/{document_id}`: Get detailed validation results for a specific document
  - GET: `/analytics`: Tenant analytics (by document type, practice area, timeline)

Behavior highlights:
- Tenant access verification via require_tenant_access
- Analytics model stores metadata only (zero-knowledge compliance)
- Pagination and date-range filtering supported

```mermaid
sequenceDiagram
participant Client as "Tenant App"
participant API as "Tenant DRAFT API"
participant Auth as "require_tenant_access"
participant DB as "PostgreSQL"
Client->>API : "GET /tenant/draft/documents?tenant_id={id}&..."
API->>Auth : "Verify tenant access"
Auth-->>API : "OK"
API->>DB : "Query ValidationAnalytics with filters"
DB-->>API : "Paginated results"
API-->>Client : "Documents with counts and pagination"
```

**Diagram sources**
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L98-L202)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

**Section sources**
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L24-L400)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

## Dependency Analysis
- Tenant isolation: All tenant endpoints depend on require_tenant_access to enforce tenant scoping
- Services layer: TenantRulesService, TemplateInheritanceService, RuleSelectionService encapsulate business logic and interact with ValidationRule model
- Models: ValidationRule supports both global templates and tenant rules; ValidationAnalytics captures zero-knowledge validation metadata
- Client-side validation: Client-side engines filter rules by validator level and apply them to documents

```mermaid
graph TB
Auth["require_tenant_access"] --> TR["Tenant Rules API"]
Auth --> TI["Template Inheritance API"]
Auth --> RS["Rule Selection API"]
Auth --> TD["Tenant DRAFT API"]
TR --> S1["TenantRulesService"]
TI --> S2["TemplateInheritanceService"]
RS --> S3["RuleSelectionService"]
TD --> M2["ValidationAnalytics"]
S1 --> M1["ValidationRule"]
S2 --> M1
S3 --> M1
S4["ValidationRulesSyncService"] --> M1
```

**Diagram sources**
- [auth_v2.py](file://app/core/auth_v2.py#L323-L356)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L95-L96)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L177-L178)
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L94-L95)
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L28-L29)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L306-L549)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L201)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L323-L356)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L306-L549)

## Performance Considerations
- Pagination: Tenant rule listing supports skip/limit to control payload size
- Indexing: ValidationRule and ValidationAnalytics models include indexes for tenant_id, document_type, practice_area, jurisdiction_state, and timestamps
- Client-side filtering: Client-side validation engines filter rules by validator level to minimize unnecessary processing
- Encryption overhead: ValidationRulesSyncService encrypts rule payloads; consider batching and caching on clients to reduce network overhead

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- 403 Access Denied: Tenant access verification failed; ensure API key belongs to the requested tenant
- 404 Not Found: Rule or template not found or belongs to another tenant
- 409 Conflict: Attempted to inherit a template already inherited by the tenant
- 500 Internal Server Error: Errors in analytics queries or database operations are logged; check logs for details

Operational checks:
- Verify tenant_id in request path matches authenticated tenant
- Confirm filters (document_type, practice_area, jurisdiction_state) align with rule definitions
- Ensure is_enabled_for_validation is true for rules intended for client-side validation

**Section sources**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L134-L143)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L24-L96)

## Conclusion
The tenant management endpoints provide a robust, zero-knowledge, multi-tenant architecture for rule management, template inheritance, rule selection, and DRAFT analytics. Tenant isolation, hierarchical rule filtering, and client-side validation ensure scalability and compliance. Integration with tenant applications is straightforward via the documented endpoints and client-side validation engine.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Reference Summary

- Tenant Rules Management
  - GET /api/v1/tenant/rules
    - Filters: document_type, practice_area, status (active/archived)
    - Pagination: skip, limit
    - Response: Array of rules with metadata
  - GET /api/v1/tenant/rules/{id}
    - Response: Single rule with inheritance info
  - POST /api/v1/tenant/rules
    - Request: CreateTenantRuleRequest
    - Response: { id, rule_name, created_at }
  - PUT /api/v1/tenant/rules/{id}
    - Request: UpdateTenantRuleRequest
    - Response: { id, updated_at }
  - DELETE /api/v1/tenant/rules/{id}
    - Response: { id, archived_at }
  - GET /api/v1/tenant/rules/by-document-type
    - Filters: document_type (required), practice_area, jurisdiction_state
    - Response: { document_type, rules[], total }

- Template Inheritance
  - GET /api/v1/tenant/rule-templates
    - Filters: practice_area, document_type, jurisdiction_state
    - Pagination: skip, limit
    - Response: Array of templates with inheritance status
  - GET /api/v1/tenant/rule-templates/{id}
    - Response: Template detail with inheritance status
  - POST /api/v1/tenant/rule-templates/{id}/inherit
    - Request: InheritTemplateRequest
    - Response: { rule_id, template_id, inherited_at, is_customized }

- Rule Selection
  - POST /api/v1/tenant/validate/select-rules
    - Request: SelectRulesRequest
    - Response: { available_rules[], recommended_rules[] }
  - GET /api/v1/tenant/validate/enabled-rules
    - Filters: document_type (required), practice_area, jurisdiction_state
    - Response: { rules[], total }

- DRAFT Analytics
  - GET /tenant/draft/stats
    - Path: tenant_id
    - Response: { total_validations, success_rate, active_rules, documents_processed }
  - GET /tenant/draft/documents
    - Path: tenant_id
    - Filters: document_type, practice_area, validation_status, from_date, to_date, limit, offset
    - Response: { documents[], total_count, limit, offset, has_more }
  - GET /tenant/draft/documents/{document_id}
    - Path: tenant_id, document_id
    - Response: Document validation summary and results
  - GET /tenant/draft/analytics
    - Path: tenant_id
    - Filters: from_date, to_date
    - Response: { overview, by_document_type[], by_practice_area[], timeline[] }

**Section sources**
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L69-L302)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L61-L211)
- [rule_selection.py](file://app/api/v1/endpoints/rule_selection.py#L58-L175)
- [tenant_draft.py](file://app/api/v1/endpoints/tenant_draft.py#L24-L400)

### Rule Hierarchy and Filtering
- Validator levels (1–5):
  - Level 1: Universal (always included)
  - Level 2: Practice Area
  - Level 3: Specialization
  - Level 4: Document Type
  - Level 5: Jurisdiction (state/county/court)
- Filtering behavior:
  - Rule selection includes universal rules plus context-specific rules
  - Tenant rule listing supports document_type, practice_area, and active status
  - Template inheritance browsing supports practice_area, document_type, and jurisdiction filters

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L177-L231)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L800)

### Integration Patterns and Examples

- Tenant Onboarding Workflow
  - Steps:
    1. Generate API key for tenant (admin-managed)
    2. Inherit global templates as tenant rules
    3. Customize inherited rules as needed
    4. Enable rules for validation
    5. Validate documents using client-side engine

- Rule Synchronization Process
  - Steps:
    1. Client requests validation context with filters (practice_area, document_type, jurisdiction_state)
    2. Server returns encrypted rules and metadata
    3. Client decrypts and applies rules locally
    4. Optionally check for updates using version comparison

- Document Validation for Specific Jurisdictions
  - Steps:
    1. Select rules for validation (including jurisdiction-specific rules)
    2. Apply client-side validation engine
    3. Log validation metadata (zero-knowledge) via analytics endpoint

**Section sources**
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L89-L125)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [TENANT_APP_DRAFT_INTEGRATION_GUIDE.md](file://docs/handoff/TENANT_APP_DRAFT_INTEGRATION_GUIDE.md#L108-L200)

### Multi-Tenant Architecture Considerations
- Tenant isolation enforced by require_tenant_access
- API keys include access_level and tenant_id
- Models enforce business rules via constraints and indexes
- Analytics capture metadata only (zero-knowledge compliance)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L323-L356)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)