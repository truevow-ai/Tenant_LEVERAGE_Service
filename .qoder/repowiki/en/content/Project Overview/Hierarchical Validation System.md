# Hierarchical Validation System

<cite>
**Referenced Files in This Document**
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_engine.js](file://client/browser_extension/validation_engine.js)
- [validation_engine.js](file://client/desktop_app/validation_engine.js)
- [validation_engine.js](file://client/word_addin/validation_engine.js)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py)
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

## Introduction
This document explains the 5-level hierarchical validation system that ensures comprehensive legal compliance across all draft documents. The system progresses from universal validators (Level 1) to jurisdiction/court validators (Level 5), with each level building upon the previous ones to enforce increasingly specific requirements. The architecture follows a zero-knowledge model: rules are synced to client devices, and document validation occurs locally without transmitting content to the server.

## Project Structure
The validation system spans backend APIs, services, models, client-side engines, and database schemas:

- Backend API endpoints orchestrate validation and rule synchronization
- Services implement rule selection, filtering, and inheritance
- Models define the 5-level hierarchy and rule metadata
- Client-side engines perform zero-knowledge validation
- Database migrations establish schema and constraints

```mermaid
graph TB
subgraph "Backend"
API["Validation API<br/>validation.py"]
RulesAPI["Rules Sync API<br/>validation_rules.py"]
Engine["Validation Engine<br/>validation_engine.py"]
RulesSvc["Rules Service<br/>rules_service_v2.py"]
SyncSvc["Rules Sync Service<br/>validation_rules_sync.py"]
Model["Validation Rule Model<br/>validation_rule_v2.py"]
end
subgraph "Clients"
Browser["Browser Extension<br/>validation_engine.js"]
Desktop["Desktop App<br/>validation_engine.js"]
Word["Word Add-in<br/>validation_engine.js"]
end
subgraph "Database"
Schema["Schema v2<br/>001_initial_schema_v2.py"]
EmailFields["Email Analytics Fields<br/>004_add_email_validation_fields.py"]
end
API --> Engine
API --> SyncSvc
RulesAPI --> SyncSvc
SyncSvc --> Model
RulesSvc --> Model
Browser --> API
Desktop --> API
Word --> API
Engine --> Model
Schema --> Model
EmailFields --> Model
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L224)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L752-L800)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L34-L131)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L21-L47)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L224)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L34-L131)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L21-L47)

## Core Components
- Validation API endpoints accept document text or files, fetch applicable rules, and run validation
- Validation Engine applies rule types (required fields, content checks, format checks, citations, length) to document text
- Rules Sync Service selects rules by hierarchy level and filters by practice area, specialization, document type, and jurisdiction
- Client-side engines decrypt rules, filter by context, and validate locally
- Models define the 5-level hierarchy and rule metadata with strict constraints

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)

## Architecture Overview
The system enforces a 5-level hierarchy:
- Level 1: Universal validators (required fields, signature blocks, attorney review)
- Level 2: Practice area validators (personal injury, family law, criminal law, corporate law, immigration law)
- Level 3: Specialization validators (car accident, medical malpractice, divorce, child custody)
- Level 4: Document type validators (demand letters, pleadings, contracts, discovery, motions)
- Level 5: Jurisdiction/court validators (state, county, court-specific rules)

Lower levels inherit and extend higher-level requirements. The zero-knowledge architecture ensures document content remains private while enabling comprehensive compliance checks.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation API"
participant Sync as "Rules Sync Service"
participant Model as "Validation Rule Model"
participant Engine as "Validation Engine"
Client->>API : "POST /api/v1/validation/validate"
API->>Sync : "get_validation_rules(tenant_id, filters)"
Sync->>Model : "Query rules by level and filters"
Model-->>Sync : "Filtered rules"
Sync-->>API : "Encrypted rules + metadata"
API->>Engine : "validate_document(document_text, rules)"
Engine-->>API : "Validation results"
API-->>Client : "ValidationResponse"
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L343)

## Detailed Component Analysis

### Level 1: Universal Validators
Universal validators apply to all documents and include:
- Required fields (e.g., party names, incident date)
- Signature blocks
- Attorney review requirement
- Jurisdiction mention
- Date format presence
- Party identification
- Court information presence

These validators are always included unless explicitly disabled.

Practical examples:
- A demand letter must include required fields (plaintiff, defendant, incident date) and a signature block
- An attorney review warning is always raised to ensure compliance with professional standards

Rule configuration patterns:
- Required fields: define patterns or keywords to match
- Signature block: detect signature-related phrases
- Attorney review: always flagged as warning requiring manual review
- Jurisdiction/date/party/court: verify presence of jurisdiction name, dates, party identifiers, and court references

**Section sources**
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L175-L321)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L175-L321)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L168-L286)

### Level 2: Practice Area Validators
Practice area validators tailor requirements to legal specialties:
- Personal injury (car accidents, medical malpractice, slip-and-fall)
- Family law (divorce, child custody, paternity)
- Criminal law (felony charges, misdemeanor cases, plea agreements)
- Corporate law (contracts, mergers, securities)
- Immigration law (visa applications, asylum cases, deportation defense)

Each practice area adds specialized checks aligned with jurisdictional expectations.

Practical examples:
- Personal injury: verify statute of limitations references and incident date
- Family law: ensure child custody and support calculations are present
- Criminal law: confirm charging documents and arraignment details
- Corporate law: validate contract terms and governing law clauses
- Immigration law: include visa classification and eligibility criteria

Rule configuration patterns:
- Practice area-specific keywords and phrases
- Statute of limitations checks
- Document section requirements (e.g., “Parties,” “Facts,” “Claims”)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L90-L96)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L175-L321)

### Level 3: Specialization Validators
Specialization validators refine practice area requirements:
- Car accident: specific damages, insurance details, police report references
- Medical malpractice: standard of care, causation, damages
- Divorce: property division, spousal support, parenting plans
- Child custody: best interests factors, visitation schedules

Practical examples:
- Car accident: verify collision details, insurance policy numbers, and settlement discussions
- Medical malpractice: include expert witness statements and treatment timelines
- Divorce: ensure equitable distribution and support calculations
- Child custody: include parenting time and decision-making arrangements

Rule configuration patterns:
- Specialization-specific patterns and required sections
- Cross-references between document sections

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L98-L105)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L175-L321)

### Level 4: Document Type Validators
Document type validators enforce format and content requirements:
- Demand letters: header, parties, incident facts, demands, deadlines
- Pleadings: caption, allegations, causes of action, relief sought
- Contracts: offer, acceptance, consideration, signatures
- Discovery: interrogatories, requests for production, privilege logs
- Motions: caption, supporting facts, legal authority, relief requested

Practical examples:
- Demand letters: require header, named parties, incident description, and demand amount
- Pleadings: ensure numbered paragraphs and legal citations
- Contracts: verify essential terms and mutual assent
- Discovery: include privilege notices and production lists
- Motions: cite applicable rules and supporting evidence

Rule configuration patterns:
- Document structure checks (headers, sections, numbering)
- Content presence (specific phrases, legal citations)
- Formatting requirements (spacing, margins, fonts)

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L107-L113)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L175-L321)

### Level 5: Jurisdiction/Court Validators
Jurisdiction/court validators ensure compliance with state, county, and court-specific rules:
- State-level variations (e.g., filing fees, local rules)
- County-level requirements (e.g., local forms, procedures)
- Court-specific mandates (e.g., CM/ECF filing, electronic signatures)

Practical examples:
- State: verify filing fee payment and local rule citations
- County: include county-specific cover sheets and service requirements
- Court: ensure CM/ECF case number and electronic filing compliance

Rule configuration patterns:
- Jurisdiction state and county filters
- Court-specific form requirements
- Local rule citations and procedural steps

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L115-L130)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L245-L265)

### Validation Engine Processing Logic
The validation engine applies rule types to document text:
- Required field checks: verify presence of required patterns or keywords
- Content checks: section existence, content presence, keyword presence, exact phrase matching
- Format checks: header presence, basic formatting requirements
- Citation checks: required legal citations
- Length checks: word and character limits

```mermaid
flowchart TD
Start(["Validate Document"]) --> LoadRules["Load Applicable Rules"]
LoadRules --> IterateRules["Iterate Through Rules"]
IterateRules --> CheckType{"Rule Type?"}
CheckType --> |Required Field| ReqField["Check Required Field"]
CheckType --> |Content Check| Content["Check Content"]
CheckType --> |Format Check| Format["Check Format"]
CheckType --> |Citation Check| Citation["Check Citation"]
CheckType --> |Length Check| Length["Check Length"]
ReqField --> Violation{"Violation?"}
Content --> Violation
Format --> Violation
Citation --> Violation
Length --> Violation
Violation --> |Yes| Record["Record Violation"]
Violation --> |No| Next["Next Rule"]
Record --> Next
Next --> IterateRules
IterateRules --> Done(["Return Results"])
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

### Client-Side Validation Flow
Client-side engines decrypt rules, filter by context, and validate locally:
- Decrypt encrypted rules
- Filter by validator level and context (practice area, specialization, document type, jurisdiction)
- Validate each rule and categorize results (passed, failed, warnings)
- Log metadata-only analytics events

```mermaid
sequenceDiagram
participant Client as "Client App"
participant Decrypt as "Decrypt Rules"
participant Filter as "Filter Rules"
participant Validate as "Validate Rule"
participant Log as "Log Analytics"
Client->>Decrypt : "Decrypt encrypted rules"
Decrypt-->>Client : "Decrypted rules"
Client->>Filter : "Filter by context"
Filter-->>Client : "Applicable rules"
loop For each rule
Client->>Validate : "Validate rule"
Validate-->>Client : "Result (passed/warning/failed)"
end
Client->>Log : "Log metadata-only analytics"
Log-->>Client : "Success"
```

**Diagram sources**
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)

## Dependency Analysis
The system’s dependencies ensure strict rule hierarchy and zero-knowledge compliance:

- Rule model enforces validator level constraints (1–5) and severity levels (error, warning, info)
- Rules sync service composes rules by level and filters by practice area, specialization, document type, and jurisdiction
- Validation API orchestrates rule retrieval and validation execution
- Client-side engines depend on decrypted rules and context to validate locally

```mermaid
graph TB
Model["ValidationRule Model<br/>validator_level, severity, filters"]
SyncSvc["ValidationRulesSyncService<br/>level filtering"]
API["Validation API<br/>validation endpoints"]
Engine["Validation Engine<br/>rule types"]
Clients["Client Engines<br/>local validation"]
Model --> SyncSvc
SyncSvc --> API
API --> Engine
Engine --> Clients
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L56-L96)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L75-L133)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L89-L129)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L56-L96)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L75-L133)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L89-L129)

## Performance Considerations
- Zero-knowledge client-side validation reduces server load and latency
- Rule filtering minimizes the number of rules evaluated per validation
- Materialized views and indexes optimize rule retrieval and analytics queries
- Batch validation endpoints enable efficient processing of multiple documents

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Empty or malformed requests: API endpoints return validation errors for missing fields or malformed JSON
- Large document sizes: endpoints handle timeouts and oversized content gracefully
- Invalid file types: file validation rejects unsupported formats
- SQL injection/XSS attempts: endpoints sanitize inputs and prevent malicious payloads
- Concurrency: concurrent requests are supported with graceful error handling
- Unicode and binary content: engines handle various encodings and binary uploads

**Section sources**
- [test_comprehensive_validation.py](file://tests/test_comprehensive_validation.py#L27-L362)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation.py](file://app/api/v1/endpoints/validation.py#L176-L318)

## Conclusion
The 5-level hierarchical validation system provides robust, layered legal compliance enforcement. By combining universal validators with practice area, specialization, document type, and jurisdiction-specific rules, the system ensures comprehensive coverage while maintaining zero-knowledge privacy. Client-side validation guarantees performance and security, while database constraints and indexing support scalability and reliability.