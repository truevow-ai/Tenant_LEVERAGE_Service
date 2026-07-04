# Shared Validation Engine

<cite>
**Referenced Files in This Document**
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [auth.py](file://app/core/auth.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [document_parser.py](file://app/services/document_parser.py)
- [router.py](file://app/api/v1/router.py)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js)
- [validation-engine.js (web)](file://web/draft/validation-engine.js)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md)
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
This document describes the shared validation engine that powers TrueVow DRAFT™ across browser extension, desktop application, and Word add-in clients. It explains the zero-knowledge validation architecture, encrypted rule synchronization, hierarchical rule filtering, and cross-platform compatibility. It also covers performance optimizations, error handling, and result formatting across client types.

## Project Structure
The validation engine spans backend services, models, APIs, and multiple client implementations:
- Backend Python services implement rule filtering, encryption, and document parsing.
- Frontend clients implement zero-knowledge validation with encrypted rule decryption and hierarchical filtering.
- Documentation enforces zero-knowledge guarantees and client-side processing.

```mermaid
graph TB
subgraph "Backend"
A["Validation Rules Sync Service<br/>(validation_rules_sync.py)"]
B["Validation Engine<br/>(validation_engine.py)"]
C["Models (Rules)<br/>(validation_rule_v2.py)"]
D["Auth & Encryption<br/>(auth.py)"]
E["Document Parser<br/>(document_parser.py)"]
F["API Router<br/>(router.py)"]
G["Validation Rules API<br/>(validation_rules.py)"]
H["Server Validation API<br/>(validation.py)"]
end
subgraph "Clients"
I["Browser Extension<br/>(validation_engine.js)"]
J["Desktop App<br/>(validation_engine.js)"]
K["Word Add-In<br/>(validation_engine.js)"]
L["Web Client<br/>(validation-engine.js)"]
end
F --> G
F --> H
G --> A
H --> B
A --> C
A --> D
B --> E
I --> D
J --> D
K --> D
L --> D
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [auth.py](file://app/core/auth.py#L254-L291)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [router.py](file://app/api/v1/router.py#L24-L83)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L23-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L23-L80)
- [validation-engine.js (web)](file://web/draft/validation-engine.js#L23-L84)

**Section sources**
- [router.py](file://app/api/v1/router.py#L24-L83)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)

## Core Components
- Validation Engine (Python): Central rule evaluation logic supporting multiple rule types and severity levels.
- Validation Rules Sync Service: Filters, encrypts, and returns rules to clients with metadata and versioning.
- Models: Define rule hierarchy, template inheritance, and validation metadata.
- Auth & Encryption: Provides Fernet-based encryption/decryption for rules and API keys.
- Document Parser: Extracts text from PDF, DOCX, and TXT for server-side validation.
- Client Engines: Implement zero-knowledge validation with encrypted rule decryption and hierarchical filtering.

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L34-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [auth.py](file://app/core/auth.py#L254-L291)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L84)

## Architecture Overview
The system follows a zero-knowledge model:
- Rules are synced to clients encrypted and filtered by context.
- Validation runs client-side using decrypted rules against local document content.
- Only metadata is optionally logged; document content remains local.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation Rules API"
participant Sync as "ValidationRulesSyncService"
participant Auth as "Auth/Encryption"
participant Engine as "Client Validation Engine"
Client->>API : Request encrypted rules (filters)
API->>Sync : get_validation_rules(filters)
Sync->>Auth : encrypt_validation_rules(rules)
Sync-->>API : {encrypted_rules, metadata}
API-->>Client : encrypted_rules
Client->>Engine : decryptRules(encrypted_rules)
Client->>Engine : validateDocument(document, decrypted_rules, context)
Engine-->>Client : validation results (no content)
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L34-L201)
- [auth.py](file://app/core/auth.py#L264-L291)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L320-L361)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L25-L77)

## Detailed Component Analysis

### Backend Validation Engine (Python)
Implements rule evaluation across multiple categories:
- Rule routing by type (required fields, content checks, format checks, citations, length).
- Severity classification (error, warning, info).
- Timing and aggregated counts for performance reporting.

```mermaid
flowchart TD
Start(["validate_document"]) --> Init["Initialize counters<br/>and severity lists"]
Init --> Lower["Prepare lowercased text and lines"]
Lower --> Loop["For each rule"]
Loop --> Route{"Route by rule_type"}
Route --> RF["_check_required_field"]
Route --> CF["_check_content"]
Route --> FF["_check_format"]
Route --> CIT["_check_citation"]
Route --> LEN["_check_length"]
RF --> Violation{"Violation?"}
CF --> Violation
FF --> Violation
CIT --> Violation
LEN --> Violation
Violation --> |Yes| Append["Append to errors/warnings/info"]
Violation --> |No| Next["Next rule"]
Append --> Next
Next --> EndTime["Compute duration"]
EndTime --> Return["Return aggregated results"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

### Validation Rules Sync Service
Filters rules by hierarchical context and encrypts them for secure client-side use:
- Level 1 universal rules plus optional levels 2–5 based on practice area, specialization, document type, and jurisdiction.
- Deduplicates rules by ID and computes current version.
- Logs sync metadata and returns encrypted payload.

```mermaid
classDiagram
class ValidationRulesSyncService {
+get_validation_rules(tenant_id, filters) Dict
+check_for_updates(tenant_id, current_version, filters) Dict
+get_rule_by_id(rule_id) ValidationRule
+get_rules_by_ids(rule_ids) ValidationRule[]
}
class ValidationRule {
+id : UUID
+validator_level : int
+practice_area : string
+specialization : string
+document_type : string
+jurisdiction_state : string
+jurisdiction_county : string
+version : int
+to_dict() Dict
}
ValidationRulesSyncService --> ValidationRule : "queries"
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L34-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

### Client-Side Validation Engines (JavaScript)
All clients share identical logic:
- Decrypt rules using server-provided encryption.
- Filter rules by hierarchical context (levels 1–5).
- Validate each rule and aggregate results by severity.
- Optionally log analytics with metadata only.

```mermaid
sequenceDiagram
participant Ext as "Client Engine"
participant Crypto as "Decrypt Function"
participant Filter as "filterRulesByContext"
participant Validator as "validateRule"
Ext->>Crypto : decryptRules(encrypted_rules)
Ext->>Filter : applicable = filterRulesByContext(rules, context)
loop For each applicable rule
Ext->>Validator : validateRule(document, rule)
Validator-->>Ext : {passed, reason, severity?}
end
Ext-->>Ext : Aggregate results and timing
```

**Diagram sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L89-L129)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L134-L166)

**Section sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L23-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L23-L80)
- [validation-engine.js (web)](file://web/draft/validation-engine.js#L23-L84)

### Hierarchical Rule Filtering and Template Resolution
- Level 1: Universal rules (always applied).
- Level 2: Practice area.
- Level 3: Specialization within practice area.
- Level 4: Document type.
- Level 5: Jurisdiction (state and optional county).
- Template inheritance: Tenant-specific rules can inherit from global templates and track customization/version.

```mermaid
flowchart TD
A["Input: rules[], context{}"] --> B["Level 1: include_universal?"]
B --> C["Level 2: practice_area matches?"]
C --> D["Level 3: specialization matches?"]
D --> E["Level 4: document_type matches?"]
E --> F["Level 5: jurisdiction_state matches (+county)?"]
F --> G["Unique by rule.id"]
G --> H["Return applicable rules"]
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L74-L133)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L89-L129)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L74-L133)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L156-L174)

