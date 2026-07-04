# Validation Engine

<cite>
**Referenced Files in This Document**
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [template.py](file://app/models/template.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [template_manager.py](file://app/services/template_manager.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [test_server_validation_endpoints.py](file://tests/test_server_validation_endpoints.py)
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
This document explains the TrueVow DRAFT™ Service Validation Engine, focusing on the multi-level hierarchical validation system and the rule processing architecture. It covers how validation rules are selected, filtered, executed, and reported, and how the engine integrates with the template system, database models, and client-side integrations. The engine supports a five-level hierarchy:
- Level 1: Universal
- Level 2: Practice Area
- Level 3: Specialization
- Level 4: Document Type
- Level 5: Jurisdiction

It also documents configuration options, rule execution parameters, return value formats, and practical examples derived from the codebase.

## Project Structure
The validation engine spans backend services, APIs, models, and client-side implementations:
- Backend services orchestrate rule selection and validation execution.
- Database models define rule metadata, hierarchy, and template relationships.
- APIs expose server-side validation and rule synchronization endpoints.
- Client-side engines implement zero-knowledge validation across browser extension, desktop app, and Word add-in.

```mermaid
graph TB
subgraph "Backend"
API1["Validation API<br/>app/api/v1/endpoints/validation.py"]
API2["Rules Sync API<br/>app/api/v1/endpoints/validation_rules.py"]
SVC1["Validation Engine<br/>app/services/validation_engine.py"]
SVC2["Rules Sync Service<br/>app/services/validation_rules_sync.py"]
SVC3["Rules Service v2<br/>app/services/rules_service_v2.py"]
SVC4["Template Manager<br/>app/services/template_manager.py"]
MODEL1["ValidationRule Model<br/>app/models/validation_rule_v2.py"]
MODEL2["Template Model<br/>app/models/template.py"]
end
subgraph "Clients"
EXT["Browser Extension<br/>client/browser_extension/validation_engine.js"]
DESK["Desktop App<br/>client/desktop_app/validation_engine.js"]
WORD["Word Add-in<br/>client/word_addin/validation_engine.js"]
end
API1 --> SVC1
API2 --> SVC2
SVC2 --> MODEL1
SVC3 --> MODEL1
SVC4 --> MODEL2
API1 --> SVC2
API2 --> SVC3
EXT --> API2
DESK --> API2
WORD --> API2
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [template.py](file://app/models/template.py#L18-L146)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L22-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L17-L145)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L202)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [template.py](file://app/models/template.py#L18-L146)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js#L1-L301)

## Core Components
- Validation Engine: Executes rule checks against document text and aggregates results.
- ValidationRule Model: Defines rule metadata, hierarchy levels, configuration, and severity.
- Template Model: Links templates to validation rules and manages merge fields.
- Validation Rules Sync Service: Filters and encrypts rules for client-side execution.
- Rules Service v2: Manages global templates, tenant rules, inheritance, and selection.
- Template Manager: Manages template lifecycle and usage statistics.
- Client Engines: Decrypt rules and apply the same hierarchical filtering and validation logic.

Key execution flow:
- Server-side endpoints receive document text and tenant context, fetch applicable rules via the sync service, and delegate to the validation engine.
- Client-side engines decrypt rules, filter by context, and run validators locally.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [template.py](file://app/models/template.py#L18-L146)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

## Architecture Overview
The validation engine follows a zero-knowledge architecture:
- Rules are synced to clients and decrypted locally.
- Document content remains on the client; only metadata is logged.
- Hierarchical rule selection ensures only relevant rules are applied.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant RulesAPI as "Rules Sync API"
participant SyncSvc as "Rules Sync Service"
participant DB as "Database"
participant ValAPI as "Validation API"
participant Engine as "Validation Engine"
Client->>RulesAPI : POST /validation-rules/sync (context filters)
RulesAPI->>SyncSvc : get_validation_rules(...)
SyncSvc->>DB : Query ValidationRule (filters + hierarchy)
DB-->>SyncSvc : Rules[]
SyncSvc-->>RulesAPI : {validation_rules, encrypted_rules}
RulesAPI-->>Client : Encrypted rules
Client->>Client : Decrypt rules (locally)
Client->>ValAPI : POST /validation/validate (document_text, context)
ValAPI->>SyncSvc : get_validation_rules(...) (optional reuse)
ValAPI->>Engine : validate_document(document_text, rules)
Engine-->>ValAPI : {validation_passed, counts, results}
ValAPI-->>Client : ValidationResponse
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)

## Detailed Component Analysis

### Validation Engine
The engine accepts document text and a list of rules, then executes rule checks and aggregates results.

Processing logic:
- Preprocess document text (lowercase, split lines).
- Iterate rules and dispatch to specific checkers based on rule_type.
- Aggregate violations by severity (error, warning, info).
- Compute timing and counts.

Rule types supported:
- required_field: Validates presence and pattern matching for named fields.
- content_check: Subtypes include section_exists, content_exists, contains_keywords, contains_phrase.
- format_check: e.g., header_exists.
- citation_check: Validates presence of a required citation string.
- length_check: Enforces min/max word/character counts.

Return value format:
- validation_passed: boolean
- errors/warnings/info: lists of violation items
- counts: errors_count, warnings_count, info_count, total_rules_checked
- validation_duration_ms: integer

```mermaid
flowchart TD
Start(["validate_document"]) --> Pre["Preprocess text<br/>lowercase, lines"]
Pre --> Loop["For each rule"]
Loop --> Dispatch{"rule_type?"}
Dispatch --> RF["required_field"]
Dispatch --> CT["content_check"]
Dispatch --> FT["format_check"]
Dispatch --> CIT["citation_check"]
Dispatch --> LEN["length_check"]
RF --> Violation{"violation?"}
CT --> Violation
FT --> Violation
CIT --> Violation
LEN --> Violation
Violation --> |No| Next["Next rule"]
Violation --> |Yes| Categorize["Categorize by severity"]
Categorize --> Next
Next --> EndTime["Compute duration"]
EndTime --> Return["Return aggregated results"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

### Rule Processing Architecture
Rule selection and filtering:
- The sync service builds a query that includes:
  - Level 1 (Universal) rules if requested.
  - Level 2 (Practice Area) rules if practice_area is provided.
  - Level 3 (Specialization) rules if both practice_area and specialization are provided.
  - Level 4 (Document Type) rules if document_type is provided.
  - Level 5 (Jurisdiction) rules filtered by state and optionally county.
- Duplicate rules are removed by ID, then converted to dictionaries and encrypted before being returned to clients.

```mermaid
flowchart TD
QStart["Start query<br/>active + not archived"] --> L1{"include_universal?"}
L1 --> |Yes| U["Add Level 1 rules"]
L1 --> |No| SkipU["Skip Level 1"]
U --> PAFilt{"practice_area?"}
SkipU --> PAFilt
PAFilt --> |Yes| PA["Add Level 2 by practice_area"]
PAFilt --> |No| SFilt{"specialization?"}
PA --> SFilt
SFilt --> |Yes| SP["Add Level 3 by practice_area + specialization"]
SFilt --> |No| DTFilt{"document_type?"}
SP --> DTFilt
DTFilt --> |Yes| DT["Add Level 4 by document_type"]
DTFilt --> |No| JFilt{"jurisdiction_state?"}
DT --> JFilt
JFilt --> |Yes| J["Add Level 5 by jurisdiction_state (+county if provided)"]
JFilt --> |No| Dedup["Remove duplicates by ID"]
J --> Dedup
Dedup --> ToDict["Convert to dicts"]
ToDict --> Encrypt["Encrypt rules"]
Encrypt --> Return["Return response"]
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)

### Validation Results Generation and Error Reporting
Results include:
- Aggregated counts per severity.
- Per-violation details with rule metadata and contextual information.
- Execution timing for performance monitoring.

Error reporting:
- Unknown rule types are logged as warnings.
- Exceptions during individual rule checks are caught and logged, allowing validation to continue.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L73-L76)

### Template Management and Relationship to Validation
Templates link to validation rules and contain merge fields. The template manager supports:
- Creating, listing, updating, archiving templates.
- Filtering by practice area, specialization, document type, jurisdiction.
- Tracking usage statistics and enforcing access controls.

Templates can reference validation rule IDs, enabling rule association at template creation.

**Section sources**
- [template.py](file://app/models/template.py#L18-L146)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)

### Rule Inheritance System
The rules service v2 supports:
- Global rule templates (SaaS Admin) with is_template = TRUE and tenant_id = NULL.
- Tenant-specific rules (Law Firms) with is_template = FALSE and tenant_id = UUID.
- Template inheritance: tenants can inherit global templates as tenant rules, optionally customizing them.
- Rule selection for validation: tenants choose which rules to validate against.

```mermaid
classDiagram
class ValidationRule {
+uuid id
+uuid tenant_id
+bool is_template
+int validator_level
+string validator_name
+string validator_type
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+dict validator_config
+string error_message
+string warning_message
+string info_message
+string severity
+bool is_active
+bool is_enabled_for_validation
+int version
+uuid inherited_from_template_id
+bool is_customized
+int template_version
}
class GlobalRuleTemplatesService {
+list_templates(...)
+get_template(...)
+create_template(...)
+update_template(...)
+archive_template(...)
+get_template_library(...)
}
class TenantRulesService {
+list_rules(...)
+get_rule(...)
+create_rule(...)
+update_rule(...)
+archive_rule(...)
+list_rules_by_document_type(...)
}
class TemplateInheritanceService {
+browse_templates(...)
+get_template_detail(...)
+inherit_template(...)
}
ValidationRule <|-- GlobalRuleTemplatesService
ValidationRule <|-- TenantRulesService
ValidationRule <|-- TemplateInheritanceService
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L746)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L746)

