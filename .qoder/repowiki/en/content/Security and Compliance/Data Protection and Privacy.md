# Data Protection and Privacy

<cite>
**Referenced Files in This Document**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md)
- [DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md)
- [security_middleware.py](file://app/core/security_middleware.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [analytics.py](file://app/services/analytics.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [router.py](file://app/api/v1/router.py)
- [config.py](file://app/core/config.py)
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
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
This document provides comprehensive data protection and privacy guidance for the TrueVow DRAFT™ Service. It explains how the zero-knowledge architecture preserves attorney-client privilege and prevents collection of confidential client data, while enabling privacy-preserving analytics and compliance monitoring. It also documents data handling policies for validation rules, compliance analytics, and user interactions; outlines data retention and lifecycle management; addresses data subject rights; and describes data processing agreements, vendor management, and breach notification procedures.

## Project Structure
The DRAFT Service is organized around:
- Zero-knowledge architecture documentation and legal compliance framework
- API endpoints for validation and rule synchronization
- Models and services for analytics and rule management
- Security middleware for authentication, authorization, audit logging, and request sanitization
- Configuration management for encryption keys, analytics, and compliance monitoring

```mermaid
graph TB
subgraph "Documentation"
ZKA["Zero-Knowledge Architecture<br/>docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md"]
LCF["Legal & Compliance Framework<br/>docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md"]
end
subgraph "API Layer"
VR["Validation Rules Endpoints<br/>app/api/v1/endpoints/validation_rules.py"]
VAL["Validation Endpoints<br/>app/api/v1/endpoints/validation.py"]
ADMIN["Admin Analytics Endpoints<br/>app/api/v1/endpoints/admin_analytics.py"]
ROUTER["API Router<br/>app/api/v1/router.py"]
end
subgraph "Services"
VRS["Validation Rules Sync Service<br/>app/services/validation_rules_sync.py"]
ANA["Analytics Service<br/>app/services/analytics.py"]
end
subgraph "Models"
VRM["Validation Rule Model<br/>app/models/validation_rule_v2.py"]
ANAM["Analytics Model<br/>app/models/analytics_v2.py"]
end
subgraph "Core"
SEC["Security Middleware<br/>app/core/security_middleware.py"]
CFG["Configuration<br/>app/core/config.py"]
end
ZKA --> VR
LCF --> VR
VR --> VRS
VAL --> ANA
ADMIN --> ANA
VRS --> VRM
ANA --> ANAM
VR --> SEC
VAL --> SEC
ADMIN --> SEC
ROUTER --> VR
ROUTER --> VAL
ROUTER --> ADMIN
SEC --> CFG
```

**Diagram sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L1-L670)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L1-L224)
- [validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L1-L303)
- [router.py](file://app/api/v1/router.py#L1-L84)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [analytics.py](file://app/services/analytics.py#L1-L331)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [analytics_v2.py](file://app/models/analytics_v2.py#L1-L375)
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [config.py](file://app/core/config.py#L1-L367)

**Section sources**
- [router.py](file://app/api/v1/router.py#L1-L84)
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L1-L418)
- [DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L1-L670)

## Core Components
- Zero-knowledge architecture: document content is processed ephemerally and not stored; only metadata and validation outcomes are retained.
- Validation rules management: attorney-configured rules are stored securely and synced to clients for local validation.
- Analytics and compliance monitoring: privacy-preserving analytics track validation usage and outcomes without capturing document content.
- Security middleware: enforces authentication, authorization, audit logging, request size limits, timeouts, and error sanitization.
- Configuration: manages encryption keys, analytics enablement, rate limiting, and compliance monitoring settings.

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L22-L418)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L59-L112)

## Architecture Overview
The DRAFT Service adheres to a zero-knowledge design:
- Document content is never stored; it is processed in memory and cleared after processing.
- Validation rules are stored and synced to clients for client-side validation.
- Analytics capture metadata-only metrics for compliance and usage insights.
- Security middleware ensures authenticated access, audit logging, and sanitized error responses.

