# Template Management System

<cite>
**Referenced Files in This Document**
- [template.py](file://app/models/template.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [template_manager.py](file://app/services/template_manager.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [admin_templates.py](file://app/api/v1/endpoints/admin_templates.py)
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [auth_v2.py](file://app/core/auth_v2.py)
- [config.py](file://app/core/config.py)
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
This document explains the template management system that powers the validation engine. It covers the template inheritance hierarchy, how global templates are applied to tenant-specific rules, and the template resolution process. It also documents template data structures, rule extraction mechanisms, synchronization between SaaS Admin and tenant applications, and implementation details around template loading, caching, and validation rule compilation. The document includes configuration schema, inheritance patterns, conflict resolution strategies, versioning and update mechanisms, backward compatibility handling, debugging, and the relationship between templates and the hierarchical validation system.

## Project Structure
The template management system spans models, services, APIs, and core infrastructure:
- Models define the data structures for templates and validation rules, including inheritance and scoping.
- Services encapsulate business logic for template creation, updates, inheritance, and rule selection.
- APIs expose endpoints for SaaS Admin and tenants to manage and consume templates and rules.
- Core modules handle authentication, authorization, and configuration.

```mermaid
graph TB
subgraph "Models"
VR["ValidationRule (validation_rule_v2.py)"]
TM["Template (template.py)"]
end
subgraph "Services"
GRT["GlobalRuleTemplatesService (rules_service_v2.py)"]
TIS["TemplateInheritanceService (rules_service_v2.py)"]
TRS["TenantRulesService (rules_service_v2.py)"]
VRS["ValidationRulesSyncService (validation_rules_sync.py)"]
TMS["TemplateManagerService (template_manager.py)"]
end
subgraph "APIs"
ART["Admin Rule Templates (admin_rule_templates.py)"]
AT["Admin Templates (admin_templates.py)"]
TI["Template Inheritance (template_inheritance.py)"]
TR["Tenant Rules (tenant_rules.py)"]
end
subgraph "Core"
AUTH["Auth & AuthZ (auth_v2.py)"]
CFG["Config (config.py)"]
end
VR --> GRT
VR --> TIS
VR --> TRS
VR --> VRS
ART --> GRT
AT --> GRT
TI --> TIS
TR --> TRS
AUTH --> ART
AUTH --> AT
AUTH --> TI
AUTH --> TR
CFG --> VRS
CFG --> AUTH
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L878)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L1-L300)
- [admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L1-L455)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L1-L211)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L1-L302)
- [auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [config.py](file://app/core/config.py#L1-L367)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L878)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L1-L300)
- [admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L1-L455)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L1-L211)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L1-L302)
- [auth_v2.py](file://app/core/auth_v2.py#L1-L519)
- [config.py](file://app/core/config.py#L1-L367)

## Core Components
- ValidationRule model: Central entity supporting both global templates and tenant-specific rules, with inheritance tracking, versioning, and hierarchical scoping.
- GlobalRuleTemplatesService: Manages creation, updates, archiving, and browsing of global templates by SaaS Admin.
- TemplateInheritanceService: Enables tenants to browse and inherit global templates as tenant-specific rules, with customization support.
- TenantRulesService: Manages tenant-specific rules lifecycle and selection for validation.
- ValidationRulesSyncService: Filters, aggregates, encrypts, and synchronizes rules to client devices with version control.
- TemplateManagerService: Legacy template manager for document templates (non-validation), distinct from validation rule templates.
- Authentication and Authorization: Enforces admin vs tenant access and tenant isolation.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L878)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)
- [auth_v2.py](file://app/core/auth_v2.py#L208-L386)

## Architecture Overview
The system implements a hierarchical validation architecture with five levels:
- Level 1: Universal (applies to all)
- Level 2: Practice Area
- Level 3: Specialization
- Level 4: Document Type
- Level 5: Jurisdiction

Templates are global rule blueprints managed by SaaS Admin and inherited by tenants. Inheritance creates tenant-scoped rules while preserving template lineage and versioning.

```mermaid
classDiagram
class ValidationRule {
+UUID id
+UUID tenant_id
+bool is_template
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
+datetime created_at
+datetime updated_at
+datetime archived_at
}
class GlobalRuleTemplatesService {
+list_templates(...)
+get_template(UUID)
+create_template(dict, UUID)
+update_template(UUID, dict)
+archive_template(UUID)
+get_template_library(...)
}
class TemplateInheritanceService {
+browse_templates(...)
+get_template_detail(UUID)
+inherit_template(UUID, bool, dict?, UUID?)
}
class TenantRulesService {
+list_rules(...)
+get_rule(UUID)
+create_rule(dict, UUID)
+update_rule(UUID, dict)
+archive_rule(UUID)
+list_rules_by_document_type(str, ...)
}
class ValidationRulesSyncService {
+get_validation_rules(...)
+get_rule_by_id(UUID)
+get_rules_by_ids(UUID[])
+check_for_updates(UUID, int, ...)
}
ValidationRule <.. GlobalRuleTemplatesService : "manages"
ValidationRule <.. TemplateInheritanceService : "inherits from"
ValidationRule <.. TenantRulesService : "tenant rules"
ValidationRule <.. ValidationRulesSyncService : "syncs"
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L878)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)

## Detailed Component Analysis

### Template Data Structures and Schema
- ValidationRule supports dual roles:
  - Global templates: is_template=true, tenant_id=null
  - Tenant rules: is_template=false, tenant_id=UUID
- Inheritance fields:
  - inherited_from_template_id links tenant rules to their originating template
  - is_customized indicates post-inheritance modifications
  - template_version captures template version at time of inheritance
- Hierarchical scoping:
  - validator_level defines the hierarchy (1–5)
  - Fields like practice_area, specialization, document_type, and jurisdiction_* refine applicability
- Constraints ensure data integrity:
  - validator_level between 1 and 5
  - severity restricted to error/warning/info
  - Template/business logic constraints enforce correct is_template/tenant_id combinations

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L156-L174)

