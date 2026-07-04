# Validation Rules Table

<cite>
**Referenced Files in This Document**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [arizona_templates.json](file://database/seeds/state_templates/arizona_templates.json)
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
This document explains the validation_rules table implementation that powers the TrueVow DRAFT™ Service’s zero-knowledge validation architecture. It covers the complete schema, business logic constraints, template inheritance, rule selection, and indexing strategy. It also provides practical examples of validator configurations and explains how the system enforces tenant scoping, rule status controls, and hierarchical rule targeting across five validation levels.

## Project Structure
The validation_rules table is defined in the ORM model and enforced by database migrations. It integrates with:
- API endpoints for rule synchronization and health checks
- Services for template management, tenant rules, and inheritance
- A validation engine that executes rules client-side after downloading encrypted rule sets

```mermaid
graph TB
subgraph "Database Layer"
VR["validation_rules table<br/>PostgreSQL"]
end
subgraph "Application Layer"
API["FastAPI Endpoints<br/>validation_rules.py"]
SVC["Services<br/>rules_service_v2.py<br/>validation_rules_sync.py"]
MODEL["ORM Model<br/>validation_rule_v2.py"]
ENGINE["Validation Engine<br/>validation_engine.py"]
end
API --> SVC
SVC --> MODEL
MODEL --> VR
SVC --> VR
ENGINE --> SVC
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L357)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L34-L132)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L17-L224)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L28-L800)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L345)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L357)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L34-L132)

## Core Components
The validation_rules table supports:
- Global templates (managed by SaaS Admin) and tenant-specific rules (managed by law firms)
- Template inheritance with customization tracking
- Hierarchical rule targeting across five levels
- Flexible validator configuration via JSONB
- Rule selection and status controls for validation

Key columns and constraints:
- Primary key: id (UUID)
- Tenant scoping: tenant_id (nullable)
- Template flags: is_template (boolean)
- Template metadata: template_name, template_description
- Rule metadata: rule_name
- Inheritance: inherited_from_template_id (foreign key), is_customized, template_version
- Validator hierarchy: validator_level (1–5), validator_name, validator_type, plus jurisdiction fields
- Configuration: validator_config (JSONB)
- Messages and severity: error_message, warning_message, info_message, severity
- Status: is_active, is_required, is_enabled_for_validation
- Versioning: version
- Dependencies: depends_on_rule_ids (array of UUIDs)
- Administrative: created_by, created_at, updated_at, archived_at, notes

Business logic constraints enforce:
- validator_level between 1 and 5
- severity in ('error', 'warning', 'info')
- Template rules must have template_name and tenant_id=null
- Tenant rules must have tenant_id set
- Inheritance relationship with cascade behavior

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L103-L342)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L92-L112)

## Architecture Overview
The system follows a zero-knowledge architecture:
- Rules are synced to client devices (encrypted)
- Document validation runs client-side
- Only metadata is logged server-side

```mermaid
sequenceDiagram
participant Client as "Client Device"
participant API as "Validation Rules API"
participant Sync as "Sync Service"
participant DB as "PostgreSQL"
participant Engine as "Validation Engine"
Client->>API : POST /validation-rules/sync
API->>Sync : get_validation_rules(tenant_id, filters)
Sync->>DB : Query active rules (by level and filters)
DB-->>Sync : Matching rules (encrypted)
Sync-->>API : Encrypted rules payload
API-->>Client : Encrypted rules + metadata
Client->>Engine : Run validation with downloaded rules
Engine-->>Client : Validation results (no document content uploaded)
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

## Detailed Component Analysis

### Schema and Columns
- Primary key: id (UUID)
- Tenant scoping: tenant_id (nullable)
- Template flags: is_template (boolean)
- Template metadata: template_name, template_description
- Rule metadata: rule_name
- Inheritance: inherited_from_template_id (foreign key), is_customized, template_version
- Validator hierarchy: validator_level (1–5), validator_name, validator_type, plus jurisdiction fields
- Configuration: validator_config (JSONB)
- Messages and severity: error_message, warning_message, info_message, severity
- Status: is_active, is_required, is_enabled_for_validation
- Versioning: version
- Dependencies: depends_on_rule_ids (array of UUIDs)
- Administrative: created_by, created_at, updated_at, archived_at, notes

Constraints and indexes:
- Level constraint: validator_level between 1 and 5
- Severity constraint: severity in ('error', 'warning', 'info')
- Template business logic constraints
- Foreign key on inherited_from_template_id
- Extensive indexes for tenant scoping, template browsing, and rule filtering

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L103-L342)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L92-L132)

