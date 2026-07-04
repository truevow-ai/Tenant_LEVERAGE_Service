# Zero-Knowledge Architecture

<cite>
**Referenced Files in This Document**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [auth.py](file://app/core/auth.py)
- [config.py](file://app/core/config.py)
- [security_middleware.py](file://app/core/security_middleware.py)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js)
- [VALIDATION_RESULTS_REPORT.md](file://VALIDATION_RESULTS_REPORT.md)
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
This document explains the zero-knowledge architecture of the TrueVow DRAFT™ Service. It demonstrates how client-side validation preserves attorney-client privilege by ensuring that document content remains on the attorney's device at all times. The system achieves this through:
- Separation of concerns: rule storage and document processing are strictly separated
- Encrypted rule synchronization: rules are transmitted securely and decrypted locally
- Ephemeral processing: document validation occurs in memory without persistent storage
- Strict privacy controls: analytics are metadata-only and never include document content

The goal is to provide a comprehensive, accessible explanation of how the system maintains zero-knowledge while delivering powerful compliance validation capabilities.

## Project Structure
The zero-knowledge architecture spans three layers:
- Server-side orchestration: secure rule synchronization and metadata handling
- Client-side execution: local validation engines across browser, desktop, and Office integrations
- Shared cryptographic foundation: encryption keys and policies

```mermaid
graph TB
subgraph "Server-Side"
API["Validation Rules API<br/>/api/v1/validation-rules/*"]
Sync["ValidationRulesSyncService<br/>get_validation_rules()"]
Auth["Auth & Encryption<br/>encrypt_validation_rules()"]
Config["Configuration<br/>RULES_ENCRYPTION_KEY"]
end
subgraph "Client-Side"
Browser["Browser Extension<br/>validation_engine.js"]
Desktop["Desktop App<br/>validation_engine.js"]
Word["Word Add-In<br/>validation_engine.js"]
end
API --> Sync
Sync --> Auth
Auth --> Config
API --> Browser
API --> Desktop
API --> Word
Browser --> |"Decrypt & Validate"| Browser
Desktop --> |"Decrypt & Validate"| Desktop
Word --> |"Decrypt & Validate"| Word
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [auth.py](file://app/core/auth.py#L264-L291)
- [config.py](file://app/core/config.py#L64-L66)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L23-L45)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L23-L45)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L23-L41)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L22-L200)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L25-L77)

## Core Components
- Validation Rules API: Securely exposes encrypted rule bundles to client devices
- Validation Rules Sync Service: Filters, aggregates, and encrypts rules before delivery
- Validation Engine: Executes validation logic against document text
- Client-Side Engines: Decrypt rules and validate documents locally
- Cryptographic Layer: Fernet-based encryption for rules and API keys
- Configuration & Security: Enforces zero-knowledge policies and request limits

Key outcomes:
- Document content is never uploaded to servers
- Only encrypted rules traverse the network
- Validation results are metadata-only and optionally stored
- Analytics are anonymized and content-free

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [auth.py](file://app/core/auth.py#L264-L291)
- [config.py](file://app/core/config.py#L64-L66)

## Architecture Overview
The zero-knowledge flow consists of two complementary approaches:
- Client-side validation (preferred): Rules are synced to the attorney’s device and validation runs locally
- Server-side validation (supported): Rules are fetched server-side and validation executes on the server

```mermaid
sequenceDiagram
participant Client as "Client Device"
participant API as "Validation Rules API"
participant Sync as "ValidationRulesSyncService"
participant Crypto as "Encryption Layer"
participant Engine as "Validation Engine"
Client->>API : "POST /api/v1/validation-rules/sync"<br/>with filters
API->>Sync : "get_validation_rules(filters)"
Sync->>Crypto : "encrypt_validation_rules(rules)"
Crypto-->>Sync : "encrypted_rules"
Sync-->>API : "rules + encrypted_rules + metadata"
API-->>Client : "encrypted rules bundle"
Client->>Engine : "decryptRules(encrypted_rules)"
Client->>Engine : "validateDocument(document_text, rules)"
Engine-->>Client : "validation results (metadata only)"
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L139)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L162-L169)
- [auth.py](file://app/core/auth.py#L264-L291)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

**Section sources**
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L25-L77)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L110-L180)

## Detailed Component Analysis

### Validation Rules API and Sync Service
- Purpose: Provide filtered, versioned, and encrypted rule bundles to clients
- Filtering: Practice area, specialization, document type, jurisdiction, and universal rules
- Encryption: Rules are serialized to JSON, then encrypted with Fernet before transmission
- Metadata: Includes counts, version, sync timing, and data size for observability

```mermaid
flowchart TD
Start(["Sync Request"]) --> BuildQuery["Build Query by Filters"]
BuildQuery --> FetchRules["Fetch Active Rules"]
FetchRules --> Deduplicate["Remove Duplicates"]
Deduplicate --> Serialize["Serialize Rules to JSON"]
Serialize --> Encrypt["Encrypt with Fernet"]
Encrypt --> Response["Return Encrypted Bundle + Metadata"]
Response --> End(["Client Receives Encrypted Rules"])
```

**Diagram sources**
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L74-L169)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L139)

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [auth.py](file://app/core/auth.py#L264-L291)

### Client-Side Validation Engines
- Browser Extension: Decrypts rules, filters by context, validates document, and logs metadata-only analytics
- Desktop App: Similar to browser but designed for offline use and file-based workflows
- Word Add-In: Integrates with Office.js to validate documents within Word

```mermaid
sequenceDiagram
participant Ext as "Client Engine"
participant Crypto as "Local Decryption"
participant Filter as "Context Filter"
participant V as "Validator"
Ext->>Crypto : "decryptRules(encrypted_rules)"
Crypto-->>Ext : "rules"
Ext->>Filter : "filterRulesByContext(rules, context)"
Filter-->>Ext : "applicable rules"
Ext->>V : "validateDocument(document_text, applicable_rules)"
V-->>Ext : "results (no content)"
Ext-->>Ext : "logValidationEvent(metadata only)"
```

**Diagram sources**
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L83-L215)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L1-L403)
- [validation_engine.js (desktop)](file://client/desktop_app/validation_engine.js#L1-L408)
- [validation_engine.js (word)](file://client/word_addin/validation_engine.js#L1-L301)

### Server-Side Validation (Supported Mode)
- Supported for environments requiring server-side processing
- Fetches rules via the same sync service, decrypts locally, validates, and returns results
- Still adheres to zero-knowledge by not persisting document content

```mermaid
sequenceDiagram
participant Caller as "Caller"
participant API as "Validation API"
participant Sync as "ValidationRulesSyncService"
participant Engine as "Validation Engine"
Caller->>API : "POST /api/v1/validation/validate"
API->>Sync : "get_validation_rules(filters)"
Sync-->>API : "rules"
API->>Engine : "validate_document(document_text, rules)"
Engine-->>API : "results"
API-->>Caller : "validation response (metadata only)"
```

**Diagram sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)

### Cryptographic Principles and Methods
- Encryption: Fernet (symmetric encryption) used for:
  - Validation rules during sync
  - API key storage and retrieval
- Key Management: Keys are configured via environment variables and computed at runtime
- Decryption: Performed locally on client devices after rules are received

```mermaid
classDiagram
class EncryptionLayer {
+encrypt_validation_rules(data) str
+decrypt_validation_rules(data) str
+get_rules_encryption_cipher() Fernet
}
class Config {
+RULES_ENCRYPTION_KEY : str
+rules_encryption_key_computed : str
}
EncryptionLayer --> Config : "uses key"
```

**Diagram sources**
- [auth.py](file://app/core/auth.py#L254-L291)
- [config.py](file://app/core/config.py#L64-L66)

**Section sources**
- [auth.py](file://app/core/auth.py#L254-L291)
- [config.py](file://app/core/config.py#L240-L259)

### Practical Zero-Knowledge Workflow Examples
- Example 1: Client-side validation in browser
  - Sync: POST /api/v1/validation-rules/sync with filters
  - Decrypt: Local decryption of encrypted rules
  - Validate: Run validation against document text
  - Results: Metadata-only results, optional analytics
- Example 2: Server-side validation for batch processing
  - Fetch rules via sync service
  - Validate server-side
  - Return metadata-only results

```mermaid
flowchart TD
A["Attorney initiates validation"] --> B["Client fetches encrypted rules"]
B --> C["Client decrypts rules locally"]
C --> D["Client validates document locally"]
D --> E["Client returns results (no content)"]
E --> F["Optional metadata analytics"]
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L145)
- [validation_engine.js (browser)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)

**Section sources**
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L83-L215)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L110-L180)

## Dependency Analysis
The zero-knowledge architecture relies on strict separation of responsibilities and secure defaults:
- API endpoints depend on the sync service and encryption utilities
- Client engines depend on local decryption and context filtering
- Configuration enforces zero-knowledge constraints and encryption keys
- Security middleware enforces request limits, sanitizes errors, and logs audit trails

```mermaid
graph TB
API["validation_rules.py"] --> Sync["validation_rules_sync.py"]
API --> Auth["auth.py"]
Sync --> Auth
API --> Sec["security_middleware.py"]
API --> Cfg["config.py"]
Client["Client Engines"] --> Auth
Client --> Cfg
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L139)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [auth.py](file://app/core/auth.py#L264-L291)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L331-L362)

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L331-L362)

## Performance Considerations
- Bandwidth efficiency: Incremental updates and versioning reduce unnecessary transfers
- Latency: Client-side validation eliminates network latency for validation execution
- Scalability: Server-side validation supports batch processing and centralized rule distribution
- Resource usage: Client engines operate in-memory; ensure adequate memory for large documents

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Invalid API key or authentication failures: Ensure X-API-Key or Authorization headers are present and valid
- Excessive request sizes: Respect endpoint-specific limits (e.g., validation-rules/sync max 1MB)
- Unexpected errors: Sanitized error responses prevent information leakage; check audit logs for details
- Zero-knowledge compliance checks: Health endpoints confirm zero-knowledge compliance; verify no document content endpoints exist

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L116-L184)
- [security_middleware.py](file://app/core/security_middleware.py#L190-L216)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L211-L223)
- [VALIDATION_RESULTS_REPORT.md](file://VALIDATION_RESULTS_REPORT.md#L392-L402)

## Conclusion
The TrueVow DRAFT™ Service achieves robust zero-knowledge architecture by:
- Keeping document content ephemeral and local
- Transmitting only encrypted rules to client devices
- Executing validation locally with metadata-only analytics
- Enforcing strict configuration and security policies

This design satisfies legal compliance requirements while enabling powerful, privacy-preserving validation capabilities across browsers, desktop applications, and Office integrations.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Zero-Knowledge Compliance Matrix
| Data Type | Storage Status | Reason | Legal Status |
|---|---|---|---|
| Templates | ✅ Stored | Attorney's work product | Work product doctrine |
| Validation Rules | ✅ Stored | Attorney's configuration | Not client data |
| Document Metadata | ✅ Stored | Metadata only | Not client data |
| Document Content | ❌ NOT stored | Client data (PII/PHI) | Privileged information |
| Client Data (Intake) | ❌ NOT stored | Client data (PII/PHI) | Privileged information |
| Validation Results | ✅ Stored | Not client data | Metadata only |
| Optional Storage | ✅ Stored (opt-in) | Attorney's choice | Attorney assumes risk |

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L302)

### Misconceptions About Zero-Knowledge Systems
- Misconception: “If I sync rules, the server knows my rules.”
  - Reality: Only encrypted rules are transmitted; decryption occurs locally.
- Misconception: “Server-side validation still leaks content.”
  - Reality: Document content is never persisted; results are metadata-only.
- Misconception: “Client-side validation is slower.”
  - Reality: Client-side validation is instant and avoids network overhead.

**Section sources**
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L340-L351)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L110-L180)

### Security Considerations and Best Practices
- Use encrypted rule synchronization and Fernet-based encryption
- Enforce strict request size limits and timeouts
- Sanitize error responses to prevent information disclosure
- Log audit entries with minimal identifying information
- Maintain zero-knowledge configuration checks at startup
- Prefer client-side validation for maximum privacy

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L116-L184)
- [security_middleware.py](file://app/core/security_middleware.py#L190-L249)
- [config.py](file://app/core/config.py#L331-L362)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L340-L351)