### Template Inheritance Hierarchy and Resolution
- Global templates are browsable and inheritable by tenants.
- Inheritance creates a tenant-scoped rule with:
  - tenant_id set to the inheriting tenant
  - inherited_from_template_id linking to the original template
  - template_version captured
  - is_customized false initially
- Resolution order:
  - Universal (Level 1) rules are always included
  - Practice Area (Level 2), Specialization (Level 3), Document Type (Level 4), and Jurisdiction (Level 5) rules are included based on filters
  - Duplicate rules across levels are de-duplicated by ID

```mermaid
sequenceDiagram
participant Tenant as "Tenant App"
participant API as "Template Inheritance API"
participant Svc as "TemplateInheritanceService"
participant DB as "ValidationRule"
Tenant->>API : "POST /tenant/rule-templates/{id}/inherit"
API->>Svc : "inherit_template(template_id, customize, customizations)"
Svc->>DB : "Query template (is_template=true, tenant_id=null)"
DB-->>Svc : "Template record"
Svc->>DB : "Check existing inheritance (tenant_id, inherited_from_template_id)"
Svc->>DB : "Insert tenant rule (scoped, inherited fields, version)"
DB-->>Svc : "New rule"
Svc-->>API : "Rule"
API-->>Tenant : "{rule_id, template_id, inherited_at, is_customized}"
```

**Diagram sources**
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L745)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L1-L211)

### Applying Global Templates to Tenant-Specific Rules
- SaaS Admin manages global templates via dedicated endpoints and services.
- Tenants browse and inherit templates; each inheritance yields a tenant rule with optional customizations.
- Customization tracking:
  - Updating validator_config on an inherited rule sets is_customized=true
  - Customizable fields include rule_name, validator_config, and messages

