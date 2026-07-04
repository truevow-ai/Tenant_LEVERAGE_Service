# Validation Endpoints

<cite>
**Referenced Files in This Document**
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [document_parser.py](file://app/services/document_parser.py)
- [router.py](file://app/api/v1/router.py)
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (desktop app)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js)
- [validation-engine.js (web)](file://web/draft/validation-engine.js)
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
This document provides comprehensive API documentation for the TrueVow DRAFT™ Service validation endpoints. It covers:
- HTTP methods, URL patterns, and request/response schemas for document validation
- Server-side validation and validation rule management
- Parameter specifications for document types (PDF, DOCX, DOC, TXT), validation contexts, and rule filtering
- Examples of validation requests for legal document types and jurisdictions
- Response formats including validation results, counts, and metadata
- Error handling strategies, timeouts, and performance considerations
- Integration patterns for client-side validation workflows and batch processing

## Project Structure
The validation feature spans server-side FastAPI endpoints, a validation engine, rule synchronization, and multiple client-side engines.

```mermaid
graph TB
subgraph "Server API"
V["/api/v1/validation/*"]
VR["/api/v1/validation-rules/*"]
end
subgraph "Services"
VE["ValidationEngine"]
VRS["ValidationRulesSyncService"]
DP["DocumentParser"]
end
subgraph "Models"
VRM["ValidationRule (v2)"]
end
subgraph "Clients"
CE["Browser Extension"]
DE["Desktop App"]
WE["Web App"]
WAE["Word Add-in"]
end
V --> VE
V --> VRS
V --> DP
VR --> VRS
VRS --> VRM
CE --> VR
DE --> VR
WE --> VR
WAE --> VR
```

**Diagram sources**
- [router.py](file://app/api/v1/router.py#L28-L31)
- [validation.py](file://app/api/v1/endpoints/validation.py#L22-L22)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L17-L17)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L408)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop app)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (web)](file://web/draft/validation-engine.js#L43-L84)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [router.py](file://app/api/v1/router.py#L28-L31)

## Core Components
- Server-side validation endpoints:
  - Validate plain text documents
  - Validate uploaded files (PDF, DOCX, DOC, TXT)
  - Retrieve validation rules for a tenant
  - Batch validation of multiple documents
- Validation engine:
  - Applies rule sets to document text
  - Categorizes violations by severity
  - Tracks validation duration
- Validation rules sync:
  - Filters and encrypts rules for clients
  - Supports incremental updates
- Client-side validation engines:
  - Decrypt rules and validate locally (zero-knowledge)
  - Hierarchical rule application by level and context

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L318)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop app)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (web)](file://web/draft/validation-engine.js#L43-L84)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L39-L80)

## Architecture Overview
Two complementary architectures coexist:
- Server-side validation: Documents and text are processed on the server using synchronized rules.
- Zero-knowledge client-side validation: Rules are synced to clients, who decrypt and validate locally without uploading content.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation API"
participant Sync as "Rules Sync API"
participant Engine as "ValidationEngine"
participant Parser as "DocumentParser"
rect rgb(255,255,255)
Note over Client,API : Server-side validation
Client->>API : POST /api/v1/validation/validate
API->>Sync : get_validation_rules(...)
Sync-->>API : rules[]
API->>Engine : validate_document(text, rules)
Engine-->>API : results
API-->>Client : ValidationResponse
end
rect rgb(255,255,255)
Note over Client,Sync : Zero-knowledge client-side validation
Client->>Sync : POST /api/v1/validation-rules/sync
Sync-->>Client : encrypted_rules + metadata
Client->>Client : decryptRules()
Client->>Client : validateDocument(text, rules, context)
Client-->>Client : results (no upload)
end
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js#L43-L84)

## Detailed Component Analysis

### Server-Side Validation Endpoints

#### Endpoint: Validate Plain Text Document
- Method: POST
- URL: /api/v1/validation/validate
- Request Schema: ValidateDocumentRequest
  - tenant_id: string (required)
  - document_type: string (required)
  - jurisdiction: string (optional)
  - practice_area: string (optional)
  - document_text: string (required)
- Response Schema: ValidationResponse
  - validation_passed: boolean
  - errors_count: integer
  - warnings_count: integer
  - info_count: integer
  - total_rules_checked: integer
  - validation_duration_ms: integer
  - errors: array
  - warnings: array
  - info: array

Behavior:
- Retrieves validation rules via ValidationRulesSyncService
- Converts rules to engine format
- Validates document text using ValidationEngine
- Returns structured results with counts and timing

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

#### Endpoint: Validate Uploaded File
- Method: POST
- URL: /api/v1/validation/validate-file
- Form Fields:
  - file: UploadFile (required)
  - tenant_id: string (required)
  - document_type: string (required)
  - jurisdiction: string (optional)
  - practice_area: string (optional)
- Supported File Types:
  - PDF (application/pdf)
  - DOCX (application/vnd.openxmlformats-officedocument.wordprocessingml.document)
  - DOC (application/msword)
  - TXT (text/plain)
- Response: ValidationResponse with parse_success and document_metadata appended

Behavior:
- Parses file content using DocumentParser
- Extracts text and metadata
- Validates extracted text using ValidationEngine
- Returns results with parsing metadata

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L176-L318)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)

