# Rule Processing Engine

<cite>
**Referenced Files in This Document**
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [document_parser.py](file://app/services/document_parser.py)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js)
- [test_comprehensive_validation.py](file://tests/test_comprehensive_validation.py)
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
This document describes the rule processing engine responsible for validating legal documents against configurable compliance rules. It covers the core validation functions, rule evaluation pipeline, decision logic for each rule type, pattern matching and regular expression usage, content analysis techniques, rule configuration schema, parameter validation, error handling, performance optimization, caching strategies, memory management for large documents, debugging and logging, troubleshooting failed validations, and extensibility points for adding new rule types and custom validation logic.

## Project Structure
The rule processing engine spans server-side and client-side components:
- Server-side validation pipeline: API endpoints, rule synchronization, document parsing, and the core validation engine.
- Client-side validation pipeline: rule decryption, filtering by context, and rule-specific validators.
- Rule model and persistence: structured rule metadata, configuration, and status.

```mermaid
graph TB
subgraph "Server"
API["Validation API<br/>validation.py"]
Sync["Rules Sync API<br/>validation_rules.py"]
SyncSvc["ValidationRulesSyncService<br/>validation_rules_sync.py"]
Engine["Validation Engine<br/>validation_engine.py"]
Parser["Document Parser<br/>document_parser.py"]
DB["PostgreSQL Schema<br/>validation_rule_v2.py"]
end
subgraph "Clients"
Browser["Browser Extension<br/>validation_engine.js"]
Desktop["Desktop App<br/>validation_engine.js"]
Word["Word Add-in<br/>validation_engine.js"]
end
API --> Sync
API --> Engine
API --> Parser
Sync --> SyncSvc
SyncSvc --> DB
Engine --> DB
Browser --> DB
Desktop --> DB
Word --> DB
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [document_parser.py](file://app/services/document_parser.py#L15-L61)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [document_parser.py](file://app/services/document_parser.py#L15-L61)

## Core Components
- validate_document(): Top-level orchestrator that iterates rules, normalizes document text, splits into lines, and aggregates results.
- _check_rule(): Dispatches to specific rule checker based on rule_type.
- Individual rule checkers:
  - _check_required_field(): Pattern-based presence check for required fields.
  - _check_content(): Dispatcher for content-based checks (section_exists, content_exists, contains_keywords, contains_phrase).
  - _check_format(): Header existence check.
  - _check_citation(): Presence check for required citation text.
  - _check_length(): Word and character count bounds.
- Rule model: ValidationRule defines rule metadata, hierarchy levels, configuration, and status fields persisted in PostgreSQL.

Key implementation highlights:
- Early normalization: Lowercase document text and precomputed lowercase for repeated substring checks.
- Line-based analysis: Split into lines for format checks requiring positional context.
- Regex usage: Pattern matching with IGNORECASE and MULTILINE flags for flexible matching.
- Severity routing: Errors, warnings, and info are collected separately and counted.
- Robust error handling: Exceptions during rule evaluation are caught and logged, allowing validation to continue.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L114)
- [validation_engine.py](file://app/services/validation_engine.py#L116-L144)
- [validation_engine.py](file://app/services/validation_engine.py#L146-L264)
- [validation_engine.py](file://app/services/validation_engine.py#L266-L288)
- [validation_engine.py](file://app/services/validation_engine.py#L290-L307)
- [validation_engine.py](file://app/services/validation_engine.py#L309-L344)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

## Architecture Overview
The system supports two complementary architectures:
- Zero-knowledge client-side validation: Rules are synced to clients, decrypted locally, and validation runs entirely on-device.
- Server-side validation: Rules are fetched from the server, validation runs on the server, and results are returned.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant SyncAPI as "Rules Sync API<br/>validation_rules.py"
participant SyncSvc as "ValidationRulesSyncService<br/>validation_rules_sync.py"
participant DB as "PostgreSQL<br/>validation_rule_v2.py"
Client->>SyncAPI : POST /validation-rules/sync
SyncAPI->>SyncSvc : get_validation_rules(...)
SyncSvc->>DB : Query rules by level and filters
DB-->>SyncSvc : Rules rows
SyncSvc-->>SyncAPI : Encrypted rules payload
SyncAPI-->>Client : {encrypted_rules, filters_applied, ...}
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L139)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

```mermaid
sequenceDiagram
participant Client as "Client App"
participant Engine as "Client Validation Engine<br/>validation_engine.js"
participant Rules as "Decrypted Rules"
Client->>Engine : validateDocument(documentText, encryptedRules, context)
Engine->>Engine : decryptRules()
Engine->>Engine : filterRulesByContext()
loop For each applicable rule
Engine->>Engine : validateRule(documentText, rule)
Engine-->>Engine : {passed, reason, severity}
end
Engine-->>Client : aggregated results
```

**Diagram sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L281-L300)

## Detailed Component Analysis

### validate_document() and _check_rule()
- validate_document():
  - Normalizes document text to lowercase and splits into lines for downstream checks.
  - Iterates each rule, extracts id, name, type, severity, and config, then delegates to _check_rule().
  - Aggregates violations into errors, warnings, and info lists, and computes counts and duration.
- _check_rule():
  - Routes to specific checker based on rule_type: required_field, content_check, format_check, citation_check, length_check.
  - Unknown rule types are logged and skipped.

```mermaid
flowchart TD
Start(["validate_document Entry"]) --> Normalize["Normalize text to lowercase<br/>Split into lines"]
Normalize --> Iterate["Iterate rules"]
Iterate --> Dispatch["_check_rule(rule_type, rule_config)"]
Dispatch --> Checker{"Checker type?"}
Checker --> |required_field| RF["_check_required_field"]
Checker --> |content_check| CC["_check_content"]
Checker --> |format_check| FC["_check_format"]
Checker --> |citation_check| CIt["_check_citation"]
Checker --> |length_check| LC["_check_length"]
Checker --> |other| Warn["Log unknown type<br/>Skip rule"]
RF --> Violation{"Violation?"}
CC --> Violation
FC --> Violation
CIt --> Violation
LC --> Violation
Violation --> |Yes| Categorize["Categorize by severity<br/>errors/warnings/info"]
Violation --> |No| Next["Next rule"]
Categorize --> Next
Next --> Iterate
Iterate --> End(["Return aggregated results"])
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L114)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L114)