```mermaid
sequenceDiagram
participant Client as "Client Device"
participant API as "Validation Rules Endpoint"
participant Sync as "Validation Rules Sync Service"
participant DB as "Database"
participant Sec as "Security Middleware"
Client->>Sec : "Request with API key"
Sec->>API : "Dispatch request"
API->>Sync : "get_validation_rules()"
Sync->>DB : "Query active rules (tenant-scoped)"
DB-->>Sync : "Rules data"
Sync-->>API : "Encrypted rules payload"
API-->>Client : "Encrypted rules (client-side validation)"
Note over Client,DB : "Document content never reaches server"
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L110-L199)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

## Detailed Component Analysis

### Zero-Knowledge Architecture and Data Minimization
- Document content and client data are processed ephemerally and not stored.
- Only metadata (e.g., validation status, rule counts, timestamps) is persisted.
- Email-related metadata is hashed (e.g., email subject hash) to avoid storing raw content.

```mermaid
flowchart TD
Start(["Document Validation Request"]) --> FetchRules["Fetch Validation Rules (Stored)"]
FetchRules --> Validate["Validate in Memory (Ephemeral)"]
Validate --> Results["Return Validation Results"]
Results --> StoreMeta["Store Metadata Only (ValidationAnalytics)"]
StoreMeta --> End(["Processing Complete"])
```

**Diagram sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L160-L199)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L22-L303)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)

### Validation Rules Management and Storage Restriction
- Rules are stored securely with tenant scoping and template inheritance.
- Sync endpoint returns encrypted rules for client-side validation.
- Version control and incremental updates reduce bandwidth and improve reliability.

```mermaid
classDiagram
class ValidationRule {
+id : UUID
+tenant_id : UUID?
+is_template : bool
+validator_level : int
+validator_config : dict
+is_active : bool
+version : int
}
class ValidationRulesSyncService {
+get_validation_rules(...)
+check_for_updates(...)
+get_rule_by_id(...)
}
ValidationRulesSyncService --> ValidationRule : "queries"
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

### Privacy-Preserving Analytics and Compliance Monitoring
- Analytics models enforce zero-knowledge constraints (e.g., content_uploaded must be false).
- Analytics service logs metadata-only events and computes usage statistics without exposing document content.
- Admin analytics endpoints aggregate compliance metrics across tenants for oversight.

```mermaid
sequenceDiagram
participant Client as "Client Device"
participant Val as "Validation Endpoint"
participant AnaSvc as "Analytics Service"
participant AnaModel as "ValidationAnalytics Model"
participant DB as "Database"
Client->>Val : "Validate document"
Val->>AnaSvc : "log_validation_event(metadata)"
AnaSvc->>AnaModel : "Create record (metadata only)"
AnaModel->>DB : "Persist metadata"
DB-->>AnaSvc : "Success"
AnaSvc-->>Val : "Event logged"
```

**Diagram sources**
- [analytics.py](file://app/services/analytics.py#L38-L117)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L173)

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)
- [analytics.py](file://app/services/analytics.py#L19-L117)
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)

### Security Middleware and Audit Logging
- Enforces X-API-Key and Authorization header compatibility, UUID validation, request size limits, timeouts, and error sanitization.
- Logs audit entries with request metadata, tenant identifiers, and sanitized error details.
- Adds security headers to responses and supports rate-limit headers.

```mermaid
flowchart TD
Req["Incoming Request"] --> Auth["Extract API Key"]
Auth --> Size["Validate Request Size"]
Size --> Timeout["Apply Timeout"]
Timeout --> Dispatch["Dispatch to Handler"]
Dispatch --> Audit["Log Audit Entry"]
Audit --> Resp["Return Response with Security Headers"]
```

**Diagram sources**
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

### Data Handling Policies
- Data minimization: only metadata and encrypted rule sets are transmitted and stored.
- Purpose limitation: rules and analytics serve compliance and operational purposes only.
- Storage restriction: document content and raw personal data are not stored; hashing is applied to email metadata.

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L481-L501)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)

### Data Retention and Lifecycle Management
- Document retention: attorneys are responsible for maintaining their own records per state bar requirements; optional storage is available at attorney discretion.
- Rule template retention: templates and tenant-specific rules are retained with version control and archival.
- Analytics data lifecycle: metadata is stored for analytics and compliance reporting; lifecycle governed by configuration flags and administrative controls.

**Section sources**
- [DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L503-L510)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L334-L342)
- [config.py](file://app/core/config.py#L95-L106)

### Data Subject Rights
- Access requests: attorneys can retrieve validation metadata and analytics via admin endpoints.
- Rectification: attorneys can update templates and rules; validation outcomes are metadata-only and not editable.
- Erasure: document content is not stored; attorneys may delete stored documents per their retention policy.
- Portability: encrypted rule sets can be exported and used across compatible clients.

**Section sources**
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)