```mermaid
flowchart TD
Start(["Admin Creates Template"]) --> Publish["Template Stored as Global Rule"]
Publish --> TenantBrowse["Tenant Browses Templates"]
TenantBrowse --> Choose{"Select Template?"}
Choose --> |Yes| Inherit["Inherit as Tenant Rule"]
Choose --> |No| End
Inherit --> Scope["Set tenant_id<br/>Set inherited_from_template_id<br/>Capture template_version"]
Scope --> Customize{"Customize?"}
Customize --> |Yes| Apply["Apply customizations<br/>Mark is_customized=true"]
Customize --> |No| Keep["Use template defaults"]
Apply --> End(["Tenant Rule Ready"])
Keep --> End
```

**Diagram sources**
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L165-L183)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L433-L477)

**Section sources**
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L148-L245)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L240)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L433-L477)

### Template Resolution and Rule Extraction
- ValidationRulesSyncService builds rule sets by level:
  - Always include Level 1 universal rules
  - Optionally include Level 2–5 rules filtered by practice area, specialization, document type, and jurisdiction
  - Deduplicate by rule ID
- Version control:
  - Current version is the maximum version among selected rules
  - Incremental checks compare client’s current version against server-side versions
- Encryption:
  - Rules payload is encrypted before being sent to clients