### Template Inheritance System
Tenants can browse global templates and inherit them as tenant-specific rules. During inheritance:
- A new tenant rule is created with inherited_from_template_id pointing to the template
- Fields are copied from the template unless customized
- is_customized is set to true when modifications occur
- template_version captures the template version at time of inheritance

```mermaid
sequenceDiagram
participant Tenant as "Tenant"
participant API as "Template Inheritance API"
participant Service as "TemplateInheritanceService"
participant DB as "PostgreSQL"
Tenant->>API : POST /tenant/rule-templates/{id}/inherit
API->>Service : inherit_template(template_id, customize, customizations)
Service->>DB : Query template (active, global)
Service->>DB : Insert tenant rule (copied fields)
DB-->>Service : New rule with inherited_from_template_id
Service-->>API : Inherited rule details
API-->>Tenant : Success response
```

**Diagram sources**
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L745)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L141-L195)

### Rule Selection and Status Tracking
Rule selection during validation is controlled by:
- is_enabled_for_validation: whether a rule participates in validation
- is_active: whether a rule is active
- is_required: whether a rule cannot be disabled
- validator_level: determines which rules are included based on context

The sync service builds rule sets by combining:
- Universal rules (level 1) when include_universal is true
- Practice area rules (level 2) when practice_area is provided
- Specialization rules (level 3) when both practice_area and specialization are provided
- Document type rules (level 4) when document_type is provided
- Jurisdiction rules (level 5) when jurisdiction_state is provided

```mermaid
flowchart TD
Start(["Start Sync"]) --> CheckUniversal["include_universal?"]
CheckUniversal --> |Yes| AddLevel1["Add Level 1 Universal Rules"]
CheckUniversal --> |No| SkipLevel1["Skip Level 1"]
AddLevel1 --> CheckPA["practice_area provided?"]
SkipLevel1 --> CheckPA
CheckPA --> |Yes| AddLevel2["Add Level 2 Practice Area Rules"]
CheckPA --> |No| CheckSpec["specialization provided?"]
AddLevel2 --> CheckSpec
CheckSpec --> |Yes| AddLevel3["Add Level 3 Specialization Rules"]
CheckSpec --> |No| CheckDoc["document_type provided?"]
AddLevel3 --> CheckDoc
CheckDoc --> |Yes| AddLevel4["Add Level 4 Document Type Rules"]
CheckDoc --> |No| CheckState["jurisdiction_state provided?"]
AddLevel4 --> CheckState
CheckState --> |Yes| AddLevel5["Add Level 5 Jurisdiction Rules"]
CheckState --> |No| Dedup["Remove Duplicates"]
AddLevel5 --> Dedup
Dedup --> Build["Build Response + Encrypt"]
Build --> End(["End"])
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

### Validator Configuration Using JSONB
validator_config stores flexible rule definitions as JSONB. Example configurations include:
- Required field checks with patterns and error messages
- Content checks for required sections and keywords
- Format checks for headers and captions
- Citation checks for legal citations
- Length checks for word and character counts

These configurations are consumed by the validation engine to evaluate documents client-side.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L236-L241)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L345)
- [arizona_templates.json](file://database/seeds/state_templates/arizona_templates.json#L12-L109)

### Business Logic Constraints and Foreign Key Relationships
- validator_level must be 1–5
- severity must be 'error', 'warning', or 'info'
- Template rules must have template_name and tenant_id=null
- Tenant rules must have tenant_id set
- Inheritance relationship with ondelete='SET NULL'

```mermaid
classDiagram
class ValidationRule {
+UUID id
+UUID tenant_id
+bool is_template
+string template_name
+string template_description
+string rule_name
+UUID inherited_from_template_id
+bool is_customized
+int template_version
+int validator_level
+string validator_name
+string validator_type
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+string jurisdiction_court
+dict validator_config
+string error_message
+string warning_message
+string info_message
+string severity
+bool is_active
+bool is_required
+bool is_enabled_for_validation
+int version
+UUID[] depends_on_rule_ids
+UUID created_by
+datetime created_at
+datetime updated_at
+datetime archived_at
+string notes
}
ValidationRule --> ValidationRule : "inherited_from_template_id (FK)"
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L357)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L107-L112)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L92-L112)

