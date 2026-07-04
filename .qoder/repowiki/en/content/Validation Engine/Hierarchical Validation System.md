# Hierarchical Validation System

<cite>
**Referenced Files in This Document**
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [template_manager.py](file://app/services/template_manager.py)
- [template.py](file://app/models/template.py)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js)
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
This document explains the hierarchical validation system of the TrueVow DRAFT™ Service. It covers the five-tier validation hierarchy (universal, practice area, specialization, document type, and jurisdiction-specific), how the validation engine processes rules in strict order, and how rule precedence and inheritance operate. It also documents configuration options, performance characteristics, and the relationship between the template system and validation rules.

## Project Structure
The validation system spans backend services, models, APIs, and client-side engines:
- Backend validation pipeline and rule model
- Rule synchronization and selection services
- API endpoints for server-side and client-side validation
- Client-side validation engines for browser extension, desktop app, and Word add-in
- Template system linking templates to validation rules

```mermaid
graph TB
subgraph "Backend"
API["Validation API Endpoints"]
Sync["Validation Rules Sync Service"]
RulesSvc["Rules Services v2"]
Model["ValidationRule Model"]
Engine["Validation Engine"]
end
subgraph "Client"
Ext["Browser Extension Engine"]
Desk["Desktop App Engine"]
AddIn["Word Add-in Engine"]
end
subgraph "Templates"
TmplMgr["Template Manager"]
TmplModel["Template Model"]
end
API --> Sync
API --> Engine
Sync --> Model
RulesSvc --> Model
Ext --> Sync
Desk --> Sync
AddIn --> Sync
TmplMgr --> TmplModel
TmplModel --> Model
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L878)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [template_manager.py](file://app/services/template_manager.py#L38-L101)
- [template.py](file://app/models/template.py#L70-L73)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L878)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [template_manager.py](file://app/services/template_manager.py#L38-L101)
- [template.py](file://app/models/template.py#L70-L73)

## Core Components
- ValidationRule model defines the five-level hierarchy, rule metadata, and status flags.
- ValidationRulesSyncService builds the rule set for a given context, applying universal inclusion and deduplication.
- RuleSelectionService exposes available and recommended rules for tenant selection.
- ValidationEngine executes rule checks against document text.
- Client-side engines decrypt and filter rules, then validate locally.

Key implementation highlights:
- Five-level hierarchy: Level 1 (Universal), Level 2 (Practice Area), Level 3 (Specialization), Level 4 (Document Type), Level 5 (Jurisdiction).
- Rule filtering and deduplication ensure each rule appears only once in a given validation run.
- Zero-knowledge: Rules are synced encrypted; validation occurs client-side.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L176-L231)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L134)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L878)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L89-L129)

## Architecture Overview
The system supports two validation modes:
- Zero-knowledge client-side validation: Rules are synced encrypted and validated locally.
- Server-side validation: Rules are fetched from the server and validated on the backend.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation API"
participant Sync as "Rules Sync Service"
participant DB as "Database"
participant Engine as "Validation Engine"
Client->>API : Request validation (tenant_id, document_type, jurisdiction, practice_area)
API->>Sync : get_validation_rules(...)
Sync->>DB : Query rules by hierarchy filters
DB-->>Sync : Rules list
Sync-->>API : Encrypted rules + metadata
API-->>Client : Encrypted rules payload
Client->>Client : Decrypt rules locally
Client->>Engine : validate_document(text, rules)
Engine-->>Client : Validation results
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)

## Detailed Component Analysis

### Five-Level Hierarchical Validation
The system enforces a strict hierarchy:
- Level 1: Universal (ABA Model Rules) — always included when enabled.
- Level 2: Practice Area (e.g., Personal Injury, Corporate Law).
- Level 3: Specialization (e.g., Family Law, Estate Planning).
- Level 4: Document Type (e.g., Demand Letters, Contracts).
- Level 5: Jurisdiction (State, County, Court).

Processing order:
- Universal rules are collected first.
- Practice area rules are added if provided.
- Specialization rules are added if both practice area and specialization are provided.
- Document type rules are added if provided.
- Jurisdiction rules are added if state is provided (county optional).
- Duplicate rules are removed by ID.

Rule precedence:
- Higher-level rules override lower-level rules by ID. Since duplicates are removed by ID, the last occurrence (highest level) takes effect.

```mermaid
flowchart TD
Start(["Start"]) --> U["Include Universal (Level 1)"]
U --> P["Add Practice Area (Level 2) if provided"]
P --> S["Add Specialization (Level 3) if provided"]
S --> DT["Add Document Type (Level 4) if provided"]
DT --> J["Add Jurisdiction (Level 5) if state provided"]
J --> Dedup["Remove duplicates by rule ID"]
Dedup --> End(["Return unique ordered rules"])
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L83-L134)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L176-L231)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L83-L134)