### Data Processing Agreements and Third-Party Vendor Management
- API keys are hashed (not encrypted) and scoped to access levels (tenant, admin, external).
- Access controls restrict rule retrieval and analytics access to authorized tenants and administrators.
- External integrations are restricted to allowed URLs; SSRF prevention mitigates risks.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [security_middleware.py](file://app/core/security_middleware.py#L428-L472)

### Privacy Impact Assessment and Breach Notification
- Privacy impact assessment: zero-knowledge architecture minimizes privacy risks; ongoing assessments should evaluate rule sync, analytics, and audit logging.
- Breach notification: security middleware sanitizes errors and logs incidents; breach procedures should follow organizational policies and regulatory timelines.

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L123-L183)

### International Data Transfer and Cross-Border Handling
- Encryption keys and rule encryption are managed via configuration; ensure compliance with data transfer restrictions and encryption standards.
- External integrations are restricted to allowed URLs; verify cross-border data transfers align with applicable regulations.

**Section sources**
- [config.py](file://app/core/config.py#L59-L66)
- [security_middleware.py](file://app/core/security_middleware.py#L428-L472)

### Secure Deletion, Anonymization, and Privacy-Enhancing Technologies
- Secure deletion: document content is processed in-memory and cleared after processing; no persistent storage occurs.
- Anonymization: email metadata is hashed (e.g., SHA-256) to avoid storing raw subjects.
- Privacy-enhancing technologies: TLS 1.3 for transport encryption, AES-256-GCM for at-rest encryption, and encrypted rule sync.

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L152-L157)
- [analytics_v2.py](file://app/models/analytics_v2.py#L226-L248)
- [config.py](file://app/core/config.py#L59-L66)

### Compliance with Privacy Regulations
- GDPR: Lawful basis for processing is contract performance; data minimization and storage restriction are embedded; data subject rights are supported via metadata access.
- CCPA: Opt-out mechanisms and access rights are supported; only metadata is processed and stored.
- State-specific privacy laws: attorneys remain responsible for compliance; service provides tools and metadata for auditability.

**Section sources**
- [DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md](file://docs/DRAFT_LEGAL_COMPLIANCE_FRAMEWORK.md#L479-L510)

## Dependency Analysis
The system’s privacy posture relies on tight coupling between:
- Zero-knowledge architecture and analytics models
- Rule management and encryption keys
- Security middleware and audit logging
- Configuration and compliance monitoring

```mermaid
graph TB
ZK["Zero-Knowledge Principles"] --> ANAM["Analytics Model Constraints"]
ZK --> VRM["Rule Storage & Sync"]
VRM --> ENC["Encryption Keys"]
SEC["Security Middleware"] --> AUD["Audit Logging"]
CFG["Configuration"] --> SEC
CFG --> ENC
CFG --> ANA["Analytics Enablement"]
```

**Diagram sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L303)
- [analytics_v2.py](file://app/models/analytics_v2.py#L47-L71)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L59-L112)

**Section sources**
- [DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md](file://docs/DRAFT_ZERO_KNOWLEDGE_ARCHITECTURE.md#L292-L303)
- [analytics_v2.py](file://app/models/analytics_v2.py#L47-L71)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [config.py](file://app/core/config.py#L59-L112)

## Performance Considerations
- Ephemeral processing reduces storage overhead and latency.
- Encrypted rule sync minimizes bandwidth while ensuring secure distribution.
- Analytics batching and configurable flush intervals balance performance and observability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Unexpected errors: security middleware sanitizes error messages and logs internal details for diagnostics without exposing sensitive information.
- Audit trails: use audit log entries to investigate anomalies; ensure request IDs are propagated for correlation.
- Compliance monitoring: leverage admin analytics to identify trends and potential compliance gaps.

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L123-L183)
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)

## Conclusion
The TrueVow DRAFT™ Service embeds privacy-by-design principles through a zero-knowledge architecture that prevents collection of confidential client data, combined with privacy-preserving analytics and robust security controls. The system’s configuration, encryption keys, and audit logging further strengthen data protection and compliance readiness. Attorneys retain responsibility for document retention and compliance with applicable regulations, while the service provides secure, metadata-driven tools for validation and oversight.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- API health checks confirm zero-knowledge compliance and service status.
- Configuration flags enable/disable analytics and compliance monitoring to align with organizational policies.

**Section sources**
- [router.py](file://app/api/v1/router.py#L72-L82)
- [config.py](file://app/core/config.py#L95-L106)