#### Endpoint: Get Validation Rules
- Method: GET
- URL: /api/v1/validation/rules
- Query Parameters:
  - tenant_id: string (required)
  - document_type: string (optional)
  - jurisdiction: string (optional)
  - practice_area: string (optional)
- Response:
  - rules: array of rule objects
  - total: integer

Behavior:
- Retrieves filtered rules using ValidationRulesSyncService
- Returns rule count and metadata

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L321-L375)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

#### Endpoint: Batch Validate Documents
- Method: POST
- URL: /api/v1/validation/validate-batch
- Request Schema: BatchValidationRequest
  - tenant_id: string (required)
  - document_type: string (required)
  - jurisdiction: string (optional)
  - practice_area: string (optional)
  - documents: array of strings (required, minItems=1, maxItems=100)
- Response Schema: BatchValidationResponse
  - total_documents: integer
  - passed_count: integer
  - failed_count: integer
  - total_validation_duration_ms: integer
  - results: array of BatchValidationItem
  - summary: object with total_rules, average_validation_time_ms, overall_success_rate

Behavior:
- Validates up to 100 documents
- Aggregates per-document and summary metrics
- Returns counts and timing

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L425-L594)

### Validation Rules Management

#### Endpoint: Sync Validation Rules (Zero-Knowledge)
- Method: POST
- URL: /api/v1/validation-rules/sync
- Request Schema: ValidationRulesSyncRequest
  - practice_area: string (optional)
  - specialization: string (optional)
  - document_type: string (optional)
  - jurisdiction_state: string (max_length=2) (optional)
  - jurisdiction_county: string (optional)
  - include_universal: boolean (default: true)
  - client_type: string (optional)
  - client_version: string (optional)
  - device_id: string (optional)
  - session_id: string (optional)
- Response Schema: ValidationRulesResponse
  - validation_rules: array
  - rules_count: integer
  - rules_version: integer
  - sync_timestamp: string
  - encrypted: boolean
  - encrypted_rules: string
  - filters_applied: object
  - sync_metadata: object

Behavior:
- Filters rules by context
- Encrypts rules before returning
- Logs sync operation

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

#### Endpoint: Get Rule by ID
- Method: GET
- URL: /api/v1/validation-rules/{rule_id}
- Path Parameter:
  - rule_id: UUID (required)
- Response:
  - Rule object as dictionary

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L152-L168)

#### Endpoint: Check for Updates
- Method: POST
- URL: /api/v1/validation-rules/check-updates
- Request Schema: CheckUpdatesRequest
  - current_version: integer (required)
  - practice_area: string (optional)
  - specialization: string (optional)
  - document_type: string (optional)
  - jurisdiction_state: string (optional)
