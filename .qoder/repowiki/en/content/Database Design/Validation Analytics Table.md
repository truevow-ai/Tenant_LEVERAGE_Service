# Validation Analytics Table

<cite>
**Referenced Files in This Document**
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [email_validation.py](file://app/services/email_validation.py)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py)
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
This document provides comprehensive technical documentation for the validation_analytics table implementation within the TrueVow DRAFT™ Service. It focuses on the zero-knowledge architecture compliance ensuring no document content is stored, the comprehensive metadata collection system, email-specific metadata fields, client identification mechanisms, validation result aggregation, indexing strategy for compliance reporting and analytics queries, examples of analytics data structures, common query patterns, and the materialized view system for template inheritance statistics.

## Project Structure
The validation_analytics table is part of the Postgres draft schema and is supported by ORM models, services, and API endpoints. The system enforces zero-knowledge compliance through strict constraints and hashing of sensitive fields.

```mermaid
graph TB
subgraph "PostgreSQL Schema: draft"
VA["validation_analytics<br/>Primary Key: id<br/>Schema: draft"]
VR["validation_rules<br/>Template inheritance support"]
TV["template_inheritance_stats<br/>Materialized View"]
end
subgraph "Application Layer"
API["Email Validation API<br/>/email/* endpoints"]
SVC["EmailAttachmentValidationService"]
MODEL["ValidationAnalytics ORM Model"]
SYNC["ValidationRulesSyncService"]
end
API --> SVC
SVC --> MODEL
SVC --> SYNC
MODEL --> VA
VR --> TV
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L213-L290)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L327)
- [email_validation.py](file://app/services/email_validation.py#L18-L371)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L213-L290)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L175-L252)

## Core Components
The validation_analytics table captures metadata-only validation events with strong zero-knowledge guarantees:

- **Zero-Knowledge Compliance**: Enforced via `content_uploaded = FALSE` constraint and hashed email subjects
- **Validation Context**: Practice area, specialization, document type, jurisdiction
- **Validation Results**: Aggregated counts for errors, warnings, and info messages
- **Client Information**: Client type/version, device/session identifiers
- **Email-Specific Fields**: Message ID, hashed subject, attachment metadata
- **Indexing Strategy**: Optimized for tenant scoping, time-series analytics, and compliance reporting

Key constraints and indexes:
- `content_uploaded = FALSE` enforced by check constraint
- `source_type IN (...)` restricted to approved sources
- Composite indexes: `(tenant_id, validated_at)`, `(tenant_id, document_type)`
- Materialized view for template inheritance statistics

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L47-L71)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L268-L289)

## Architecture Overview
The system implements a zero-knowledge architecture where document content is never processed or stored server-side. Validation rules are synced to clients (browser extensions, desktop apps, Word add-ins) for local validation. Only metadata is logged to the validation_analytics table.

```mermaid
sequenceDiagram
participant Client as "Client Application"
participant API as "Email Validation API"
participant Service as "EmailAttachmentValidationService"
participant DB as "PostgreSQL draft.validation_analytics"
Client->>API : POST /email/validation-context
API->>Service : get_validation_context()
Service->>Service : Fetch validation rules (encrypted)
Service-->>API : Encrypted rules + context
API-->>Client : Rules + encryption info
Client->>Client : Download email attachment (encrypted)
Client->>Client : Decrypt rules locally
Client->>Client : Run validation engine locally
Client->>API : POST /email/validation-log
API->>Service : log_email_attachment_validation()
Service->>DB : Insert ValidationAnalytics record
DB-->>Service : Success
Service-->>API : Success
API-->>Client : {"success" : true}
Note over Client,DB : Only metadata logged<br/>No document content stored
```

**Diagram sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L212)
- [email_validation.py](file://app/services/email_validation.py#L43-L224)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

## Detailed Component Analysis

### ValidationAnalytics Model
The ORM model defines the validation_analytics table structure with comprehensive metadata fields and zero-knowledge compliance features.

```mermaid
classDiagram
class ValidationAnalytics {
+UUID id
+UUID tenant_id
+UUID user_id
+String practice_area
+String specialization
+String document_type
+String jurisdiction_state
+String jurisdiction_county
+String source_type
+Boolean validation_passed
+Integer errors_count
+Integer warnings_count
+Integer info_count
+UUID[] selected_rule_ids
+Integer rules_checked
+Integer rules_passed
+Integer rules_failed
+Integer validation_duration_ms
+BigInteger document_size_bytes
+String document_format
+String email_message_id
+String email_subject_hash
+String attachment_filename
+String attachment_mime_type
+BigInteger attachment_size_bytes
+String client_type
+String client_version
+String device_id
+UUID session_id
+DateTime validated_at
+Boolean content_uploaded
+String notes
+validation_pass_rate() float
+is_email_validation() bool
}
```

**Diagram sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

### Email Validation Integration
The email validation service handles client-side validation workflows and logs metadata-only events.

```mermaid
flowchart TD
Start([Email Validation Request]) --> FetchRules["Fetch Validation Rules"]
FetchRules --> ValidateLocally["Client Validates Locally"]
ValidateLocally --> HasErrors{"Validation Errors?"}
HasErrors --> |Yes| LogFailure["Log Failure Metadata"]
HasErrors --> |No| LogSuccess["Log Success Metadata"]
LogFailure --> HashSubject["Hash Email Subject"]
LogSuccess --> HashSubject
HashSubject --> StoreEvent["Store ValidationAnalytics Record"]
StoreEvent --> End([Complete])
```

**Diagram sources**
- [email_validation.py](file://app/services/email_validation.py#L107-L224)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L212)

**Section sources**
- [email_validation.py](file://app/services/email_validation.py#L107-L224)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L212)

### Analytics Data Structure Examples
The validation_analytics table stores the following categories of metadata:

**Basic Validation Metadata**
- `tenant_id`: Law firm tenant identifier
- `user_id`: Attorney/user identifier
- `document_type`: Document classification (e.g., "demand_letter")
- `practice_area`: Legal practice area (e.g., "personal_injury")
- `specialization`: Specialization within practice area
- `jurisdiction_state`: US state code (e.g., "AZ")
- `jurisdiction_county`: County name

**Validation Results**
- `validation_passed`: Boolean indicating overall pass/fail
- `errors_count`, `warnings_count`, `info_count`: Aggregated message counts
- `rules_checked`, `rules_passed`, `rules_failed`: Rule execution metrics
- `validation_duration_ms`: Processing time in milliseconds

**Client and Source Information**
- `source_type`: Origin of validation (browser_extension, desktop_app, word_addin, email_attachment, api)
- `client_type`, `client_version`: Client application metadata
- `device_id`, `session_id`: Device and session identifiers

**Email-Specific Metadata**
- `email_message_id`: Email message identifier
- `email_subject_hash`: SHA-256 hash of email subject (never raw subject)
- `attachment_filename`, `attachment_mime_type`, `attachment_size_bytes`: Attachment metadata

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L87-L304)

### Indexing Strategy for Compliance and Analytics
The validation_analytics table employs strategic indexing for optimal query performance:

**Single-Column Indexes**
- `tenant_id`: Tenant scoping and filtering
- `user_id`: User-level analytics
- `document_type`: Document classification analytics
- `practice_area`: Practice area distribution
- `validated_at`: Time-series analytics and trend analysis
- `source_type`: Source attribution
- `validation_passed`: Pass/fail analysis

**Composite Indexes**
- `(tenant_id, validated_at DESC)`: Efficient tenant time-series queries
- `(tenant_id, document_type)`: Tenant-document type analytics

**Email-Specific Indexes**
- Added via migration: `idx_analytics_source`, `idx_analytics_email_sender`

These indexes optimize common analytics queries for compliance reporting, usage tracking, and performance monitoring while maintaining zero-knowledge compliance.

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L59-L71)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L49-L62)

### Materialized View: Template Inheritance Statistics
The system includes a materialized view for tracking template inheritance patterns across tenants.

```mermaid
erDiagram
VALIDATION_RULES {
uuid id PK
boolean is_template
uuid inherited_from_template_id FK
uuid tenant_id
string template_name
string practice_area
string document_type
}
TEMPLATE_INHERITANCE_STATS {
uuid template_id FK
string template_name
string practice_area
string document_type
integer inheritance_count
integer total_inherited_rules
integer customized_count
timestamp last_inherited_at
}
VALIDATION_RULES ||--o{ VALIDATION_RULES : "inherits_from"
VALIDATION_RULES ||--o{ TEMPLATE_INHERITANCE_STATS : "aggregates"
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L351-L372)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L256-L283)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L347-L372)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L254-L283)

