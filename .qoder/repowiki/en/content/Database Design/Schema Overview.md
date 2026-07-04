# Schema Overview

<cite>
**Referenced Files in This Document**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [template.py](file://app/models/template.py)
- [auth_v2.py](file://app/core/auth_v2.py)
- [security_middleware.py](file://app/core/security_middleware.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [analytics.py](file://app/services/analytics.py)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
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

## Introduction
This document provides a comprehensive schema overview of the TrueVow DRAFT™ Service multi-tenant validation system. It explains the architecture and design principles behind the centralized schema supporting:
- Global rule templates managed by SaaS Admin
- Tenant-specific rules managed by law firms
- Zero-knowledge privacy compliance ensuring no document content or client data is stored
- Authentication and authorization via hashed API keys
- Compliance monitoring through metadata-only analytics

It also covers the tenant scoping mechanism, template inheritance model, and high-level entity relationships among validation_rules, api_keys, and validation_analytics.

## Project Structure
The schema is defined in PostgreSQL with SQLAlchemy ORM models and FastAPI services. The central schema draft contains three primary tables:
- validation_rules: Stores both global templates and tenant-specific rules with hierarchical validator metadata
- api_keys: Encodes access levels and tenant scoping with bcrypt-hashed keys
- validation_analytics: Records metadata-only validation events for compliance monitoring

```mermaid
graph TB
subgraph "PostgreSQL Schema: draft"
VR["validation_rules<br/>Global templates + Tenant rules"]
AK["api_keys<br/>Hashed keys + access levels"]
VA["validation_analytics<br/>Metadata-only events"]
end
subgraph "Application Layer"
SRV["Rules Services"]
AS["Analytics Service"]
AUTH["Auth & Security"]
end
SRV --> VR
AS --> VA
AUTH --> AK
AUTH --> VR
AUTH --> VA
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L22-L469)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [auth_v2.py](file://app/core/auth_v2.py#L130-L202)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L22-L469)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [auth_v2.py](file://app/core/auth_v2.py#L130-L202)

## Core Components
- validation_rules
  - Supports both global templates (is_template = TRUE, tenant_id = NULL) and tenant-specific rules (is_template = FALSE, tenant_id = UUID)
  - Hierarchical validator metadata (levels 1–5) enables universal, practice-area, specialization, document-type, and jurisdiction-specific rules
  - Includes template inheritance tracking (inherited_from_template_id), customization flags, and rule selection controls
- api_keys
  - Stores bcrypt-hashed keys with access levels (tenant, admin, external)
  - Enforces tenant scoping (tenant_id = NULL for admin keys)
  - Includes rate limiting and usage tracking
- validation_analytics
  - Logs metadata-only validation events (no document content)
  - Tracks validation outcomes, rule usage, client info, and compliance flags
  - Enforces zero-knowledge via a strict constraint that content_uploaded must be FALSE

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)
- [auth_v2.py](file://app/core/auth_v2.py#L426-L519)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L314)

## Architecture Overview
The system follows a centralized schema with tenant scoping and zero-knowledge privacy:
- Centralized schema draft with three core tables
- Tenant isolation via tenant_id and access-level constraints
- Template inheritance enabling law firms to adopt and customize global templates
- Zero-knowledge architecture enforced by schema constraints and service logic

```mermaid
erDiagram
VALIDATION_RULES {
uuid id PK
uuid tenant_id
boolean is_template
uuid inherited_from_template_id FK
boolean is_customized
integer version
integer validator_level
string validator_name
string validator_type
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
string jurisdiction_court
jsonb validator_config
string error_message
string warning_message
string info_message
string severity
boolean is_active
boolean is_required
boolean is_enabled_for_validation
uuid[] depends_on_rule_ids
timestamptz created_at
timestamptz updated_at
timestamptz archived_at
text notes
}
API_KEYS {
uuid id PK
string key_hash
string key_prefix
string access_level
uuid tenant_id
text description
boolean is_active
timestamptz expires_at
timestamptz last_used_at
integer usage_count
integer rate_limit_per_minute
integer rate_limit_per_hour
uuid created_by
timestamptz created_at
timestamptz revoked_at
}
VALIDATION_ANALYTICS {
uuid id PK
uuid tenant_id
uuid user_id
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
string source_type
boolean validation_passed
integer errors_count
integer warnings_count
integer info_count
uuid[] selected_rule_ids
integer rules_checked
integer rules_passed
integer rules_failed
integer validation_duration_ms
bigint document_size_bytes
string document_format
string email_message_id
string email_subject_hash
string attachment_filename
string attachment_mime_type
bigint attachment_size_bytes
string client_type
string client_version
string device_id
uuid session_id
timestamptz validated_at
boolean content_uploaded
text notes
}
VALIDATION_RULES }o--|| VALIDATION_RULES : "inherits from (template)"
VALIDATION_RULES ||--o{ VALIDATION_ANALYTICS : "used in validation"
API_KEYS ||--o{ VALIDATION_ANALYTICS : "logs events"
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L273)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L314)
- [auth_v2.py](file://app/core/auth_v2.py#L426-L519)

## Detailed Component Analysis

### validation_rules: Multi-Tenant Rule Library
- Dual-purpose design:
  - Global templates: is_template = TRUE, tenant_id = NULL
  - Tenant-specific rules: is_template = FALSE, tenant_id = UUID
- Template inheritance:
  - inherited_from_template_id links tenant rules to their originating template
  - is_customized indicates post-inheritance modifications
  - template_version tracks template version at time of inheritance
- Hierarchical validator metadata:
  - validator_level (1–5) with practice_area, specialization, document_type, and jurisdiction_* fields
- Rule selection and lifecycle:
  - is_enabled_for_validation controls whether a rule participates in validation
  - is_active/archived_at manage lifecycle
  - depends_on_rule_ids supports inter-rule dependencies

```mermaid
classDiagram
class ValidationRule {
+uuid id
+uuid tenant_id
+boolean is_template
+uuid inherited_from_template_id
+boolean is_customized
+integer version
+integer validator_level
+string validator_name
+string validator_type
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+string jurisdiction_court
+jsonb validator_config
+string error_message
+string warning_message
+string info_message
+string severity
+boolean is_active
+boolean is_required
+boolean is_enabled_for_validation
+uuid[] depends_on_rule_ids
+timestamptz created_at
+timestamptz updated_at
+timestamptz archived_at
+text notes
}
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)

### api_keys: Authentication and Authorization
- Key encoding:
  - bcrypt hashes keys; key_prefix enables fast lookup
  - access_level determines privileges (tenant, admin, external)
- Tenant scoping:
  - tenant_id = NULL for admin keys; tenant_id = UUID for tenant keys
  - Constraints enforce access-level and tenant_id consistency
- Usage tracking and rate limiting:
  - last_used_at and usage_count track utilization
  - rate_limit_per_minute and rate_limit_per_hour control throughput
- Authentication pipeline:
  - get_api_key_from_header extracts key from Authorization or X-API-Key
  - authenticate_api_key verifies hash, checks activity/expiry, updates usage

```mermaid
sequenceDiagram
participant Client as "Client"
participant Sec as "SecurityMiddleware"
participant Auth as "Auth Module"
participant DB as "Database"
Client->>Sec : "HTTP Request (Authorization/X-API-Key)"
Sec->>Sec : "Inject Authorization : Bearer if X-API-Key present"
Sec->>Auth : "get_api_key_from_header()"
Auth->>DB : "Lookup APIKey by key_prefix"
DB-->>Auth : "APIKey record"
Auth->>Auth : "verify_api_key(hash)"
Auth->>DB : "Update last_used_at and usage_count"
Auth-->>Sec : "Key data (access_level, tenant_id)"
Sec-->>Client : "Proceed to protected endpoint"
```

**Diagram sources**
- [security_middleware.py](file://app/core/security_middleware.py#L320-L425)
- [auth_v2.py](file://app/core/auth_v2.py#L94-L202)
- [auth_v2.py](file://app/core/auth_v2.py#L426-L519)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L426-L519)
- [security_middleware.py](file://app/core/security_middleware.py#L320-L425)

### validation_analytics: Compliance Monitoring (Zero-Knowledge)
- Metadata-only logging:
  - Stores validation outcomes, rule usage, client info, and session identifiers
  - Enforces zero-knowledge via content_uploaded = FALSE constraint
- Compliance flags:
  - is_compliance_issue marks flagged events for oversight
  - Notes field reserved for compliance investigations (no content)
- Service integration:
  - AnalyticsService logs events and aggregates usage statistics
  - Supports querying by tenant, time range, and outcome metrics

```mermaid
flowchart TD
Start(["Validation Completed"]) --> Collect["Collect Metadata"]
Collect --> Validate["Enforce Zero-Knowledge Constraints"]
Validate --> Valid{"content_uploaded == FALSE?"}
Valid --> |No| Reject["Reject Event (Constraint Violation)"]
Valid --> |Yes| Persist["Persist to validation_analytics"]
Persist --> Aggregate["Aggregate Stats (Pass/Fail, Durations)"]
Aggregate --> End(["Ready for Reports"])
Reject --> End
```

**Diagram sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L314)
- [analytics.py](file://app/services/analytics.py#L38-L118)

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L314)
- [analytics.py](file://app/services/analytics.py#L38-L118)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L304)

### Template Inheritance Model and Tenant Scoping
- Global templates:
  - Managed by SaaS Admin; is_template = TRUE, tenant_id = NULL
  - Available for browsing and inheritance by tenants
- Tenant-specific rules:
  - Created by law firms; is_template = FALSE, tenant_id = UUID
  - Can inherit from global templates and be customized afterward
- Inheritance tracking:
  - inherited_from_template_id links tenant rules to templates
  - is_customized indicates modifications post-inheritance
  - template_version captures template version at time of inheritance
- Tenant scoping:
  - All queries filter by tenant_id for tenant-specific data
  - Admin keys bypass tenant filtering for cross-tenant operations

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant Tenant as "Law Firm"
participant DB as "Database"
Admin->>DB : "Create Global Template"
Tenant->>DB : "Browse Templates"
Tenant->>DB : "Inherit Template (tenant_id, inherited_from_template_id)"
DB-->>Tenant : "Create Tenant Rule (is_customized=false)"
Tenant->>DB : "Update Rule (mark is_customized=true)"
DB-->>Tenant : "Updated Tenant Rule"
```

**Diagram sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L566-L746)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L175)

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L566-L746)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L175)