### Zero-Knowledge Validation Process
- Rules are encrypted on the server and decrypted locally in clients.
- Document content is never uploaded; validation runs entirely on-device.
- Analytics logs only metadata (no document content).

```mermaid
graph TB
S["Server: encrypted rules"] --> C["Client: decrypt rules"]
D["Local document content"] --> V["Client: validateDocument"]
V --> R["Validation results (metadata)"]
R --> A["Optional analytics (metadata only)"]
```

**Diagram sources**
- [auth.py](file://app/core/auth.py#L264-L291)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L33)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L341-L361)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L1-L437)

### Server-Side Validation (Fallback)
While zero-knowledge client-side validation is preferred, server-side endpoints support document validation using parsed text and synced rules.

```mermaid
sequenceDiagram
participant Client as "Caller"
participant API as "Server Validation API"
participant Parser as "Document Parser"
participant Sync as "ValidationRulesSyncService"
participant Engine as "Validation Engine"
Client->>API : validate-document (text or file)
API->>Parser : parse_document(content, mime)
Parser-->>API : {text, metadata}
API->>Sync : get_validation_rules(tenant, filters)
Sync-->>API : {validation_rules, encrypted?}
API->>Engine : validate_document(text, rules)
Engine-->>API : {results}
API-->>Client : results
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L34-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)

## Dependency Analysis
- Backend dependencies: SQLAlchemy models, FastAPI endpoints, cryptography Fernet.
- Client dependencies: DOMParser for HTML extraction, performance.now for timing, and optional analytics.

```mermaid
graph LR
Auth["auth.py<br/>encrypt/decrypt rules"] --> Sync["validation_rules_sync.py"]
Sync --> Rules["validation_rule_v2.py"]
Sync --> API["validation_rules.py"]
API --> Router["router.py"]
Engine["validation_engine.py"] --> Parser["document_parser.py"]
Client["client/*/validation_engine.js"] --> Auth
```

**Diagram sources**
- [auth.py](file://app/core/auth.py#L254-L291)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [router.py](file://app/api/v1/router.py#L24-L83)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L84)

**Section sources**
- [auth.py](file://app/core/auth.py#L254-L291)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [router.py](file://app/api/v1/router.py#L24-L83)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L84)

## Performance Considerations
- Client-side timing: Clients measure execution time via performance.now and return aggregated metrics.
- Aggregation: Results grouped by severity to minimize downstream processing.
- Decryption overhead: Encrypted rules are decrypted once per session; clients should cache decrypted rules locally.
- Parsing: Server-side parsing extracts text efficiently from PDF/DOCX/TXT; ensure minimal preprocessing before validation.
- Network resilience: Clients should support offline mode by caching decrypted rules and validation results.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Decryption failures: Ensure correct encryption key and base64-encoded payload.
- Empty or unsupported files: Server-side parser returns parse_success=false with error details.
- Missing rules: Verify filters and include_universal flag; confirm rule version and updates.
- Analytics failures: Logging is best-effort; ensure client handles exceptions without blocking validation.

**Section sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L33)
- [document_parser.py](file://app/services/document_parser.py#L36-L60)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L140-L144)

## Conclusion
The shared validation engine achieves zero-knowledge compliance by keeping document content local while enabling flexible, hierarchical rule filtering and secure, encrypted synchronization. Clients implement identical validation logic across browsers, desktop, and Word, ensuring consistent behavior and strong privacy guarantees.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Definitions
- Validation Rules Sync Endpoint: Returns encrypted rules and metadata; supports filtering by practice area, specialization, document type, and jurisdiction.
- Check Updates Endpoint: Compares client version with latest rules and returns updated rules if available.
- Server Validation Endpoints: Accept raw text or uploaded files, parse content, and validate using synced rules.

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L208)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L318)

### Cross-Platform Compatibility Notes
- JavaScript engines: Use DOMParser for HTML extraction and performance.now for timing; ensure regex patterns are supported across environments.
- Node.js desktop app: Export validation functions for module consumption.
- Web client: Same logic as browser extension with minor differences in analytics and export.

**Section sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L349-L353)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L349-L353)
- [validation-engine.js (web)](file://web/draft/validation-engine.js#L349-L353)