### Validation Pipeline and Rule Filtering
- Server-side validation:
  - API endpoint gathers context (tenant, document type, jurisdiction, practice area).
  - Rules are retrieved via ValidationRulesSyncService and converted to engine format.
  - ValidationEngine evaluates each rule and aggregates results.

- Client-side validation:
  - Client requests encrypted rules from the server.
  - Client decrypts rules locally, filters by context, and validates.

```mermaid
sequenceDiagram
participant API as "Validation API"
participant Sync as "Rules Sync Service"
participant DB as "Database"
participant Client as "Client Engine"
participant Engine as "Validation Engine"
API->>Sync : get_validation_rules(tenant, filters)
Sync->>DB : Query by hierarchy filters
DB-->>Sync : Rules
Sync-->>API : Encrypted rules payload
API-->>Client : Encrypted rules
Client->>Client : Decrypt + filter by context
Client->>Engine : validate_document(text, filtered_rules)
Engine-->>Client : Results
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

### Rule Selection and Inheritance
- Global templates (SaaS Admin) are inherited by tenants as tenant-specific rules.
- TemplateInheritanceService allows browsing templates and inheriting them with optional customization.
- RuleSelectionService lists available and recommended rules for validation selection.
- get_enabled_rules_for_validation returns only enabled rules for actual validation runs.

```mermaid
classDiagram
class ValidationRule {
+int validator_level
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+bool is_enabled_for_validation
+bool is_active
}
class GlobalRuleTemplatesService {
+list_templates(...)
+create_template(...)
+update_template(...)
+archive_template(...)
}
class TemplateInheritanceService {
+browse_templates(...)
+inherit_template(...)
+get_template_detail(...)
}
class RuleSelectionService {
+select_rules_for_validation(...)
+get_enabled_rules_for_validation(...)
}
ValidationRule <.. GlobalRuleTemplatesService : "manages"
ValidationRule <.. TemplateInheritanceService : "inherits"
ValidationRule <.. RuleSelectionService : "selected"
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L354)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L745)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L878)

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L745)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L878)

### Template System and Validation Rules
- Templates can link to validation rules via validation_rule_ids.
- TemplateManagerService manages templates and their metadata.
- Templates are attorney’s work product; content is ephemeral and not stored.

```mermaid
classDiagram
class Template {
+string template_name
+string document_type
+string practice_area
+string jurisdiction_state
+list validation_rule_ids
+bool is_public
}
class TemplateManagerService {
+create_template(...)
+list_templates(...)
+update_template(...)
+archive_template(...)
}
Template <.. TemplateManagerService : "manages"
```

**Diagram sources**
- [template.py](file://app/models/template.py#L18-L146)
- [template_manager.py](file://app/services/template_manager.py#L38-L101)

**Section sources**
- [template.py](file://app/models/template.py#L70-L73)
- [template_manager.py](file://app/services/template_manager.py#L38-L101)

### Concrete Validation Examples
Below are example scenarios showing how a legal document would be validated through each tier. These examples illustrate rule selection and precedence without quoting specific rule bodies.

- Scenario A: Personal Injury Demand Letter in Arizona
  - Universal: Required fields and signature blocks.
  - Practice Area: Personal Injury-specific mandatory disclosures.
  - Specialization: Car Accident additional citations.
  - Document Type: Demand Letter formatting and content checks.
  - Jurisdiction: Arizona-specific pleading requirements and court information.

- Scenario B: Corporate Contract in Texas (Estate Planning specialization)
  - Universal: Date formats and party naming conventions.
  - Practice Area: Corporate Law document structure.
  - Specialization: Estate Planning required recitals and disclaimers.
  - Document Type: Contract clause formatting and numbering.
  - Jurisdiction: Texas state-specific statutory references.

- Scenario C: Family Law Petition in Florida (County-level)
  - Universal: Statute of limitations notice.
  - Practice Area: Family Law mandatory language.
  - Specialization: Domestic Violence protective order clauses.
  - Document Type: Petition layout and caption.
  - Jurisdiction: Florida state and county-specific court information.

Precedence behavior:
- If a rule appears in multiple levels, the higher-level rule overrides the lower-level rule by ID. Since duplicates are removed by ID, the last occurrence (highest level) applies.

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L83-L134)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L176-L231)

### Configuration Options
- Enabling/disabling validation tiers:
  - include_universal flag controls whether Level 1 universal rules are included.
  - Rule-level flags: is_enabled_for_validation determines if a rule participates in validation.
  - is_active and archived_at control visibility and lifecycle.

- Rule inheritance:
  - Inheritance preserves validator_level, validator_name/type, and classification fields.
  - Customization marks rules as is_customized when modified post-inheritance.

- Client-side configuration:
  - Client engines filter rules by context (practice_area, specialization, document_type, jurisdiction_state).
  - Decryption and validation occur locally to maintain zero-knowledge.

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L31-L32)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L45-L50)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L89-L129)

