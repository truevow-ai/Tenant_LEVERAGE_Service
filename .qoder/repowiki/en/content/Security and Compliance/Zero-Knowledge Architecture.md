# Zero-Knowledge Architecture

<cite>
**Referenced Files in This Document**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js)
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [auth.py](file://app/core/auth.py)
- [analytics.py](file://app/services/analytics.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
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
This document explains the zero-knowledge architecture for TrueVow DRAFT™, detailing how the system preserves attorney-client privilege by ensuring sensitive legal documents never leave the client’s device. It covers cryptographic principles behind local validation, rule synchronization without document exposure, secure communication protocols, and the client-side validation engine across browser extensions, desktop applications, and Word add-ins. It also documents the privacy-preserving analytics system, validation pipeline, encryption strategies for rule transmission, and secure storage mechanisms. Threat models, privacy risk mitigations, compliance verification procedures, and implementation guidelines are included.

## Project Structure
The zero-knowledge architecture spans three layers:
- Client-side engines that run validation locally on the attorney’s device.
- Backend services that distribute encrypted validation rules and collect privacy-preserving analytics.
- Models and APIs that enforce zero-knowledge constraints and manage rule lifecycle.

```mermaid
graph TB
subgraph "Client Layer"
BE["Browser Extension<br/>validation_engine.js"]
DE["Desktop App<br/>validation_engine.js"]
WE["Word Add-in<br/>validation_engine.js"]
end
subgraph "Backend Layer"
APIV["Validation API<br/>validation.py"]
APIR["Rules API<br/>validation_rules.py"]
SRV["Validation Engine<br/>validation_engine.py"]
SYNC["Rules Sync Service<br/>validation_rules_sync.py"]
AUTH["Auth & Encryption<br/>auth.py"]
ANA["Analytics Service<br/>analytics.py"]
end
subgraph "Data Layer"
RULES["Validation Rules Model<br/>validation_rule_v2.py"]
STATS["Analytics Model<br/>analytics_v2.py"]
end
BE --> AUTH
DE --> AUTH
WE --> AUTH
APIR --> SYNC
APIV --> SRV
SYNC --> RULES
ANA --> STATS
AUTH --> RULES
AUTH --> STATS
```

**Diagram sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L1-L301)
- [validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [auth.py](file://app/core/auth.py#L1-L317)
- [analytics.py](file://app/services/analytics.py#L1-L331)
- [analytics_v2.py](file://app/models/analytics_v2.py#L1-L375)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L1-L437)

## Core Components
- Zero-knowledge policy: Only attorney-created templates and rules are stored; document content and client data are processed ephemerally and not stored.
- Client-side validation engines: JavaScript-based engines in browser extension, desktop app, and Word add-in implement hierarchical validators and run entirely on-device.
- Backend rule distribution: Encrypted rule bundles are synced to clients via authenticated endpoints; validation results are stored as metadata only.
- Privacy-preserving analytics: Analytics capture metadata (document type, counts, rule IDs) without any content, with email subjects hashed.

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L22-L384)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L25-L337)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L1-L301)
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [analytics.py](file://app/services/analytics.py#L1-L331)
- [analytics_v2.py](file://app/models/analytics_v2.py#L1-L375)

## Architecture Overview
The system enforces zero-knowledge by:
- Separating “configuration” (templates, rules, metadata) from “client data” (document content, intake data).
- Distributing encrypted rule sets to clients and performing validation locally.
- Logging analytics with strict metadata-only policies and hashing of sensitive fields.

```mermaid
sequenceDiagram
participant Att as "Attorney Device"
participant Ext as "Client Engine<br/>validation_engine.js"
participant API as "Rules API<br/>validation_rules.py"
participant Sync as "Rules Sync<br/>validation_rules_sync.py"
participant DB as "Rules Model<br/>validation_rule_v2.py"
Att->>API : Request encrypted rules (authenticated)
API->>Sync : Build filtered rule set
Sync->>DB : Query active rules (level 1–5)
DB-->>Sync : Rules data
Sync->>Sync : Encrypt rules (Fernet)
Sync-->>API : Encrypted rules + metadata
API-->>Att : Encrypted rules bundle
Att->>Ext : Decrypt + Validate document locally
Ext-->>Att : Validation results (no upload)
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [auth.py](file://app/core/auth.py#L264-L291)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L45)

## Detailed Component Analysis

### Client-Side Validation Engines
Each client engine implements:
- Decryption of encrypted rule bundles (Fernet).
- Hierarchical filtering by practice area, specialization, document type, and jurisdiction.
- A suite of validators (e.g., required fields, jurisdiction, date format, party names, court information).
- Optional analytics logging with metadata only.

```mermaid
flowchart TD
Start(["Start"]) --> Decrypt["Decrypt rules (Fernet)"]
Decrypt --> Filter["Filter by context (level 1–5)"]
Filter --> Loop{"For each rule"}
Loop --> |Run| Validate["Validate document against rule"]
Validate --> Result{"Pass/Fail/Warning"}
Result --> |Pass| PassList["Add to passed list"]
Result --> |Fail| FailList["Add to failed list"]
Result --> |Warn| WarnList["Add to warnings list"]
PassList --> Next["Next rule"]
FailList --> Next
WarnList --> Next
Next --> Loop
Loop --> |Done| Stats["Compute stats + duration"]
Stats --> End(["Return results"])
```

**Diagram sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (word add-in)](file://client/word_addin/validation_engine.js#L1-L301)

### Backend Validation Engine
The server-side engine evaluates documents against configured rules. It supports multiple rule types (required fields, content checks, format checks, citations, length) and returns structured results with counts and durations.

```mermaid
flowchart TD
A["Input: document_text, rules[]"] --> Lower["Normalize text"]
Lower --> Lines["Split into lines"]
Lines --> ForEach["For each rule"]
ForEach --> Check["Check rule type"]
Check --> Violation{"Violation?"}
Violation --> |Yes| AppendErr["Append to errors/warnings/info"]
Violation --> |No| Next["Next rule"]
AppendErr --> Next
Next --> ForEach
ForEach --> Done["Compute totals + duration"]
Done --> Return["Return structured result"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)

### Rule Distribution and Synchronization
The backend:
- Filters rules by hierarchy levels and context.
- Encrypts rule bundles using Fernet before sending.
- Tracks sync operations and supports incremental updates by version.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Rules API"
participant Sync as "Rules Sync Service"
participant DB as "Rules Model"
participant Crypto as "Encryption"
Client->>API : POST /validation-rules/sync
API->>Sync : get_validation_rules(tenant, filters)
Sync->>DB : SELECT active rules (level 1–5)
DB-->>Sync : Rules[]
Sync->>Crypto : encrypt(JSON(rules))
Crypto-->>Sync : encrypted_rules
Sync-->>API : {rules, version, encrypted}
API-->>Client : encrypted_rules
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [auth.py](file://app/core/auth.py#L264-L291)

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [auth.py](file://app/core/auth.py#L254-L291)

### Privacy-Preserving Analytics
Analytics capture metadata only:
- Counts of errors/warnings/info.
- Rule IDs that failed.
- Client type/version and device/session identifiers.
- Email metadata (subject hashed, not raw).

```mermaid
classDiagram
class ValidationAnalytics {
+UUID id
+UUID tenant_id
+UUID user_id
+string document_type
+string practice_area
+string specialization
+string jurisdiction_state
+string jurisdiction_county
+bool validation_passed
+int errors_count
+int warnings_count
+int info_count
+int rules_checked
+int rules_passed
+int rules_failed
+int validation_duration_ms
+string client_type
+string client_version
+string device_id
+UUID session_id
+datetime validated_at
+bool content_uploaded
+to_dict()
}
class AnalyticsService {
+log_validation_event(...)
+get_validation_usage_stats(...)
+get_most_failed_rules(...)
+get_sync_history(...)
+get_compliance_issues(...)
}
AnalyticsService --> ValidationAnalytics : "creates"
```

**Diagram sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [analytics.py](file://app/services/analytics.py#L19-L331)

**Section sources**
- [analytics.py](file://app/services/analytics.py#L1-L331)
- [analytics_v2.py](file://app/models/analytics_v2.py#L1-L375)

### Cryptographic Principles and Secure Communication
- Rule encryption: Fernet-based symmetric encryption for rule bundles.
- API key management: Encrypted storage with validation and rate-limiting hooks.
- Zero-knowledge enforcement: Database constraints prevent storing document content; analytics models enforce metadata-only logging.

```mermaid
graph LR
K["Fernet Cipher"] --> E["encrypt_validation_rules()"]
K --> D["decrypt_validation_rules()"]
E --> Net["Network Transport"]
Net --> D
D --> Client["Client Decrypt + Validate"]
```

**Diagram sources**
- [auth.py](file://app/core/auth.py#L254-L291)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L45)

**Section sources**
- [auth.py](file://app/core/auth.py#L1-L317)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L304)

## Dependency Analysis
The system exhibits low coupling between client and server:
- Clients depend on encrypted rule bundles and local validators.
- Servers depend on rule models and encryption utilities.
- Analytics are decoupled from document content.

```mermaid
graph TB
CE["Client Engines"] --> ENC["Encryption (auth.py)"]
APIR["Rules API"] --> SYNC["Rules Sync"]
SYNC --> RM["Rules Model"]
APIV["Validation API"] --> VE["Validation Engine"]
ANA["Analytics Service"] --> AM["Analytics Model"]
ENC --> RM
ENC --> AM
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [analytics.py](file://app/services/analytics.py#L1-L331)
- [analytics_v2.py](file://app/models/analytics_v2.py#L1-L375)
- [auth.py](file://app/core/auth.py#L1-L317)

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [analytics.py](file://app/services/analytics.py#L1-L331)

## Performance Considerations
- Client-side validation eliminates network latency and reduces server load.
- Incremental sync by version minimizes bandwidth usage.
- Metadata-only analytics reduce storage and processing overhead.
- Regex-based validators are efficient but should avoid catastrophic backtracking; consider bounded lookahead and precompiled patterns.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and mitigations:
- Rule decryption failures: Verify encryption key alignment and correct base64 encoding/decoding.
- Empty or missing rules: Confirm tenant filters and rule activation; check sync logs.
- Analytics not recorded: Ensure analytics flag is enabled and client sends metadata only.
- Compliance violations: Review zero-knowledge constraints and hashing of sensitive fields.

**Section sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L33)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L170-L193)
- [analytics.py](file://app/services/analytics.py#L87-L117)
- [analytics_v2.py](file://app/models/analytics_v2.py#L49-L57)

## Conclusion
TrueVow DRAFT™ achieves zero-knowledge by storing only attorney-created templates and rules while processing document content and client data ephemerally. Client-side engines perform validation locally, encrypted rule bundles are distributed securely, and analytics are metadata-only with hashing of sensitive fields. This design preserves attorney-client privilege, satisfies compliance requirements, and enables scalable, privacy-preserving legal document validation.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Validation Pipeline Summary
- Client requests encrypted rules from authenticated endpoint.
- Client decrypts rules and filters by context.
- Client validates document locally and optionally logs metadata-only analytics.
- Server-side validation is available for batch or file-based workflows but remains zero-knowledge when used with ephemeral processing.

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)

### Secure Storage Mechanisms
- Rules and analytics models enforce zero-knowledge constraints via database checks and schema design.
- API keys are stored encrypted with hashed identifiers.
- Email subjects are hashed; document content is never stored.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)
- [analytics_v2.py](file://app/models/analytics_v2.py#L48-L71)
- [auth.py](file://app/core/auth.py#L97-L124)

### Threat Models and Mitigations
- Data-in-transit compromise: Mitigated by encrypted rule bundles and HTTPS.
- Data-at-rest compromise: Mitigated by encryption and zero-knowledge constraints.
- Client-side exposure: Mitigated by ephemeral processing and no persistent storage.
- Analytics leakage: Mitigated by metadata-only logging and hashing.

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L304)
- [analytics_v2.py](file://app/models/analytics_v2.py#L48-L71)

### Compliance Verification Procedures
- Audit rule selection and sync logs for tenant activity.
- Verify analytics models exclude document content and client data.
- Confirm encryption keys are rotated and access is restricted.

**Section sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L170-L193)
- [analytics.py](file://app/services/analytics.py#L119-L200)
- [auth.py](file://app/core/auth.py#L254-L291)