- Response Schema: CheckUpdatesResponse
  - updates_available: boolean
  - current_version: integer
  - latest_version: integer
  - updated_rules_count: integer
  - updated_rules: array

Behavior:
- Compares client version with latest rule version
- Returns updated rules if available

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L184-L208)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L293)

### Validation Rule Model (v2)
- Scope:
  - Global templates (managed by SaaS Admin): is_template=true, tenant_id=null
  - Tenant-specific rules (managed by law firms): is_template=false, tenant_id=UUID
  - Template inheritance: tenants inherit from global templates
  - Rule selection: tenants choose which rules to validate against
- Zero-knowledge compliance:
  - Rules define validation logic only
  - No document content or client data stored
- Hierarchical levels:
  - Level 1: Universal
  - Level 2: Practice Area
  - Level 3: Specialization
  - Level 4: Document Type
  - Level 5: Jurisdiction

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L408)

### Client-Side Validation Engines
All clients implement a zero-knowledge validation engine:
- Decrypt encrypted rules locally
- Filter rules by context (practice_area, specialization, document_type, jurisdiction_state)
- Validate document content and return results with execution time
- Log validation events with metadata only

```mermaid
flowchart TD
Start(["Client receives encrypted_rules"]) --> Decrypt["Decrypt rules locally"]
Decrypt --> Filter["Filter rules by context"]
Filter --> Iterate["Iterate applicable rules"]
Iterate --> Apply["Apply validator to document"]
Apply --> Categorize{"Violation?"}
Categorize --> |Error| AddErr["Add to errors"]
Categorize --> |Warning| AddWarn["Add to warnings"]
Categorize --> |No| AddPass["Add to passed"]
AddErr --> Next["Next rule"]
AddWarn --> Next
AddPass --> Next
Next --> Done(["Return results"])
```

**Diagram sources**
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop app)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (web)](file://web/draft/validation-engine.js#L43-L84)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop app)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (web)](file://web/draft/validation-engine.js#L43-L84)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L39-L80)

## Dependency Analysis
The server-side validation pipeline integrates several components:

```mermaid
graph LR
EP["validation.py<br/>Endpoints"] --> RS["validation_rules_sync.py<br/>ValidationRulesSyncService"]
EP --> VE["validation_engine.py<br/>ValidationEngine"]
EP --> DP["document_parser.py<br/>DocumentParser"]
RS --> RM["validation_rule_v2.py<br/>ValidationRule Model"]
VE --> EP
DP --> EP
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L104-L163)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L408)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L104-L163)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [document_parser.py](file://app/services/document_parser.py#L15-L60)

## Performance Considerations
- Validation duration tracking:
  - Server-side: validation_duration_ms returned in results
  - Batch: total_validation_duration_ms and average_validation_time_ms
- Rule filtering reduces payload size for client-side validation
- Incremental updates minimize bandwidth usage
- Client-side validation avoids network latency and uploads

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Unsupported file type:
  - Server-side file validation returns parse_success=false with error message
- Empty or unreadable documents:
  - Validation returns empty text; ensure content extraction succeeds
- Missing validation rules:
  - Server-side validation returns passing result when no rules are found
  - Client-side sync returns empty rules when tenant_id invalid or filters too restrictive
- Batch size exceeded:
  - Server-side batch endpoint rejects more than 100 documents
- Encryption failures:
  - Client-side decryption throws error; verify encryption key and protocol

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L214-L226)
- [validation.py](file://app/api/v1/endpoints/validation.py#L297-L301)
- [validation.py](file://app/api/v1/endpoints/validation.py#L456-L461)
- [validation_engine.js (browser extension)](file://client/browser_extension/validation_engine.js#L23-L33)

## Conclusion
The TrueVow DRAFT™ Service provides robust validation capabilities through:
- Flexible server-side validation for plain text and uploaded files
- Comprehensive rule management with hierarchical scoping and zero-knowledge client-side validation
- Rich response schemas with counts, severity categorization, and timing metrics
- Practical integration patterns supporting both immediate server-side validation and scalable client-side workflows