### Comprehensive Examples of Rule Configurations
Below are representative examples of validator_config structures used across Arizona templates:

- Required field with pattern:
  - Fields: field_name, pattern, required, error_message
  - Severity: error

- Section existence check:
  - Fields: check_type='section_exists', section_name, keywords[], required, error_message
  - Severity: error or warning

- Content presence:
  - Fields: check_type='content_exists', required_content, error_message
  - Severity: error

- Keyword presence:
  - Fields: check_type='contains_keywords', keywords[], require_all, error_message
  - Severity: warning or info

- Citation verification:
  - Fields: check_type='citation_check', citation, error_message
  - Severity: error

- Length constraints:
  - Fields: min_words, max_words, min_characters, max_characters, error_message
  - Severity: error

These examples demonstrate how JSONB enables flexible, extensible rule definitions while maintaining strong validation semantics.

**Section sources**
- [arizona_templates.json](file://database/seeds/state_templates/arizona_templates.json#L12-L109)
- [validation_engine.py](file://app/services/validation_engine.py#L116-L343)

## Dependency Analysis
The validation_rules table integrates with:
- API endpoints for rule synchronization and health checks
- Services for template management, tenant rules, and inheritance
- Validation engine for client-side rule execution

```mermaid
graph TB
VR["validation_rules (table)"]
API["validation_rules.py"]
SVC1["rules_service_v2.py"]
SVC2["validation_rules_sync.py"]
ENGINE["validation_engine.py"]
API --> SVC2
SVC1 --> VR
SVC2 --> VR
ENGINE --> SVC2
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L17-L224)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L28-L800)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L345)

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L17-L224)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L28-L800)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L345)

## Performance Considerations
Indexing strategy for optimal query performance:
- Single-column indexes:
  - tenant_id
  - is_template
  - inherited_from_template_id
  - validator_level
  - practice_area
  - specialization
  - document_type
  - jurisdiction_state
  - is_active
  - is_enabled_for_validation
  - created_at
  - updated_at
- Composite indexes:
  - tenant_id + document_type
  - is_template + practice_area

These indexes support:
- Tenant-scoped queries
- Template browsing and inheritance checks
- Rule filtering by practice area, specialization, document type, and jurisdiction
- Efficient rule selection during validation sync

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L80-L96)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L117-L131)

## Troubleshooting Guide
Common issues and resolutions:
- Template not found when inheriting:
  - Ensure the template is active and global (is_template=true, tenant_id=null)
  - Check for duplicate inheritance attempts (conflict raised if already inherited)

- Rule not appearing in sync:
  - Verify is_active=true and archived_at=null
  - Confirm is_enabled_for_validation=true for inclusion in validation
  - Ensure validator_level and jurisdiction filters match the request

- Validation engine errors:
  - Inspect rule_type and validator_config for unsupported combinations
  - Validate regex patterns and required fields in JSONB configuration

- Constraint violations:
  - validator_level must be 1–5
  - severity must be 'error', 'warning', or 'info'
  - Template rules must include template_name and null tenant_id
  - Tenant rules must include a tenant_id

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L691-L745)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L345)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)

## Conclusion
The validation_rules table provides a robust, scalable foundation for a zero-knowledge validation system. Its five-level hierarchy, flexible JSONB configuration, and inheritance model enable SaaS Admins to publish global templates while allowing law firms to tailor rules to their practice areas, specializations, document types, and jurisdictions. The indexing strategy and service-layer logic ensure efficient rule selection and synchronization, while strict business constraints maintain data integrity across tenant scopes.