### Rule Type: _check_required_field
- Purpose: Enforce presence of required fields with optional pattern matching.
- Behavior:
  - If required is False, no enforcement.
  - If pattern is empty, checks if field_name appears in document (case-insensitive).
  - If pattern is provided, uses regex search with IGNORECASE and MULTILINE flags.
- Outputs: Violation with message and details including field_name, pattern, and found flag.

```mermaid
flowchart TD
StartRF(["_check_required_field Entry"]) --> CheckReq{"required == False?"}
CheckReq --> |Yes| PassRF["Return None (no violation)"]
CheckReq --> |No| HasPattern{"pattern empty?"}
HasPattern --> |Yes| SearchName["Search field_name in lowercase document"]
HasPattern --> |No| Regex["Regex search with IGNORECASE/MULTILINE"]
SearchName --> FoundName{"Found?"}
Regex --> FoundPat{"Found?"}
FoundName --> |Yes| PassRF
FoundName --> |No| ViolateRF["Return violation with details"]
FoundPat --> |Yes| PassRF
FoundPat --> |No| ViolateRF
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L116-L144)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L116-L144)

### Rule Type: _check_content and Subtypes
- Dispatcher: _check_content() routes to:
  - _check_section_exists(): Validates section presence via heading-like patterns and keyword presence.
  - _check_content_exists(): Verifies required_content substring presence.
  - _check_keywords(): Validates presence of keywords with require_all option.
  - _check_phrase(): Exact phrase presence check.
- Implementation details:
  - Section existence uses anchored regex patterns for heading-like lines and optional keyword checks.
  - Keyword and phrase checks leverage case-insensitive substring matching or regex depending on subtype.
  - Unknown content check types are logged and skipped.

```mermaid
flowchart TD
StartCC(["_check_content Entry"]) --> Type{"check_type"}
Type --> |section_exists| SE["_check_section_exists"]
Type --> |content_exists| CE["_check_content_exists"]
Type --> |contains_keywords| KW["_check_keywords"]
Type --> |contains_phrase| PH["_check_phrase"]
Type --> |other| WarnCC["Log unknown type<br/>Skip rule"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L146-L166)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L146-L166)
- [validation_engine.py](file://app/services/validation_engine.py#L168-L212)
- [validation_engine.py](file://app/services/validation_engine.py#L214-L227)
- [validation_engine.py](file://app/services/validation_engine.py#L229-L249)
- [validation_engine.py](file://app/services/validation_engine.py#L251-L264)

### Rule Type: _check_format
- Purpose: Structural format checks.
- Current implementation: header_exists verifies that the first non-empty line exists.
- Extensibility: Additional format checks can be added by extending check_type and implementing corresponding logic.

```mermaid
flowchart TD
StartFC(["_check_format Entry"]) --> TypeFC{"check_type"}
TypeFC --> |header_exists| HE["Check first non-empty line"]
HE --> FoundHE{"Header present?"}
FoundHE --> |Yes| PassFC["Return None"]
FoundHE --> |No| ViolateFC["Return violation"]
TypeFC --> |other| WarnFC["Log unknown type<br/>Skip rule"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L266-L288)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L266-L288)

### Rule Type: _check_citation
- Purpose: Enforce presence of required citation text.
- Behavior: Case-insensitive substring check; returns violation if not found.

```mermaid
flowchart TD
StartCIt(["_check_citation Entry"]) --> CheckCit{"citation empty?"}
CheckCit --> |Yes| PassCIt["Return None"]
CheckCit --> |No| SearchCIt["Search citation in lowercase document"]
SearchCIt --> FoundCIt{"Found?"}
FoundCIt --> |Yes| PassCIt
FoundCIt --> |No| ViolateCIt["Return violation"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L290-L307)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L290-L307)

### Rule Type: _check_length
- Purpose: Enforce word and character count bounds.
- Behavior: Computes word_count and char_count; accumulates violations for min/max thresholds; returns combined message and details.

```mermaid
flowchart TD
StartLC(["_check_length Entry"]) --> Count["Compute word_count, char_count"]
Count --> CheckMinW{"min_words set?"}
CheckMinW --> |Yes| MinW{"word_count < min_words?"}
CheckMinW --> |No| CheckMaxW
MinW --> |Yes| AddMinW["Add 'less than min words'"]
MinW --> |No| CheckMaxW
CheckMaxW{"max_words set?"}
CheckMaxW --> |Yes| MaxW{"word_count > max_words?"}
CheckMaxW --> |No| CheckMinC
MaxW --> |Yes| AddMaxW["Add 'more than max words'"]
MaxW --> |No| CheckMinC
CheckMinC{"min_characters set?"}
CheckMinC --> |Yes| MinC{"char_count < min_chars?"}
CheckMinC --> |No| CheckMaxC
MinC --> |Yes| AddMinC["Add 'less than min chars'"]
MinC --> |No| CheckMaxC
CheckMaxC{"max_characters set?"}
CheckMaxC --> |Yes| MaxC{"char_count > max_chars?"}
CheckMaxC --> |No| NoViolations["Return None"]
MaxC --> |Yes| AddMaxC["Add 'more than max chars'"]
MaxC --> |No| NoViolations
AddMinW --> Violations["Return violation with details"]
AddMaxW --> Violations
AddMinC --> Violations
AddMaxC --> Violations
NoViolations --> EndLC(["Exit"])
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L309-L344)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L309-L344)

### Rule Evaluation Pipeline and Decision Logic
- Preprocessing: Lowercase normalization and line splitting optimize repeated substring checks and enable line-based format checks.
- Dispatch: Centralized dispatcher routes to specialized checkers based on rule_type.
- Severity handling: Errors halt document approval; warnings and info are tracked for reporting.
- Unknown rule types: Logged and skipped to maintain robustness.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L114)

### Pattern Matching Algorithms and Regular Expression Usage
- Regex flags: IGNORECASE and MULTILINE are used consistently for flexible matching across lines and case-insensitive contexts.
- Anchored patterns: Section existence uses anchored patterns to match headings on dedicated lines.
- Substring matching: For simple checks (keywords, phrases), case-insensitive substring search avoids regex overhead when sufficient.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L136-L137)
- [validation_engine.py](file://app/services/validation_engine.py#L185-L194)
- [validation_engine.py](file://app/services/validation_engine.py#L229-L241)
- [validation_engine.py](file://app/services/validation_engine.py#L251-L258)

### Content Analysis Techniques
- Lowercase normalization reduces repeated case conversions and enables efficient substring checks.
- Line splitting supports header detection and line-scoped checks.
- Keyword and phrase checks support both require-all and require-any semantics.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L43-L44)
- [validation_engine.py](file://app/services/validation_engine.py#L237-L241)

### Rule Configuration Schema and Parameter Validation
- Rule model fields:
  - Metadata: id, tenant_id, is_template, template_name/description, rule_name, inherited_from_template_id, is_customized, template_version.
  - Hierarchy: validator_level (1–5), validator_name/type, practice_area, specialization, document_type, jurisdiction_state/county/court.
  - Configuration: validator_config (JSON), error/warning/info messages, severity, is_active, is_required, is_enabled_for_validation.
  - Status/versioning: version, depends_on_rule_ids, created_at/updated_at/archived_at, notes.
- Validation constraints:
  - Severity restricted to error/warning/info.
  - Template/business logic constraints ensure template vs tenant rule consistency.
- API endpoints:
  - Server-side validation endpoint accepts tenant_id, document_type, jurisdiction, practice_area, and document_text.
  - Rules sync endpoint filters by practice area, specialization, document type, jurisdiction, and includes universal validators by default.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation.py](file://app/api/v1/endpoints/validation.py#L29-L60)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L24-L62)

### Error Handling Mechanisms
- validate_document():
  - Wraps each rule evaluation in try/catch; logs exceptions and continues processing remaining rules.
  - Aggregates results regardless of individual rule failures.
- API endpoints:
  - Graceful handling of malformed requests, invalid file types, parsing failures, and oversized content.
  - Returns structured error responses with appropriate HTTP status codes.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L73-L76)
- [validation.py](file://app/api/v1/endpoints/validation.py#L169-L173)
- [document_parser.py](file://app/services/document_parser.py#L53-L60)

### Performance Optimization Techniques
- Preprocessing:
  - Single lowercase conversion and line split reused across rule checks.
- Regex optimization:
  - Use of MULTILINE and IGNORECASE flags; anchored patterns for headings reduce backtracking.
- Memory management:
  - Avoid building intermediate lists beyond necessary; process rules sequentially.
- Client-side caching:
  - Clients cache encrypted rules and last sync timestamps to minimize network usage and latency.
- Asynchronous processing:
  - Server endpoints support async validation and batch validation for throughput.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L43-L44)
- [validation_engine.py](file://app/services/validation_engine.py#L136-L137)
- [validation_engine.py](file://app/services/validation_engine.py#L185-L194)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L192-L211)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L192-L211)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L281-L300)

### Caching Strategies
- Client-side caching:
  - Store encrypted rules and last sync timestamp; refresh if older than threshold.
  - Desktop app persists cached rules and last sync time to local storage.
- Incremental updates:
  - Rules sync service supports checking for updates since a given version to reduce bandwidth.

**Section sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L193-L216)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L362-L384)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L293)

### Memory Management for Large Documents
- Approach:
  - Single-pass preprocessing: lowercase once, split lines once.
  - Avoid constructing large intermediate structures; iterate rules and document text linearly.
- Client-side:
  - Clients operate on plaintext extracted from documents; ensure extraction handles large files efficiently.
- Server-side:
  - Endpoints validate text payloads; tests demonstrate handling of large payloads with timeouts and appropriate status codes.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L43-L44)
- [document_parser.py](file://app/services/document_parser.py#L63-L98)
- [document_parser.py](file://app/services/document_parser.py#L101-L161)
- [document_parser.py](file://app/services/document_parser.py#L164-L192)
- [test_comprehensive_validation.py](file://tests/test_comprehensive_validation.py#L64-L85)

### Rule Debugging, Logging, and Troubleshooting
- Logging:
  - Validation engine logs rule evaluation errors with stack traces.
  - Client-side engines log analytics events with metadata only (zero-knowledge).
- Troubleshooting:
  - Unknown rule types are logged and skipped.
  - API endpoints return structured error messages for malformed requests and parsing failures.
  - Tests cover edge cases (empty text, oversized content, malformed files, concurrent requests).

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L73-L76)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L373-L401)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L373-L398)
- [validation.py](file://app/api/v1/endpoints/validation.py#L169-L173)
- [test_comprehensive_validation.py](file://tests/test_comprehensive_validation.py#L27-L100)

### Extensibility Points for New Rule Types and Custom Validation Logic
- Adding a new rule type:
  - Extend _check_rule() to dispatch to a new checker function.
  - Implement the checker with appropriate parameter validation and return violation structure.
  - Update API endpoints to accept the new rule type and configuration.
- Custom validation logic:
  - Client-side engines support generic validators that apply regex patterns from rule configurations.
  - Server-side engines can be extended similarly by adding new rule types and corresponding checkers.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L92-L114)
- [validation_engine.py](file://app/services/validation_engine.py#L116-L144)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L326-L340)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L326-L340)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L288-L300)

## Dependency Analysis
The validation engine depends on:
- Rule model for metadata and configuration.
- Database for rule retrieval and filtering.
- Document parser for server-side file parsing.
- Client-side engines for zero-knowledge validation.

```mermaid
graph TB
Engine["validation_engine.py"]
Model["validation_rule_v2.py"]
SyncAPI["validation_rules.py"]
SyncSvc["validation_rules_sync.py"]
Parser["document_parser.py"]
Browser["validation_engine.js (browser)"]
Desktop["validation_engine.js (desktop)"]
Word["validation_engine.js (word)"]
Engine --> Model
SyncAPI --> SyncSvc
SyncSvc --> Model
Engine --> Parser
Browser --> Model
Desktop --> Model
Word --> Model
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [document_parser.py](file://app/services/document_parser.py#L15-L61)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L281-L300)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [document_parser.py](file://app/services/document_parser.py#L15-L61)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L281-L300)

## Performance Considerations
- Prefer substring checks over regex when possible (e.g., keywords, phrases).
- Use anchored and minimal regex patterns to reduce backtracking.
- Reuse normalized text and line arrays across rule checks.
- For large documents, consider streaming or chunked processing if needed, though current implementation processes entire text.
- Client-side caching reduces network overhead and improves responsiveness.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Unknown rule type: Logs a warning and skips the rule; verify rule_type values.
- Parsing failures: Server-side endpoints return structured errors for unsupported file types and malformed content.
- Empty or invalid requests: API endpoints return validation errors; ensure required fields are provided.
- Large payloads: Endpoints may timeout or return 413; adjust client timeouts and consider chunking.
- Client-side analytics failures: Logging is best-effort; failures do not block validation.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L112-L113)
- [validation.py](file://app/api/v1/endpoints/validation.py#L169-L173)
- [document_parser.py](file://app/services/document_parser.py#L53-L60)
- [test_comprehensive_validation.py](file://tests/test_comprehensive_validation.py#L64-L85)

## Conclusion
The rule processing engine provides a robust, extensible framework for validating legal documents against configurable rules. It balances performance with flexibility, supports both zero-knowledge client-side and server-side validation, and offers clear pathways for adding new rule types and custom logic. Proper caching, logging, and error handling ensure reliable operation across diverse environments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Example rule configurations and usage patterns are defined by the rule model and enforced by database constraints and API endpoints.
- Client-side engines demonstrate zero-knowledge validation with encrypted rule sync and local decryption.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L281-L300)