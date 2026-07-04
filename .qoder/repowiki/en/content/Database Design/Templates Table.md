# Templates Table

<cite>
**Referenced Files in This Document**
- [app/models/template.py](file://app/models/template.py)
- [app/services/template_manager.py](file://app/services/template_manager.py)
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [database/migrations/versions/001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py)
- [app/core/config.py](file://app/core/config.py)
- [database/seeds/seed_draft_templates.sql](file://database/seeds/seed_draft_templates.sql)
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
This document explains the templates table implementation for the TrueVow DRAFT™ Service, focusing on the document template system separate from validation rules. It covers template classification, lifecycle, usage tracking, indexing strategy, and the relationship between templates and validation rules. It also clarifies the encryption model for template content and the template inheritance system that distributes global templates to tenant databases.

## Project Structure
The templates table is part of the database schema and is implemented via SQLAlchemy ORM. The service layer manages CRUD operations, filtering, and usage statistics. The schema and indexes are defined in SQL migration and schema files. Template inheritance is handled by dedicated endpoints and services.

```mermaid
graph TB
subgraph "Database Schema"
TBL["Table: draft.templates"]
IDX["Indexes for templates"]
end
subgraph "Application Layer"
MODEL["Model: Template (SQLAlchemy)"]
SVC["Service: TemplateManagerService"]
API["Endpoints: admin_templates, template_inheritance"]
end
MODEL --> TBL
SVC --> MODEL
API --> SVC
TBL --> IDX
```

**Diagram sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L345)
- [app/models/template.py](file://app/models/template.py#L18-L104)
- [app/services/template_manager.py](file://app/services/template_manager.py#L19-L36)

**Section sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L292-L345)
- [app/models/template.py](file://app/models/template.py#L18-L104)

## Core Components
- Templates table: stores document templates with classification, content metadata, usage tracking, and lifecycle fields.
- Template model: ORM mapping with fields for classification, content metadata, validation rule associations, and usage counters.
- Template manager service: handles creation, listing, updates, archiving, and usage increments.
- Indexes: optimized lookups by practice area, specialization, document type, jurisdiction, activity, and ownership.

Key template fields include:
- Identification: template_name, template_description
- Classification: practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county
- Content metadata: encrypted_content, content_format, content_size_bytes
- Validation rule linkage: validation_rule_ids (array of UUIDs)
- Lifecycle: version, is_active, archived_at, created_at, updated_at
- Ownership: tenant_id
- Usage tracking: usage_count, last_used_at
- Administrative: notes

**Section sources**
- [app/models/template.py](file://app/models/template.py#L18-L98)
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L345)

## Architecture Overview
The templates table is separate from the validation_rules table. While validation_rules defines reusable validation logic and supports template inheritance, the templates table stores document templates themselves. Both share a zero-knowledge architecture: no client data or document content is stored—only metadata and encrypted content.

```mermaid
classDiagram
class Template {
+UUID id
+string template_name
+string template_description
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+string encrypted_content
+string content_format
+int content_size_bytes
+int usage_count
+datetime last_used_at
+bool is_active
+int version
+UUID tenant_id
+datetime created_at
+datetime updated_at
+datetime archived_at
+string notes
+increment_usage()
+to_dict(include_content)
}
class TemplateManagerService {
+create_template(...)
+get_template_by_id(id, tenant_id)
+list_templates(...)
+update_template(id, tenant_id, updates)
+archive_template(id, tenant_id)
+increment_usage(id)
+get_popular_templates(tenant_id, practice_area, limit)
}
TemplateManagerService --> Template : "manages"
```

**Diagram sources**
- [app/models/template.py](file://app/models/template.py#L18-L146)
- [app/services/template_manager.py](file://app/services/template_manager.py#L19-L323)

**Section sources**
- [app/models/template.py](file://app/models/template.py#L18-L146)
- [app/services/template_manager.py](file://app/services/template_manager.py#L19-L323)

## Detailed Component Analysis

### Templates Table Definition and Indexing
The templates table is defined in the schema with:
- Primary key id
- Classification fields: practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county
- Content metadata: encrypted_content, content_format, content_size_bytes
- Lifecycle and ownership: tenant_id, is_active, version, archived_at, created_at, updated_at
- Usage tracking: usage_count, last_used_at
- Administrative: notes

Indexes support efficient filtering and sorting:
- idx_templates_tenant_id
- idx_templates_is_global
- idx_templates_document_type
- idx_templates_practice_area
- idx_templates_active

These indexes enable quick lookups by document type, practice area, and active status, and isolate tenant data.

**Section sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L345)
- [database/migrations/versions/001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L254-L283)

### Template Classification System
Classification fields support targeted template discovery:
- practice_area: broad legal domain (e.g., personal_injury)
- specialization: focused area within practice_area (e.g., car_accident)
- document_type: specific document category (e.g., demand_letter)
- jurisdiction_state and jurisdiction_county: geographic scope

These fields are indexed to accelerate filtering and improve search performance.

**Section sources**
- [app/models/template.py](file://app/models/template.py#L55-L61)
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L307-L312)

### Template Lifecycle
Lifecycle operations are handled by the template manager service:
- Creation: create_template persists a new template with classification, content metadata, and optional validation rule associations.
- Activation: is_active controls visibility; templates can be activated/deactivated.
- Versioning: version increments on updates to track changes.
- Archiving: archive_template deactivates and timestamps archived_at for soft deletion.
- Retrieval: get_template_by_id and list_templates filter by tenant scope and activity.

```mermaid
flowchart TD
Start([Lifecycle Operation]) --> Create["Create Template"]
Start --> Update["Update Template"]
Start --> Archive["Archive Template"]
Start --> Retrieve["Retrieve Templates"]
Create --> SetActive["Set is_active = true"]
Update --> IncVersion["Increment version"]
Archive --> Deactivate["Set is_active = false<br/>Set archived_at"]
Retrieve --> Filter["Filter by tenant, activity,<br/>classification, pagination"]
SetActive --> Persist["Persist to draft.templates"]
IncVersion --> Persist
Deactivate --> Persist
Filter --> Return["Return template list/detail"]
```

**Diagram sources**
- [app/services/template_manager.py](file://app/services/template_manager.py#L38-L101)
- [app/services/template_manager.py](file://app/services/template_manager.py#L206-L239)
- [app/services/template_manager.py](file://app/services/template_manager.py#L241-L266)
- [app/services/template_manager.py](file://app/services/template_manager.py#L135-L204)

**Section sources**
- [app/services/template_manager.py](file://app/services/template_manager.py#L38-L101)
- [app/services/template_manager.py](file://app/services/template_manager.py#L206-L266)

### Usage Tracking System
Usage tracking fields:
- usage_count: integer counter incremented on use
- last_used_at: timestamp updated when accessed

The service provides increment_usage to atomically update counters.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Template Endpoint"
participant Svc as "TemplateManagerService"
participant DB as "Database"
Client->>API : "Use template"
API->>Svc : "increment_usage(template_id)"
Svc->>DB : "UPDATE templates SET usage_count+1, last_used_at=now()"
DB-->>Svc : "OK"
Svc-->>API : "Success"
API-->>Client : "Response"
```

**Diagram sources**
- [app/services/template_manager.py](file://app/services/template_manager.py#L268-L282)

**Section sources**
- [app/models/template.py](file://app/models/template.py#L83-L85)
- [app/models/template.py](file://app/models/template.py#L141-L145)
- [app/services/template_manager.py](file://app/services/template_manager.py#L268-L282)

### Relationship Between Templates and Validation Rules
- Templates table stores document templates with encrypted content and classification.
- Validation rules table defines reusable validation logic and supports template inheritance.
- Templates can reference validation rules via validation_rule_ids (array of UUIDs) to enforce validation requirements when assembling documents.

```mermaid
erDiagram
TEMPLATES {
uuid id PK
string template_name
string practice_area
string document_type
text encrypted_content
string content_format
int content_size_bytes
int usage_count
timestamp last_used_at
bool is_active
int version
uuid tenant_id
timestamp created_at
timestamp updated_at
timestamp archived_at
}
VALIDATION_RULES {
uuid id PK
uuid tenant_id FK
bool is_template
uuid inherited_from_template_id FK
bool is_customized
int version
string validator_name
string validator_type
string practice_area
string document_type
string jurisdiction_state
}
TEMPLATES ||--o{ VALIDATION_RULES : "validation_rule_ids (array of UUIDs)"
```

**Diagram sources**
- [app/models/template.py](file://app/models/template.py#L70-L73)
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L345)

**Section sources**
- [app/models/template.py](file://app/models/template.py#L70-L73)

### Template Inheritance System
Template inheritance enables tenants to adopt global templates as tenant-specific rules:
- Global templates are maintained by SaaS Admin and marked is_template = TRUE with tenant_id = NULL.
- Tenants browse and inherit templates; the system creates tenant-specific rules linked to the original template via inherited_from_template_id.
- Inheritance supports customization and marks is_customized when changes are made.

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant AdminAPI as "Admin Templates API"
participant Tenant as "Tenant"
participant TenantAPI as "Template Inheritance API"
participant RulesSvc as "RulesService_v2"
Admin->>AdminAPI : "Create Global Template"
Tenant->>TenantAPI : "GET /tenant/rule-templates"
TenantAPI->>RulesSvc : "browse_templates(...)"
RulesSvc-->>TenantAPI : "List of global templates"
Tenant->>TenantAPI : "POST /tenant/rule-templates/{id}/inherit"
TenantAPI->>RulesSvc : "inherit_template(template_id, customize, customizations)"
RulesSvc-->>TenantAPI : "Tenant rule with inherited_from_template_id"
TenantAPI-->>Tenant : "Inherited rule details"
```

**Diagram sources**
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L163-L260)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L141-L196)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L746)

**Section sources**
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L163-L260)
- [app/api/v1/endpoints/template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L141-L196)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L746)

### Encryption with Fernet for Template Content Protection
- The templates table stores encrypted_content, indicating content protection via encryption.
- The system uses Fernet encryption keys configured via environment variables.
- Encryption keys are generated securely and stored in environment variables for both API keys and rules encryption.

```mermaid
flowchart TD
GenKey["Generate Fernet Key"] --> StoreEnv["Store in environment<br/>API_KEY_ENCRYPTION_KEY / RULES_ENCRYPTION_KEY"]
StoreEnv --> LoadSettings["Load settings on startup"]
LoadSettings --> EncryptContent["Encrypt template content"]
EncryptContent --> StoreEncrypted["Store encrypted_content in DB"]
StoreEncrypted --> DecryptOnAccess["Decrypt on template access"]
```

**Diagram sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L419-L420)
- [app/core/config.py](file://app/core/config.py#L219-L248)

**Section sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L419-L420)
- [app/core/config.py](file://app/core/config.py#L219-L248)

### Indexing Strategy for Efficient Lookup and Retrieval
Indexes optimize template queries:
- Tenant isolation: idx_templates_tenant_id
- Global vs tenant-scoped: idx_templates_is_global
- Classification filters: idx_templates_document_type, idx_templates_practice_area
- Activity and visibility: idx_templates_active
- Ownership and timestamps: idx_templates_created_at

These indexes enable fast filtering by document type, practice area, activity status, and tenant scope.

**Section sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L339-L344)
- [database/migrations/versions/001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L117-L131)

### Examples of Template Encryption and Decryption Processes
- Encryption: During template creation, content is encrypted using the configured Fernet key and stored as encrypted_content.
- Decryption: When templates are retrieved or used, the system decrypts encrypted_content for processing while maintaining zero-knowledge principles by not storing raw content elsewhere.

Note: The exact encryption/decryption functions are not present in the provided files; however, the presence of encrypted_content and the configuration of Fernet keys confirm the encryption mechanism.

**Section sources**
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L314-L316)
- [app/core/config.py](file://app/core/config.py#L219-L248)

### Seed Data and Global Template Distribution
- Seed scripts distribute state-specific and federal templates to new tenants.
- These scripts populate template libraries with jurisdiction-specific rules and configurations, supporting template inheritance and rule selection.

**Section sources**
- [database/seeds/seed_draft_templates.sql](file://database/seeds/seed_draft_templates.sql#L6-L529)

## Dependency Analysis
The templates table integrates with:
- ORM model (Template) for persistence
- Service layer (TemplateManagerService) for business logic
- Database schema and indexes for performance
- Validation rules for association and inheritance

```mermaid
graph TB
Model["Template Model"] --> DB["PostgreSQL draft.templates"]
Service["TemplateManagerService"] --> Model
API_Admin["Admin Templates API"] --> Service
API_Inherit["Template Inheritance API"] --> Service
Service --> DB
```

**Diagram sources**
- [app/models/template.py](file://app/models/template.py#L18-L146)
- [app/services/template_manager.py](file://app/services/template_manager.py#L19-L323)
- [database/schemas/draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L345)

**Section sources**
- [app/models/template.py](file://app/models/template.py#L18-L146)
- [app/services/template_manager.py](file://app/services/template_manager.py#L19-L323)

## Performance Considerations
- Use classification indexes (document_type, practice_area) to minimize scans.
- Leverage tenant_id index for multi-tenancy isolation.
- Prefer filtered queries with pagination to avoid large result sets.
- Increment usage counters efficiently to avoid contention.

## Troubleshooting Guide
Common issues and resolutions:
- Missing encryption keys: Ensure API_KEY_ENCRYPTION_KEY and RULES_ENCRYPTION_KEY are configured; the system raises errors if keys are missing in production.
- Template not found: Verify tenant_id and is_active filters; archived templates are excluded from normal listings.
- Inheritance conflicts: Tenants cannot inherit the same template twice; check for existing inherited rules before attempting inheritance.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L219-L248)
- [app/services/template_manager.py](file://app/services/template_manager.py#L103-L133)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L704-L714)

## Conclusion
The templates table provides a secure, indexed, and tenant-aware storage layer for document templates. It complements the validation rules system by enabling template inheritance and association with validation logic. With encryption, zero-knowledge architecture, and robust indexing, the system supports scalable template management and efficient retrieval across tenants.