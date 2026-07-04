# Email Validation Endpoints

<cite>
**Referenced Files in This Document**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py)
- [email_validation.py](file://app/services/email_validation.py)
- [router.py](file://app/api/v1/router.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [security_middleware.py](file://app/core/security_middleware.py)
- [auth.py](file://app/core/auth.py)
- [DRAFT_EMAIL_INTEGRATION_PROPOSAL.md](file://docs/architecture/integration/DRAFT_EMAIL_INTEGRATION_PROPOSAL.md)
- [test_draft_validation.py](file://test_draft_validation.py)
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
This document provides comprehensive API documentation for email validation endpoints. It covers HTTP methods, URL patterns, request/response schemas, parameter specifications, and workflows for:
- Attachment validation context retrieval
- Email compliance checking
- Validation logging and analytics
- Integration patterns for Outlook, Gmail, and other email clients
- Security and privacy considerations aligned with zero-knowledge architecture
- Error handling for malformed emails and validation failures

The system enforces strict privacy by design: validation rules are delivered securely to clients, attachments are processed client-side, and only privacy-preserving metadata is logged server-side.

## Project Structure
The email validation feature is implemented as part of the FastAPI application under the v1 API namespace. The endpoints are grouped under the “email-validation” tag and routed via the main API router.

```mermaid
graph TB
subgraph "API Layer"
Router["API Router<br/>app/api/v1/router.py"]
EmailEndpoints["Email Validation Endpoints<br/>app/api/v1/endpoints/email_validation.py"]
end
subgraph "Service Layer"
EmailService["EmailAttachmentValidationService<br/>app/services/email_validation.py"]
RulesSync["ValidationRulesSyncService<br/>app/services/validation_rules_sync.py"]
end
subgraph "Domain Models"
ValidationRule["ValidationRule Model<br/>app/models/validation_rule_v2.py"]
Analytics["ValidationAnalytics Model<br/>app/models/analytics_v2.py"]
end
subgraph "Security"
Auth["Auth & Encryption<br/>app/core/auth.py"]
SecurityMW["Security Middleware<br/>app/core/security_middleware.py"]
end
Router --> EmailEndpoints
EmailEndpoints --> EmailService
EmailService --> RulesSync
EmailService --> Analytics
RulesSync --> ValidationRule
EmailEndpoints --> Auth
Router --> SecurityMW
```

**Diagram sources**
- [router.py](file://app/api/v1/router.py#L68-L70)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L18-L18)
- [email_validation.py](file://app/services/email_validation.py#L18-L41)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L36)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L52)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L45)
- [auth.py](file://app/core/auth.py#L140-L198)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [router.py](file://app/api/v1/router.py#L68-L70)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L18-L18)

## Core Components
- Email Validation Endpoints: Provide validation context, log metadata, and retrieve history/stats.
- EmailAttachmentValidationService: Orchestrates rule retrieval, metadata logging, and analytics queries.
- ValidationRulesSyncService: Filters and encrypts validation rules for client-side use.
- Domain Models: ValidationRule and ValidationAnalytics enforce zero-knowledge constraints and privacy.
- Security: API key validation, encryption/decryption, request size/timeouts, and audit logging.

**Section sources**
- [email_validation.py](file://app/services/email_validation.py#L18-L41)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L36)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L52)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L45)
- [auth.py](file://app/core/auth.py#L140-L198)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

## Architecture Overview
The email validation architecture follows a zero-knowledge model:
- Validation rules are encrypted and synchronized to clients.
- Attachments are downloaded directly to client memory and validated client-side.
- Only metadata (sender, date, hashed subject, counts) is logged server-side.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Email Validation Endpoints"
participant Service as "EmailAttachmentValidationService"
participant Rules as "ValidationRulesSyncService"
participant DB as "Database"
Client->>API : POST /api/v1/email/validation-context
API->>Service : get_validation_context(...)
Service->>Rules : get_rules_for_sync(...)
Rules->>DB : query ValidationRule
DB-->>Rules : rules data
Rules-->>Service : encrypted rules + metadata
Service-->>API : context response
API-->>Client : {rules, context, encryption}
Client->>Client : download attachment to memory
Client->>Client : decrypt rules + run validation engine (zero-knowledge)
Client->>API : POST /api/v1/email/validation-log
API->>Service : log_email_attachment_validation(...)
Service->>DB : insert ValidationAnalytics (metadata only)
DB-->>Service : success
Service-->>API : success
API-->>Client : {success : true}
```

**Diagram sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L157)
- [email_validation.py](file://app/services/email_validation.py#L43-L105)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [analytics_v2.py](file://app/models/analytics_v2.py#L132-L136)

## Detailed Component Analysis

### Endpoints and Schemas

#### GET /api/v1/email/validation-context
- Purpose: Retrieve encrypted validation rules and context for client-side validation.
- Authentication: Requires tenant or admin access.
- Response: Encrypted validation rules, context metadata, and encryption info.

Parameters:
- None (context derived from request body)

Request Body (EmailValidationContextRequest):
- practice_area: string (required)
- specialization: string (optional)
- document_type: string (required)
- jurisdiction_state: string (required)
- jurisdiction_county: string (optional)
- tenant_id: UUID (optional)

Response Body (EmailValidationContextResponse):
- rules: array (encrypted)
- context: object (practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county)
- encryption: object (algorithm, key_version)
- source: string

Notes:
- Rules are encrypted with AES-256-GCM before delivery.
- Context mirrors the request to guide client-side selection.

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L157)
- [email_validation.py](file://app/services/email_validation.py#L43-L105)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

#### POST /api/v1/email/validation-log
- Purpose: Log privacy-preserving metadata for email attachment validation events.
- Authentication: Requires tenant or admin access.
- Behavior: Hashes email subject, parses date, extracts failed rule IDs, and persists metadata.

Request Body (EmailValidationLogRequest):
- tenant_id: UUID (required)
- user_id: UUID (optional)
- practice_area: string (required)
- document_type: string (required)
- jurisdiction_state: string (required)
- validation_passed: boolean (required)
- validation_result: object (required)
  - errors: array of strings
  - warnings: array of strings
  - rules_checked: integer
  - rules_passed: integer
  - rules_failed: integer
  - duration_ms: integer (optional)
  - failed_rule_ids: array of UUIDs (optional)
  - specialization: string (optional)
  - jurisdiction_county: string (optional)
- email_metadata: object (required)
  - sender: string (optional)
  - date: ISO string or datetime (optional)
  - subject: string (optional)
- client_info: object (optional)
  - client_type: string (optional)
  - client_version: string (optional)

Response:
- JSON with success indicator.

Privacy and security:
- Email subject is hashed (SHA-256) before storage.
- No document content, body, or sensitive data is logged.
- Compliance flag is derived from validation outcome.

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L211)
- [email_validation.py](file://app/services/email_validation.py#L107-L224)

#### GET /api/v1/email/validation-history
- Purpose: Retrieve validation history (metadata only).
- Authentication: Requires tenant or admin access.
- Query Parameters:
  - tenant_id: UUID (required)
  - limit: integer (default 50)
  - offset: integer (default 0)
  - practice_area: string (optional)
  - document_type: string (optional)
  - jurisdiction_state: string (optional)
  - start_date: ISO string (optional)
  - end_date: ISO string (optional)
  - validation_passed: boolean (optional)

Response: Array of EmailValidationHistoryResponse entries.

Fields include:
- id, event_type, event_timestamp, tenant_id, user_id, practice_area, document_type, jurisdiction_state
- total_rules_checked, rules_passed, rules_failed, rules_warned
- validation_duration_ms, email_sender, email_date, source

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L214-L270)
- [email_validation.py](file://app/services/email_validation.py#L225-L280)

#### GET /api/v1/email/validation-stats
- Purpose: Retrieve aggregated statistics for email attachment validation.
- Authentication: Requires tenant or admin access.
- Query Parameters:
  - tenant_id: UUID (required)
  - start_date: ISO string (optional)
  - end_date: ISO string (optional)

Response: EmailValidationStatsResponse with:
- total_validations, passed, failed, pass_rate
- avg_duration_ms
- most_common_document_type, most_common_practice_area

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L273-L315)
- [email_validation.py](file://app/services/email_validation.py#L282-L356)

#### GET /api/v1/email/health
- Purpose: Health check for the email validation service.
- Response: Service status and timestamp.

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L318-L325)

### Data Models and Validation Rules

#### ValidationRule Model
- Supports global templates and tenant-specific rules.
- Enforces zero-knowledge constraints: rules contain no document content or client data.
- Hierarchical validator levels (universal to jurisdiction).

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L52)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L176-L231)

#### ValidationAnalytics Model
- Stores metadata only (no document content).
- Enforces zero-knowledge: content_uploaded must be false.
- Email-specific fields include hashed subject, attachment metadata, and client info.

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L45)
- [analytics_v2.py](file://app/models/analytics_v2.py#L132-L136)
- [analytics_v2.py](file://app/models/analytics_v2.py#L222-L254)

### Integration Patterns for Email Clients

#### Supported File Formats and Attachment Handling
- Valid document MIME types for validation include:
  - Word (.docx), .doc
  - PDF
  - Plain text (.txt)
- Attachments are downloaded directly to client memory and validated client-side.

**Section sources**
- [DRAFT_EMAIL_INTEGRATION_PROPOSAL.md](file://docs/architecture/integration/DRAFT_EMAIL_INTEGRATION_PROPOSAL.md#L148-L157)
- [DRAFT_EMAIL_INTEGRATION_PROPOSAL.md](file://docs/architecture/integration/DRAFT_EMAIL_INTEGRATION_PROPOSAL.md#L240-L249)

#### Outlook Integration
- Lists and downloads attachments via Microsoft Graph API.
- Validates MIME types and supports inline attachments.

**Section sources**
- [DRAFT_EMAIL_INTEGRATION_PROPOSAL.md](file://docs/architecture/integration/DRAFT_EMAIL_INTEGRATION_PROPOSAL.md#L169-L250)

#### Gmail Integration
- Lists and downloads attachments via Gmail API.
- Returns base64-encoded attachment data for client-side validation.

**Section sources**
- [DRAFT_EMAIL_INTEGRATION_PROPOSAL.md](file://docs/architecture/integration/DRAFT_EMAIL_INTEGRATION_PROPOSAL.md#L89-L158)

### Workflows and Examples

#### Email Validation Workflow (End-to-End)
1. Client requests validation context with practice area, document type, and jurisdiction.
2. Server returns encrypted rules and context.
3. Client downloads attachment to memory and decrypts rules.
4. Client runs validation engine (zero-knowledge) and obtains results.
5. Client optionally logs metadata to server (sender, date, hashed subject, counts).
6. Server persists metadata and returns success.

```mermaid
flowchart TD
Start(["Start"]) --> GetCtx["GET /email/validation-context"]
GetCtx --> EncRules["Receive encrypted rules"]
EncRules --> DLAttach["Download attachment to memory"]
DLAttach --> Decrypt["Decrypt rules + run validation engine"]
Decrypt --> Results["Validation results (client-side)"]
Results --> LogMeta{"Optional metadata logging?"}
LogMeta --> |Yes| PostLog["POST /email/validation-log"]
LogMeta --> |No| Done(["Done"])
PostLog --> Persist["Persist metadata only"]
Persist --> Done
```

**Diagram sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L157)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L211)
- [email_validation.py](file://app/services/email_validation.py#L107-L224)

#### Compliance Reporting Example
- Use GET /email/validation-stats to retrieve pass rates and average duration.
- Use GET /email/validation-history to inspect metadata for compliance trends.

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L273-L315)
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L214-L270)

## Dependency Analysis

```mermaid
classDiagram
class EmailAttachmentValidationService {
+get_validation_context(...)
+log_email_attachment_validation(...)
+get_email_validation_history(...)
+get_email_validation_stats(...)
-_hash_email_subject(subject)
}
class ValidationRulesSyncService {
+get_rules_for_sync(...)
+get_rule_by_id(...)
+get_rules_by_ids(...)
+check_for_updates(...)
}
class ValidationRule {
+id
+is_template
+validator_level
+validator_name
+validator_type
+practice_area
+specialization
+document_type
+jurisdiction_state
+validator_config
+to_dict()
}
class ValidationAnalytics {
+id
+tenant_id
+source_type
+validation_passed
+email_subject_hash
+attachment_filename
+attachment_mime_type
+to_dict()
}
EmailAttachmentValidationService --> ValidationRulesSyncService : "uses"
EmailAttachmentValidationService --> ValidationAnalytics : "persists"
ValidationRulesSyncService --> ValidationRule : "queries"
```

**Diagram sources**
- [email_validation.py](file://app/services/email_validation.py#L18-L41)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L36)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L52)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L45)

**Section sources**
- [email_validation.py](file://app/services/email_validation.py#L18-L41)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L22-L36)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L52)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L45)

## Performance Considerations
- Request size limits: 5MB default; rule sync endpoint limited to 1MB; validation log limited to 100KB.
- Timeouts: Default 10s; rule sync endpoint 15s; analytics endpoints up to 60s.
- Validation duration is recorded as metadata for performance insights.
- Use pagination (limit/offset) for history queries to manage payload sizes.

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L190-L248)
- [email_validation.py](file://app/services/email_validation.py#L282-L356)

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures (401): Ensure Authorization header with valid API key is provided.
- Permission denied (403): Confirm API key access level meets tenant/admin requirements.
- Request too large (413): Reduce payload size or split operations.
- Unexpected server errors (500): Inspect sanitized error responses and audit logs.

Security and privacy checks:
- Zero-knowledge compliance: Tests verify that responses do not include document content.
- Metadata-only logging: Ensure only hashed subjects and counts are persisted.

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [test_draft_validation.py](file://test_draft_validation.py#L239-L273)
- [test_draft_validation.py](file://test_draft_validation.py#L299-L332)

## Conclusion
The email validation endpoints provide a secure, privacy-preserving mechanism for validating email attachments. By delivering encrypted validation rules to clients and logging only metadata, the system maintains zero-knowledge architecture while enabling robust compliance monitoring and analytics. Integration with Outlook and Gmail is straightforward, leveraging native APIs to download attachments and run client-side validation.

## Appendices

### API Reference Summary

- GET /api/v1/email/validation-context
  - Description: Get encrypted validation rules and context.
  - Auth: Tenant/Admin
  - Response: rules, context, encryption, source

- POST /api/v1/email/validation-log
  - Description: Log privacy-preserving metadata.
  - Auth: Tenant/Admin
  - Request: tenant_id, user_id, practice_area, document_type, jurisdiction_state, validation_passed, validation_result, email_metadata, client_info
  - Response: success indicator

- GET /api/v1/email/validation-history
  - Description: Retrieve validation history (metadata only).
  - Auth: Tenant/Admin
  - Query: tenant_id, limit, offset, filters

- GET /api/v1/email/validation-stats
  - Description: Retrieve aggregated statistics.
  - Auth: Tenant/Admin
  - Query: tenant_id, start_date, end_date

- GET /api/v1/email/health
  - Description: Health check.
  - Response: service status and timestamp

**Section sources**
- [email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L325)

### Supported File Formats and Size Limits
- Document types: .docx, .doc, .pdf, .txt
- Request size limits: 5MB default; endpoint-specific limits apply.
- Timeouts: 10s default; longer for rule sync and analytics.

**Section sources**
- [DRAFT_EMAIL_INTEGRATION_PROPOSAL.md](file://docs/architecture/integration/DRAFT_EMAIL_INTEGRATION_PROPOSAL.md#L148-L157)
- [security_middleware.py](file://app/core/security_middleware.py#L190-L248)

### Security and Privacy Controls
- API key validation and access levels.
- Encryption of validation rules and API keys.
- Zero-knowledge enforcement: content_uploaded must be false; email subjects are hashed.
- Audit logging and error sanitization.

**Section sources**
- [auth.py](file://app/core/auth.py#L140-L198)
- [auth.py](file://app/core/auth.py#L264-L291)
- [analytics_v2.py](file://app/models/analytics_v2.py#L49-L57)
- [security_middleware.py](file://app/core/security_middleware.py#L123-L184)