## Dependency Analysis
- Database schema and ORM models:
  - draft_v2_correct.sql defines tables, constraints, indexes, and comments
  - validation_rule_v2.py, analytics_v2.py, and template.py map to tables with SQLAlchemy ORM
- Services depend on models and database sessions:
  - Rules services manage template inheritance and tenant rules
  - Analytics service logs and aggregates validation events
- Authentication and security:
  - auth_v2.py enforces access levels and tenant scoping
  - security_middleware.py injects Authorization headers and sanitizes errors

```mermaid
graph LR
DB["PostgreSQL Schema (draft)"] --> ORM["SQLAlchemy Models"]
ORM --> RS["Rules Services"]
ORM --> AS["Analytics Service"]
Auth["Auth & Security"] --> RS
Auth --> AS
Sec["Security Middleware"] --> Auth
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L22-L469)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L27-L335)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L22-L469)

## Performance Considerations
- Indexes on frequently filtered columns (tenant_id, is_template, validator hierarchy fields) improve query performance for rule retrieval and analytics
- Materialized views (e.g., template_inheritance_stats) support reporting on inheritance patterns
- Constraint checks ensure data integrity and prevent misuse of zero-knowledge fields
- Rate limiting and request size limits protect system resources

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures:
  - Invalid or expired API keys result in 401 Unauthorized
  - Verify key format (draft_live_), hash correctness, and expiry
- Authorization errors:
  - Tenant keys must match tenant_id; admin keys bypass tenant filtering
  - External keys cannot access tenant data
- Zero-knowledge violations:
  - content_uploaded must be FALSE; attempts to set it otherwise are rejected
- Request limits:
  - Excessive request sizes or missing headers trigger sanitization and audit logging

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L130-L202)
- [security_middleware.py](file://app/core/security_middleware.py#L320-L425)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L314)

## Conclusion
The TrueVow DRAFT™ Service employs a centralized, zero-knowledge schema with robust tenant scoping and template inheritance. By storing only attorney’s work product (templates and rules) and processing client data ephemerally, the system maintains strict privacy compliance while enabling powerful multi-tenant validation capabilities. The architecture balances flexibility for law firms with strong governance for SaaS Admin, supported by comprehensive analytics and security controls.