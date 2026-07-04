# Data Flow Architecture

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py)
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py)
- [app/services/validation_engine.py](file://app/services/validation_engine.py)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [database/schemas/draft.sql](file://database/schemas/draft.sql)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js)
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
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
This document describes the complete data flow architecture for the TrueVow DRAFT™ Service, focusing on the zero-knowledge design that ensures sensitive document content never leaves client applications. It covers the end-to-end pathway from client-side validation through server-side rule synchronization, the hierarchical validation pipeline, caching and synchronization strategies, and privacy-preserving techniques including encryption at rest and in transit. Sequence diagrams illustrate typical validation workflows across different document types and jurisdictions.

## Project Structure
The system is organized around:
- FastAPI application entry point and middleware
- API routers and endpoints for validation, rule synchronization, and tenant rule management
- Services for validation engines and rule synchronization
- SQLAlchemy models for validation rules and supporting entities
- Client-side validation engines for browser extension and desktop app
- Database schema enforcing zero-knowledge constraints

```mermaid
graph TB
subgraph "Server"
A["app/main.py"]
B["app/api/v1/router.py"]
C["app/api/v1/endpoints/validation_rules.py"]
D["app/api/v1/endpoints/validation.py"]
E["app/api/v1/endpoints/tenant_rules.py"]
F["app/services/validation_engine.py"]
G["app/services/validation_rules_sync.py"]
H["app/models/validation_rule_v2.py"]
I["app/core/security_middleware.py"]
J["database/schemas/draft.sql"]
end
subgraph "Clients"
K["client/browser_extension/validation_engine.js"]
L["client/desktop_app/validation_engine.js"]
end
K --> C
L --> C
C --> G
G --> H
G --> J
D --> F
D --> G
A --> I
B --> C
B --> D
B --> E
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/api/v1/endpoints/tenant_rules.py](file://app/api/v1/endpoints/tenant_rules.py#L1-L302)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/api/v1/router.py](file://app/api/v1/router.py#L1-L84)

## Core Components
- Zero-knowledge enforcement: The system enforces that document content and client data are never stored; only validation rules, templates, and metadata are persisted.
- Client-side validation: Validation engines in browser extension and desktop app perform rule-based checks locally using decrypted rules synced from the server.
- Server-side rule synchronization: The ValidationRulesSyncService aggregates active rules by hierarchy and filters, encrypts them, and logs sync operations.
- Validation pipeline: The ValidationEngine executes rule checks against document text and aggregates results.
- Security middleware: Enforces request size limits, sanitizes errors, and logs audit entries.

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)

## Architecture Overview
The architecture follows a zero-knowledge model:
- Clients request encrypted validation rules from the server.
- Clients decrypt and filter rules locally based on document context.
- Clients validate documents against the filtered rules and optionally log analytics metadata.
- Server endpoints support both client-side zero-knowledge validation and optional server-side validation.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation Rules API"
participant Sync as "ValidationRulesSyncService"
participant DB as "PostgreSQL (draft schema)"
participant Engine as "Client Validation Engine"
Client->>API : "GET /validation-rules/sync"
API->>Sync : "get_validation_rules()"
Sync->>DB : "Query active rules by filters"
DB-->>Sync : "Rules rows"
Sync-->>API : "Encrypted rules + metadata"
API-->>Client : "Encrypted rules payload"
Client->>Engine : "Decrypt + filter rules"
Client->>Engine : "validateDocument(document, rules, context)"
Engine-->>Client : "Validation results"
```

**Diagram sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L27-L88)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)

## Detailed Component Analysis

### Validation Pipeline Architecture
The validation pipeline consists of:
- Rule loading and filtering: Server-side service loads active rules and filters by practice area, specialization, document type, and jurisdiction. Clients further filter rules by context.
- Template inheritance resolution: Rules can be inherited from global templates; the model tracks inheritance relationships and customization flags.
- Result aggregation: The engine aggregates errors, warnings, and informational messages, along with counts and timing.

```mermaid
flowchart TD
Start(["Start Validation"]) --> Load["Load Active Rules<br/>from DB"]
Load --> Filter["Filter by Context<br/>(Level 1..5)"]
Filter --> Decrypt["Decrypt Rules (Client)"]
Decrypt --> Validate["Execute Rule Checks"]
Validate --> Aggregate["Aggregate Results<br/>(errors/warnings/info)"]
Aggregate --> Stats["Compute Counts & Duration"]
Stats --> End(["Return Results"])
```