### Common Query Patterns
The validation_analytics table supports several common analytical queries:

**Tenant Usage Analytics**
- Count validations by tenant and time period
- Calculate pass rates and error distributions
- Track active tenants and usage trends

**Compliance Monitoring**
- Identify compliance issues (failed validations)
- Monitor rule failure patterns
- Track jurisdiction-specific compliance

**Performance Analytics**
- Average validation duration by source type
- Document type performance comparisons
- Client application performance metrics

**Email Validation Analytics**
- Email attachment validation trends
- Sender domain analysis
- Attachment type distribution

**Section sources**
- [admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L303)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L214-L316)

## Dependency Analysis
The validation_analytics table integrates with multiple system components:

```mermaid
graph TB
VA["validation_analytics"] --> API["Email Validation API"]
VA --> SVC["EmailAttachmentValidationService"]
VA --> SYNC["ValidationRulesSyncService"]
VA --> MODEL["ValidationAnalytics Model"]
VA --> TV["template_inheritance_stats MV"]
SVC --> MODEL
API --> SVC
SYNC --> VR["validation_rules"]
VR --> TV
```

**Diagram sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L212)
- [email_validation.py](file://app/services/email_validation.py#L18-L371)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L347-L372)

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L212)
- [email_validation.py](file://app/services/email_validation.py#L18-L371)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L295)

## Performance Considerations
The validation_analytics table is optimized for high-performance analytics:

- **Zero-knowledge design**: Minimal storage footprint with only metadata
- **Strategic indexing**: Optimized for common analytical queries
- **Materialized views**: Pre-computed statistics for template inheritance
- **Constraint enforcement**: Prevents data leakage and maintains data integrity
- **Time-series optimization**: Composite indexes for efficient temporal queries

Performance optimization techniques include:
- Using composite indexes for tenant-scoped queries
- Leveraging materialized views for expensive aggregations
- Implementing check constraints to prevent invalid data
- Hashing sensitive fields (email subjects) for privacy

## Troubleshooting Guide
Common issues and resolutions for validation_analytics:

**Zero-Knowledge Compliance Issues**
- Verify `content_uploaded` remains `FALSE` for all records
- Ensure email subjects are hashed (not raw) in analytics
- Confirm no document content appears in notes fields

**Index Performance Problems**
- Monitor slow queries on tenant-scoped analytics
- Verify composite indexes are being utilized
- Check for missing indexes on frequently filtered columns

**Email Validation Logging Failures**
- Validate email metadata is properly formatted
- Ensure subject hashing occurs before insertion
- Check for proper client information in log requests

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L49-L57)
- [email_validation.py](file://app/services/email_validation.py#L358-L370)

## Conclusion
The validation_analytics table implementation provides a robust, zero-knowledge architecture for legal document validation analytics. By storing only metadata and enforcing strict privacy controls, the system enables comprehensive compliance monitoring while protecting sensitive legal information. The strategic indexing, materialized views, and well-defined query patterns support efficient analytics and reporting for law firms and SaaS administrators.