```mermaid
flowchart TD
QStart(["Build Query"]) --> U["Include Level 1 Universal"]
U --> P["Filter by Practice Area (Level 2)"]
P --> S["Filter by Specialization (Level 3)"]
S --> DT["Filter by Document Type (Level 4)"]
DT --> J["Filter by Jurisdiction (Level 5)"]
J --> Dedup["De-duplicate by ID"]
Dedup --> Version["Compute current_version"]
Version --> Encrypt["Encrypt rules payload"]
Encrypt --> Log["Log sync operation"]
Log --> QEnd(["Return filtered, encrypted rules"])
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L74-L201)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L293)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L293)

### Template Loading, Caching, and Validation Rule Compilation
- Template loading:
  - Global templates are loaded via GlobalRuleTemplatesService and filtered by SaaS Admin endpoints.
  - Tenant rules are loaded via TenantRulesService and filtered by tenant context.
- Caching:
  - No explicit in-memory cache is present in the reviewed code; synchronization relies on database queries and encryption.
- Validation rule compilation:
  - Client receives encrypted rule bundles and decrypts locally.
  - The validation engine executes compiled rules against document text.

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L28-L300)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L162-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)

### Template Configuration Schema and Inheritance Patterns
- Template configuration fields:
  - Metadata: template_name, template_description
  - Rule identity: rule_name
  - Hierarchy: validator_level, validator_name, validator_type
  - Scoping: practice_area, specialization, document_type, jurisdiction_*
  - Messages: error_message, warning_message, info_message
  - Severity: error/warning/info
  - Status: is_active, is_required, is_enabled_for_validation
  - Versioning: version
- Inheritance patterns:
  - One-to-many: a template can spawn many tenant rules
  - Many-to-one: a tenant rule can inherit from one template
  - Customization: tenant rules can diverge from templates post-inheritance

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L146-L342)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)

### Conflict Resolution Strategies
- Versioning:
  - Templates increment version on updates; inherited tenant rules retain template_version at time of inheritance.
  - To align with template updates, tenants must re-inherit the template.
- Incremental updates:
  - Clients check current version and receive updated rules if available.
- Tenant isolation:
  - Tenants cannot modify global templates; they can only customize their inherited rules.

**Section sources**
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L192-L196)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L293)

### Template Versioning, Updates, and Backward Compatibility
- Version increments occur on template updates; tenant rules keep template_version for auditability.
- Backward compatibility:
  - Existing tenant rules remain unaffected by template changes.
  - New behavior is introduced via new templates or re-inheritance.
- Update mechanisms:
  - Full sync returns current_version for clients.
  - Incremental checks detect newer versions and deliver updates.

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L172-L217)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L138-L146)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L258-L293)

### Relationship Between Templates and Hierarchical Validation System
- Templates define validator_level and scoping fields; tenant rules inherit these characteristics.
- Rule selection:
  - Universal rules are always included.
  - Higher-level rules are included when filters match practice area, jurisdiction, etc.
- Severity and messages:
  - Templates define severity and messages; tenants can override messages per rule.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L176-L266)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L752-L878)

### Concrete Example: Global Template to Tenant Rule
- A SaaS Admin creates a global template for “Demand Letter” with Level 4 document_type “demand_letter”.
- A tenant browses available templates and selects the template.
- The tenant inherits the template; the system creates a tenant rule with:
  - tenant_id set to the tenant
  - inherited_from_template_id pointing to the global template
  - template_version recorded
  - is_customized false
- The tenant can later customize the rule (e.g., adjust validator_config) and mark is_customized true.

**Section sources**
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L165-L183)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)

## Dependency Analysis
The system exhibits clear separation of concerns:
- Models define entities and constraints.
- Services encapsulate business logic and enforce tenant isolation.
- APIs handle authentication and expose domain operations.
- Configuration drives encryption keys and runtime behavior.

```mermaid
graph LR
AUTH["auth_v2.py"] --> ART["admin_rule_templates.py"]
AUTH --> AT["admin_templates.py"]
AUTH --> TI["template_inheritance.py"]
AUTH --> TR["tenant_rules.py"]
ART --> GRT["GlobalRuleTemplatesService (rules_service_v2.py)"]
AT --> GRT
TI --> TIS["TemplateInheritanceService (rules_service_v2.py)"]
TR --> TRS["TenantRulesService (rules_service_v2.py)"]
GRT --> VR["ValidationRule (validation_rule_v2.py)"]
TIS --> VR
TRS --> VR
VRS["ValidationRulesSyncService (validation_rules_sync.py)"] --> VR
CFG["config.py"] --> VRS
CFG --> AUTH
```

**Diagram sources**
- [auth_v2.py](file://app/core/auth_v2.py#L208-L386)
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L1-L300)
- [admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L1-L455)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L1-L211)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L1-L302)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L878)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [config.py](file://app/core/config.py#L1-L367)

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L208-L386)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L878)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)

## Performance Considerations
- Query optimization:
  - Use appropriate filters (practice_area, document_type, jurisdiction_state) to minimize result sets.
  - Leverage indexes on tenant_id, is_template, validator_level, and scoping fields.
- Deduplication:
  - De-duplicate rules across levels to avoid redundant processing.
- Encryption overhead:
  - Encryption occurs server-side before sending to clients; consider batching and compression if needed.
- Concurrency:
  - Template inheritance prevents duplicate inheritance attempts via uniqueness checks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Authentication and authorization:
  - Ensure correct API key access level (admin vs tenant) and that tenant keys include tenant_id.
- Inheritance conflicts:
  - If inheriting fails with a conflict, confirm the template is not already inherited by the tenant.
- Rule selection:
  - Verify is_enabled_for_validation and is_active flags on tenant rules.
- Version mismatches:
  - If clients report outdated rules, use incremental update checks to fetch newer versions.
- Debugging:
  - Enable request logging and review logs for detailed error traces.

**Section sources**
- [auth_v2.py](file://app/core/auth_v2.py#L208-L386)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L698-L714)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L258-L293)

## Conclusion
The template management system provides a robust, hierarchical validation framework. Global templates serve as reusable blueprints, inherited by tenants to form tenant-specific rules with customization and version tracking. The system enforces tenant isolation, supports incremental updates, and synchronizes encrypted rule sets to client applications. Clear separation of concerns across models, services, and APIs ensures maintainability and scalability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: API Endpoint Summary
- Admin Rule Templates:
  - List, get, create, update, archive, and browse template library
- Admin Templates:
  - Stats, list, create, update, delete, get template with inheritance count
- Template Inheritance:
  - Browse templates, get template detail, inherit template (with customization)
- Tenant Rules:
  - List, get, create, update, archive, and list by document type

**Section sources**
- [admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L70-L284)
- [admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L22-L453)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L61-L195)
- [tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L69-L286)