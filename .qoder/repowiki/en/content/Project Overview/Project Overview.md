# Project Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md)
- [DRAFT_CORRECTED_VALUE_PROPOSITION.md](file://docs/DRAFT_CORRECTED_VALUE_PROPOSITION.md)
- [DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md](file://docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md)
- [ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md)
- [DRAFT_ARCHITECTURE_COMPARISON.md](file://docs/DRAFT_ARCHITECTURE_COMPARISON.md)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js)
- [validation_engine.py (Server Engine)](file://app/services/validation_engine.py)
- [main.py](file://app/main.py)
- [router.py](file://app/api/v1/router.py)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts)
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
TrueVow DRAFT™ is a zero-knowledge legal document compliance validation platform designed to prevent legal malpractice by ensuring completed legal documents meet required fields, practice area standards, specialization requirements, document type rules, and jurisdiction-specific compliance. The service emphasizes client-side validation to maintain attorney-client privilege, with document content never leaving the attorney’s device. It provides a 5-level hierarchical validator system and operates under a separate service model with centralized rule management and tenant-specific customization.

Key value propositions:
- Zero-knowledge architecture: client-side validation keeps documents private and ephemeral.
- 5-level hierarchical validators: universal → practice area → specialization → document type → jurisdiction.
- Global template library with tenant rule customization for scalable, secure compliance.
- Prevents malpractice by flagging missing critical factors and enforcing pre-filing checklists.

**Section sources**
- [README.md](file://README.md#L10-L42)
- [DRAFT_CORRECTED_VALUE_PROPOSITION.md](file://docs/DRAFT_CORRECTED_VALUE_PROPOSITION.md#L24-L73)

## Project Structure
The DRAFT service is implemented as a separate FastAPI application with:
- API v1 endpoints for admin and tenant operations
- Client-side validation engines for browser extension, desktop app, and Word add-in
- A validation engine for server-side operations
- Configuration for SaaS Admin integration

```mermaid
graph TB
subgraph "DRAFT Service (Separate)"
A["FastAPI App<br/>app/main.py"]
B["API Router<br/>app/api/v1/router.py"]
C["Validation Engine<br/>app/services/validation_engine.py"]
D["Client Engines<br/>client/*/validation_engine.js"]
end
subgraph "External Integrations"
E["SaaS Admin<br/>config/saas-admin-api-config.ts"]
F["Tenant Apps<br/>via DRAFT API"]
end
A --> B
B --> C
D --> A
E --> A
F --> A
```

**Diagram sources**
- [main.py](file://app/main.py#L90-L130)
- [router.py](file://app/api/v1/router.py#L24-L84)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L4-L34)

**Section sources**
- [README.md](file://README.md#L64-L102)
- [router.py](file://app/api/v1/router.py#L24-L84)
- [main.py](file://app/main.py#L90-L130)

## Core Components
- Zero-knowledge architecture: document content is processed ephemerally; only encrypted rules and metadata are stored.
- 5-level hierarchical validators: universal, practice area, specialization, document type, and jurisdiction.
- Client-side validation engines: browser extension, desktop app, Word add-in, and email plugins.
- Server-side validation engine: pattern-based rule checking for server-side operations.
- SaaS Admin integration: admin endpoints for managing templates and generating compliance reports.
- Tenant rule management: tenant-specific rule customization and selection.

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L22-L107)
- [DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md](file://docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md#L258-L438)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L166)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L24-L34)

## Architecture Overview
The DRAFT service is a separate, centralized service that:
- Provides API endpoints for admin and tenant operations
- Synchronizes encrypted validation rules to client devices
- Executes client-side validation to maintain zero-knowledge
- Supports multiple client integrations (browser extension, desktop app, Word add-in, email plugins)

```mermaid
sequenceDiagram
participant TA as "Tenant App"
participant D as "DRAFT Service"
participant CE as "Client Engine<br/>(Browser/Extension)"
participant SA as "SaaS Admin"
TA->>D : "GET /api/v1/validation-rules"<br/>context : practice_area, specialization,<br/>document_type, jurisdiction
D-->>TA : "Encrypted validation rules"
TA->>CE : "Pass encrypted rules"
CE->>CE : "Decrypt rules locally"
CE->>CE : "Extract document content locally"
CE->>CE : "Run 5-level validation locally"
CE-->>TA : "Validation results (flags, missing fields)"
SA->>D : "Manage templates and rules via admin endpoints"
```

**Diagram sources**
- [README.md](file://README.md#L157-L184)
- [router.py](file://app/api/v1/router.py#L30-L52)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L24-L34)

**Section sources**
- [README.md](file://README.md#L45-L61)
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L25-L77)
- [ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md#L169-L196)

## Detailed Component Analysis

### Zero-Knowledge Validation Workflow
The zero-knowledge approach ensures document content is never uploaded or stored:
- Validation rules are synced securely and decrypted locally
- Document content is extracted and validated in memory only
- Results are computed locally; only metadata is optionally logged

```mermaid
flowchart TD
Start(["Start"]) --> Sync["Sync encrypted validation rules"]
Sync --> Decrypt["Decrypt rules locally"]
Decrypt --> Extract["Extract document content locally"]
Extract --> Validate["Run 5-level validation locally"]
Validate --> Results["Compute results locally"]
Results --> End(["End"])
```

**Diagram sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L110-L180)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L110-L180)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)

### 5-Level Hierarchical Validator System
The validator hierarchy enforces compliance progressively:
- Level 1: Universal validators (required fields, completeness, attorney review)
- Level 2: Practice area validators (e.g., personal injury, family law)
- Level 3: Specialization validators (e.g., car accidents, medical malpractice)
- Level 4: Document type validators (e.g., demand letters, pleadings)
- Level 5: Jurisdiction/court validators (state, county, court-specific rules)

```mermaid
flowchart TD
U["Universal Validators"] --> PA["Practice Area Validators"]
PA --> SP["Specialization Validators"]
SP --> DT["Document Type Validators"]
DT --> JC["Jurisdiction/Court Validators"]
```

**Diagram sources**
- [DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md](file://docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md#L258-L274)

**Section sources**
- [DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md](file://docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md#L258-L438)

### Client-Side Validation Engines
Multiple client integrations execute validation locally:
- Browser extension: validates documents opened in browsers
- Desktop app: validates local files offline
- Word add-in: validates documents within Microsoft Word
- Email plugins: validate attachments before sending

```mermaid
graph TB
BE["Browser Extension<br/>validation_engine.js"]
DA["Desktop App<br/>validation_engine.js"]
WA["Word Add-In<br/>validation_engine.js"]
EP["Email Plugin<br/>validation_engine.js"]
BE --> VR["Encrypted Rules"]
DA --> VR
WA --> VR
EP --> VR
```

**Diagram sources**
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L84)

**Section sources**
- [DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L81-L216)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L166)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L43-L166)

### Server-Side Validation Engine
The server-side engine performs pattern-based checks for server-side operations:
- Required field presence and pattern matching
- Content existence and keyword/phrases
- Format and citation checks
- Length constraints

```mermaid
flowchart TD
S["Server receives document + rules"] --> R["Iterate rules"]
R --> T["Route by rule type"]
T --> RF["Required field check"]
T --> CT["Content check"]
T --> FT["Format check"]
T --> CIT["Citation check"]
T --> LG["Length check"]
RF --> O["Aggregate violations"]
CT --> O
FT --> O
CIT --> O
LG --> O
O --> RES["Return structured results"]
```

**Diagram sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.py](file://app/services/validation_engine.py#L92-L344)

**Section sources**
- [validation_engine.py](file://app/services/validation_engine.py#L14-L344)

### SaaS Admin and Tenant Application Integration
- SaaS Admin manages global templates and generates compliance reports via admin endpoints
- Tenant applications consume DRAFT APIs to synchronize rules and run validations
- API configuration defines endpoint URLs and authentication

```mermaid
sequenceDiagram
participant SA as "SaaS Admin"
participant API as "DRAFT Admin API"
participant TA as "Tenant App"
participant D as "DRAFT Service"
SA->>API : "List/Create templates"
SA->>API : "Generate compliance reports"
TA->>D : "GET /api/v1/validation-rules"
D-->>TA : "Encrypted rules"
TA->>TA : "Run client-side validation"
```

**Diagram sources**
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L24-L34)
- [router.py](file://app/api/v1/router.py#L36-L52)

**Section sources**
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L4-L34)
- [router.py](file://app/api/v1/router.py#L36-L52)

### Transition from v1.0 Wrong Architecture to v2.0 Correct Architecture
- v1.0 wrong: centralized database with shared rules across tenants, SaaS Admin editing rules globally, law firms only viewing rules
- v2.0 correct: centralized template library (SaaS Admin) + tenant-specific rules (law firms), template inheritance, rule selection, email validation

```mermaid
graph LR
V1["v1.0 Wrong:<br/>Global rules, read-only tenants"] --> V2["v2.0 Correct:<br/>Global templates + tenant rules,<br/>inheritance + selection"]
```

**Diagram sources**
- [README.md](file://README.md#L24-L42)
- [ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md#L169-L196)

**Section sources**
- [README.md](file://README.md#L24-L42)
- [ARCHITECTURAL_ALIGNMENT_ANALYSIS.md](file://docs/ARCHITECTURAL_ALIGNMENT_ANALYSIS.md#L169-L196)

## Dependency Analysis
The DRAFT service depends on:
- FastAPI for routing and middleware
- Client-side engines for local validation
- SaaS Admin configuration for external integration
- PostgreSQL-backed centralized schema for rules and analytics

```mermaid
graph TB
M["app/main.py"] --> R["app/api/v1/router.py"]
R --> S["app/services/validation_engine.py"]
M --> C["client/*/validation_engine.js"]
M --> CFG["config/saas-admin-api-config.ts"]
```

**Diagram sources**
- [main.py](file://app/main.py#L90-L130)
- [router.py](file://app/api/v1/router.py#L24-L84)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L4-L34)

**Section sources**
- [main.py](file://app/main.py#L90-L130)
- [router.py](file://app/api/v1/router.py#L24-L84)
- [validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L43-L84)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L4-L34)

## Performance Considerations
- Client-side validation minimizes server load and latency
- Encrypted rule sync reduces bandwidth while maintaining security
- Ephemeral processing avoids persistent storage overhead
- Hierarchical validation prioritizes critical checks first

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Zero-knowledge compliance validation failures: verify encrypted rule decryption and local processing
- Validation rule mismatch: confirm context parameters (practice area, specialization, document type, jurisdiction)
- Client-side engine errors: check browser extension permissions and desktop app file access
- API authentication errors: ensure correct API key usage and endpoint configuration

**Section sources**
- [main.py](file://app/main.py#L42-L48)
- [validation_engine.js (Browser Extension)](file://client/browser_extension/validation_engine.js#L23-L33)
- [validation_engine.js (Desktop App)](file://client/desktop_app/validation_engine.js#L23-L33)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L8-L22)

## Conclusion
TrueVow DRAFT™ delivers a robust, zero-knowledge compliance validation platform that empowers attorneys to prevent malpractice through client-side validation. Its 5-level hierarchical validator system, combined with global template libraries and tenant-specific rule customization, ensures scalable, secure, and ethical compliance. The separate service model, centralized rule management, and strong privacy guarantees position DRAFT as a trusted, bar-compliant solution for modern legal workflows.

[No sources needed since this section summarizes without analyzing specific files]