### Client-Side Integration (Zero-Knowledge)
Client engines implement the same hierarchical filtering and validator routing as the backend:
- Decrypt rules locally.
- Filter rules by context (level 1–5).
- Route to specific validators by validator_name.
- Aggregate results and log metadata-only analytics events.

```mermaid
sequenceDiagram
participant Ext as "Client Engine"
participant Dec as "Decrypt Rules"
participant Filter as "Filter by Context"
participant Run as "Run Validators"
participant Log as "Log Analytics"
Ext->>Dec : encryptedRules
Dec-->>Ext : rules[]
Ext->>Filter : rules[], context
Filter-->>Ext : applicableRules[]
loop for each rule
Ext->>Run : validateRule(document, rule)
Run-->>Ext : {passed, reason, severity?}
end
Ext->>Log : metadata-only event
Ext-->>Ext : results {passed, failed, warnings, counts, time}
```

**Diagram sources**
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js#L1-L301)

## Dependency Analysis
The validation engine depends on:
- Rule models for metadata and configuration.
- Services for rule selection and encryption.
- APIs for server-side orchestration and client sync.
- Client engines for zero-knowledge execution.

```mermaid
graph TB
API["Validation API"] --> Engine["Validation Engine"]
API --> Sync["Rules Sync Service"]
Sync --> Model["ValidationRule Model"]
RulesSvc["Rules Service v2"] --> Model
TemplateMgr["Template Manager"] --> TemplateModel["Template Model"]
ClientExt["Client Engine (Extension)"] --> API
ClientDesk["Client Engine (Desktop)"] --> API
ClientWord["Client Engine (Word)"] --> API
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)
- [template.py](file://app/models/template.py#L18-L146)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [template_manager.py](file://app/services/template_manager.py#L19-L323)
- [template.py](file://app/models/template.py#L18-L146)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (Word Add-in)](file://client/word_addin/validation_engine.js#L1-L301)

## Performance Considerations
- Client-side execution: Decrypting and validating rules locally minimizes server load and aligns with zero-knowledge principles.
- Rule deduplication: Removing duplicate rule IDs reduces redundant checks.
- Early exit: Validation continues even if a single rule fails; exceptions are logged and suppressed to avoid partial failures.
- Batch validation: The server-side batch endpoint validates multiple documents sequentially and reports aggregate metrics.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No rules returned: When no matching rules are found, validation returns passing results with zero counts. Confirm filters (practice_area, document_type, jurisdiction_state) and that rules are active and enabled.
- Unknown rule type: The engine logs a warning and skips the rule; verify rule_type values.
- Rule decryption failures: Client-side decryption must succeed before validation; ensure the encryption key and algorithm match the server’s encryption scheme.
- Empty document or missing text: Server-side endpoints return explicit errors when text extraction fails; confirm file parsing and content extraction.

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L115-L118)
- [validation.py](file://app/api/v1/endpoints/validation.py#L214-L218)
- [validation_engine.py](file://app/services/validation_engine.py#L112-L113)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L23-L33)

## Conclusion
The TrueVow DRAFT™ Validation Engine implements a robust, hierarchical, and zero-knowledge validation system. It leverages a multi-level rule hierarchy, efficient client-side execution, and comprehensive result reporting. The architecture supports scalable customization via template inheritance and provides clear integration points for server-side and client-side implementations.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Options and Parameters
- Server-side validation endpoint parameters:
  - tenant_id, document_type, jurisdiction, practice_area, document_text.
- Rules sync endpoint parameters:
  - practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county, include_universal, client_type, client_version, device_id, session_id.
- Rule model fields impacting validation:
  - validator_level, validator_name, validator_type, practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county, validator_config, severity, is_enabled_for_validation, is_active.

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L29-L46)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L24-L50)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L176-L292)

### Return Value Formats
- ValidationResponse (server-side):
  - validation_passed, errors_count, warnings_count, info_count, total_rules_checked, validation_duration_ms, errors, warnings, info.
- BatchValidationResponse (server-side):
  - total_documents, passed_count, failed_count, total_validation_duration_ms, results (per-document), summary (aggregate).
- Client-side results:
  - passed, failed, warnings, total_checked, execution_time_ms.

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L49-L60)
- [validation.py](file://app/api/v1/endpoints/validation.py#L415-L423)

### Concrete Examples from the Codebase
- Required field validation with pattern matching:
  - Demonstrates rule_type "required_field" and severity "error".
- Rule matching behavior:
  - Presence of a required field passes validation; absence triggers an error.
- Empty document handling:
  - With no rules, validation returns passing results.

**Section sources**
- [test_server_validation_endpoints.py](file://tests/test_server_validation_endpoints.py#L232-L257)
- [test_server_validation_endpoints.py](file://tests/test_server_validation_endpoints.py#L260-L264)

### Database Schema References
- ValidationRule fields relevant to validation:
  - validator_level, validator_name, validator_type, validator_config, severity, is_enabled_for_validation, is_active, version, inherited_from_template_id, is_customized, template_version.
- Template fields linking to validation:
  - validation_rule_ids array field.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L70-L112)
- [template.py](file://app/models/template.py#L70-L74)