## Dependency Analysis
The validation system exhibits clear separation of concerns:
- API endpoints depend on ValidationRulesSyncService and ValidationEngine.
- ValidationRulesSyncService depends on ValidationRule model and encryption utilities.
- Rule services encapsulate template inheritance and selection logic.
- Client engines depend on encrypted rule payloads and local decryption.

```mermaid
graph TB
API["validation.py"] --> Sync["validation_rules_sync.py"]
API --> Engine["validation_engine.py"]
Sync --> Model["validation_rule_v2.py"]
RulesSvc["rules_service_v2.py"] --> Model
Ext["client/*/validation_engine.js"] --> Sync
Desk["client/*/validation_engine.js"] --> Sync
AddIn["client/*/validation_engine.js"] --> Sync
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

## Performance Considerations
- Multi-level filtering and deduplication:
  - Queries collect rules per level and remove duplicates by ID, minimizing redundant validations.
- Client-side execution:
  - Zero-knowledge client-side validation reduces server load and latency.
- Batch validation:
  - Server-side batch endpoint processes multiple documents sequentially with aggregated timing.
- Encryption overhead:
  - Encrypted rule payloads increase transfer size; clients decrypt locally to avoid exposing document content.

Recommendations:
- Prefer client-side validation for latency-sensitive workflows.
- Use include_universal judiciously to balance completeness vs. payload size.
- Monitor validation_duration_ms in results to identify heavy validators.

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L132-L134)
- [validation.py](file://app/api/v1/endpoints/validation.py#L425-L594)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L59-L82)

## Troubleshooting Guide
Common issues and resolutions:
- No rules returned:
  - Ensure tenant_id is a valid UUID or handle gracefully; empty rules result in passing validation.
  - Verify filters (practice_area, document_type, jurisdiction_state) align with rule definitions.

- Validation conflicts across levels:
  - Confirm deduplication removes duplicates by ID; higher-level rules override lower-level ones by definition.

- Client-side decryption failures:
  - Validate encryption key and algorithm consistency between server and client.

- Missing jurisdiction-specific rules:
  - Confirm jurisdiction_state and optional jurisdiction_county filters are set correctly.

- Performance bottlenecks:
  - Review validation_duration_ms and optimize heavy validators (e.g., complex regex patterns).

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L88-L118)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L132-L134)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L23-L33)

## Conclusion
The TrueVow DRAFT™ Service implements a robust, five-level hierarchical validation system with strong rule precedence and zero-knowledge client-side processing. The model supports universal, practice-area, specialization, document-type, and jurisdiction-specific validators, with clear inheritance and selection mechanisms. By combining server-side orchestration with client-side execution, the system achieves scalability, privacy, and extensibility.

## Appendices

### Appendix A: API Endpoints Overview
- Server-side validation endpoints:
  - POST /api/v1/validation/validate
  - POST /api/v1/validation/validate-file
  - GET /api/v1/validation/rules
  - POST /api/v1/validation/validate-batch

- Rules synchronization endpoints:
  - POST /api/v1/validation-rules/sync
  - GET /api/v1/validation-rules/{rule_id}
  - POST /api/v1/validation-rules/check-updates
  - GET /api/v1/validation-rules/health

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L594)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L224)