**Diagram sources**
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L74-L136)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

**Section sources**
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L345)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)

### Rule Loading and Template Inheritance Resolution
- Global templates: Managed by SaaS Admin; marked with is_template = TRUE and tenant_id = NULL.
- Tenant-specific rules: Scoped to tenant with is_template = FALSE and tenant_id set.
- Inheritance: Tenant rules can inherit from global templates; the service checks for existing inherited rules and supports customization tracking.

```mermaid
classDiagram
class ValidationRule {
+id : UUID
+tenant_id : UUID?
+is_template : bool
+inherited_from_template_id : UUID?
+is_customized : bool
+validator_level : int
+validator_name : string
+validator_type : string
+practice_area : string?
+specialization : string?
+document_type : string?
+jurisdiction_state : string?
+validator_config : dict
+severity : string
+is_active : bool
+version : int
+to_dict()
}
class ValidationRulesSyncService {
+get_validation_rules(...)
+check_for_updates(...)
+get_rule_by_id(...)
}
ValidationRulesSyncService --> ValidationRule : "queries"
ValidationRule <|-- ValidationRule : "inherited_from_template (relationship)"
```

**Diagram sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)

**Section sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

### Data Transformation Between Validation Stages
- From database to client: Rules are serialized to JSON, encrypted, and transmitted to clients. Clients decrypt and convert to engine-ready structures.
- From engine to client: Validation results are aggregated into a structured response with counts and severity classifications.
- From client to server (optional): Analytics metadata may be logged to the server for compliance monitoring.

```mermaid
sequenceDiagram
participant DB as "DB"
participant Sync as "Sync Service"
participant Client as "Client"
participant Engine as "Validation Engine"
DB-->>Sync : "Rules rows"
Sync->>Sync : "Serialize + Encrypt"
Sync-->>Client : "Encrypted rules"
Client->>Client : "Decrypt + Filter"
Client->>Engine : "validateDocument(text, rules)"
Engine-->>Client : "Results (counts, messages)"
```

**Diagram sources**
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L162-L201)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)

**Section sources**
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L162-L201)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)

### Caching Strategies for Rule Templates
- Version control: Rules include a version field; clients compare versions to detect updates.
- Incremental sync: The service supports checking for updates since a given version and returning only changed rules.
- Sync logging: Each sync operation is logged with metadata for auditing and conflict resolution.

```mermaid
flowchart TD
A["Client has rules_version V"] --> B["GET /validation-rules/check-updates"]
B --> C{"Updated rules?"}
C --> |No| D["Skip sync"]
C --> |Yes| E["GET /validation-rules/sync (incremental)"]
E --> F["Decrypt + Apply"]
```

**Diagram sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L171-L209)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L294)

**Section sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L171-L209)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L294)

### Synchronization Mechanisms Between Global and Tenant Rules
- Global templates: Managed by SaaS Admin; available for inheritance by all tenants.
- Tenant rules: Created and maintained by law firms; can inherit from templates and be customized.
- Inheritance status: The service checks whether a tenant has already inherited a template and prevents duplicate inheritance.

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant DB as "DB"
participant Tenant as "Tenant App"
participant TS as "TemplateInheritanceService"
Admin->>DB : "Create Global Template"
Tenant->>TS : "Browse Templates"
TS->>DB : "List active global templates"
DB-->>TS : "Templates"
Tenant->>TS : "Inherit Template"
TS->>DB : "Check existing inheritance"
TS->>DB : "Insert tenant rule (inherited)"
DB-->>TS : "Success"
```

**Diagram sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L676-L745)

**Section sources**
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L669-L745)

### Typical Validation Workflows (Sequence Diagrams)

#### Browser Extension Validation Workflow
```mermaid
sequenceDiagram
participant Ext as "Browser Extension"
participant API as "Validation Rules API"
participant Sync as "ValidationRulesSyncService"
participant DB as "PostgreSQL"
participant Engine as "Client Validation Engine"
Ext->>API : "GET /validation-rules/sync"
API->>Sync : "get_validation_rules()"
Sync->>DB : "Query active rules"
DB-->>Sync : "Rules"
Sync-->>API : "Encrypted rules"
API-->>Ext : "Encrypted rules"
Ext->>Engine : "decryptRules()"
Ext->>Engine : "validateDocument(text, rules, context)"
Engine-->>Ext : "results"
Ext->>Ext : "logValidationEvent(metadata)"
```

**Diagram sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L23-L84)

#### Desktop App Validation Workflow
```mermaid
sequenceDiagram
participant Desk as "Desktop App"
participant API as "Validation Rules API"
participant Sync as "ValidationRulesSyncService"
participant DB as "PostgreSQL"
participant Engine as "Client Validation Engine"
Desk->>API : "GET /validation-rules/sync"
API->>Sync : "get_validation_rules()"
Sync->>DB : "Query active rules"
DB-->>Sync : "Rules"
Sync-->>API : "Encrypted rules"
API-->>Desk : "Encrypted rules"
Desk->>Engine : "decryptRules()"
Desk->>Engine : "validateDocument(text, rules, context)"
Engine-->>Desk : "results"
Desk->>Desk : "logValidationEvent(metadata)"
```

**Diagram sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L23-L84)

#### Server-Side Validation Workflow
```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation API"
participant Sync as "ValidationRulesSyncService"
participant DB as "PostgreSQL"
participant Engine as "ValidationEngine"
Client->>API : "POST /validation/validate"
API->>Sync : "get_validation_rules()"
Sync->>DB : "Query active rules"
DB-->>Sync : "Rules"
Sync-->>API : "Rules"
API->>Engine : "validate_document(text, rules)"
Engine-->>API : "results"
API-->>Client : "ValidationResponse"
```

**Diagram sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L89)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

### Data Privacy Preservation and Compliance
- Zero-knowledge architecture: Document content and client data are processed ephemerally; only templates, rules, and metadata are stored.
- Encryption at rest: Database stores encrypted API keys and encrypted rule payloads; encryption utilities are used for rule transport.
- Encryption in transit: HTTPS/TLS is enforced by middleware and deployment; client-side decryption occurs locally.
- Compliance: The system aligns with attorney-client privilege and ABA Model Rules by ensuring no document content is stored server-side.

**Section sources**
- [docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L287-L321)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L383-L388)

## Dependency Analysis
The system exhibits clear separation of concerns:
- API layer depends on services for business logic.
- Services depend on models and database sessions.
- Models encapsulate schema and constraints.
- Clients depend on server endpoints for rule synchronization.

```mermaid
graph LR
APIVR["validation_rules.py"] --> SRVSYNC["validation_rules_sync.py"]
APISERV["validation.py"] --> SRVSYNC
APISERV --> SRVENG["validation_engine.py"]
SRVSYNC --> MODEL["validation_rule_v2.py"]
MODEL --> DB["draft.sql"]
SEC["security_middleware.py"] --> APIVR
SEC --> APISERV
```

**Diagram sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)

**Section sources**
- [app/api/v1/endpoints/validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [database/schemas/draft.sql](file://database/schemas/draft.sql#L1-L458)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)

## Performance Considerations
- Client-side validation: Executes locally, minimizing server load and latency.
- Rule filtering: Hierarchical filtering reduces the number of rules evaluated per validation.
- Incremental sync: Clients only fetch updated rules, reducing bandwidth and CPU usage.
- Request size limits: Middleware enforces maximum request sizes to prevent abuse and ensure responsiveness.
- Audit logging: Structured audit entries enable monitoring without impacting validation performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Validation failures: The server-side validation endpoint returns sanitized error responses with request IDs for traceability.
- Rule sync issues: The sync service logs sync operations and versions; clients can check for updates and retry.
- Security middleware: Sanitizes errors and logs audit entries; inspect logs for request IDs to diagnose issues.

**Section sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L168-L174)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L171-L192)

## Conclusion
The TrueVow DRAFT™ Service implements a robust zero-knowledge architecture where sensitive document content remains on client devices. The data flow emphasizes secure rule synchronization, client-side validation, and strict privacy controls. The hierarchical validation pipeline, template inheritance, and incremental sync mechanisms collectively ensure scalability, compliance, and attorney-client privilege alignment.