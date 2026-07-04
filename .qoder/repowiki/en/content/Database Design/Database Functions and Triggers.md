# Database Functions and Triggers

<cite>
**Referenced Files in This Document**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py)
- [999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [database.py](file://app/core/database.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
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
This document explains the database functions and triggers that enforce data consistency, maintain audit trails, and support zero-knowledge compliance for the TrueVow DRAFT™ validation service. It covers:
- Auto-update timestamp mechanisms using a shared function and triggers on validation_rules and templates
- Materialized view refresh capabilities for template inheritance analytics
- Zero-knowledge enforcement via database constraints and check constraints
- Integration between database-level business logic and application-level validation processes

## Project Structure
The database functions and triggers are defined in the schema and migration files, while application integration occurs through FastAPI endpoints and services that query the database and rely on database-level constraints for safety.

```mermaid
graph TB
subgraph "Database Layer"
VR["validation_rules table"]
TMPL["templates table"]
MV["template_inheritance_stats MV"]
FN1["update_updated_at_column() function"]
TR1["trigger_validation_rules_updated_at"]
TR2["trigger_templates_updated_at"]
FN2["refresh_template_inheritance_stats() function"]
end
subgraph "Application Layer"
API["validation_rules API endpoints"]
SVC["ValidationRulesSyncService"]
ENG["ValidationEngine"]
end
VR --> TR1
TMPL --> TR2
TR1 --> FN1
TR2 --> FN1
FN2 --> MV
API --> SVC
SVC --> VR
ENG --> VR
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L289-L316)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L224)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L289-L316)
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L86-L224)

## Core Components
- Auto-update timestamp function and triggers:
  - A single function updates the updated_at timestamp on row updates.
  - Triggers on validation_rules and templates automatically invoke this function.
- Materialized view and refresh function:
  - A materialized view aggregates template inheritance statistics.
  - A function performs concurrent refresh to keep the view up-to-date.
- Zero-knowledge constraints:
  - Check constraints ensure analytics records never upload content and maintain strict source-type validation.
- Application integration:
  - Endpoints and services query the database, relying on database-level constraints and triggers for consistency.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L254-L316)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L54-L97)

## Architecture Overview
The system enforces data integrity and auditability at the database level while enabling efficient analytics and zero-knowledge compliance. The application interacts with the database through well-defined endpoints and services, which depend on database constraints and triggers for correctness.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Validation Rules API"
participant Service as "ValidationRulesSyncService"
participant DB as "PostgreSQL Database"
Client->>API : Request rules sync
API->>Service : get_validation_rules(...)
Service->>DB : Query validation_rules with filters
DB-->>Service : Rules data
Service->>Service : Encrypt rules
Service-->>API : Encrypted rules + metadata
API-->>Client : Response payload
Note over DB : Triggers auto-update timestamps<br/>Constraints enforce zero-knowledge
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)

## Detailed Component Analysis

### Auto-Update Timestamp System
The auto-update mechanism ensures that updated_at is consistently refreshed on updates to validation_rules and templates.

- Function: update_updated_at_column()
  - Purpose: Sets NEW.updated_at to the current time on each UPDATE.
  - Behavior: Returns NEW to allow the update to proceed.
- Triggers:
  - trigger_validation_rules_updated_at: Executes before UPDATE on validation_rules.
  - trigger_templates_updated_at: Executes before UPDATE on templates.
- Implementation sources:
  - Function definition and triggers for validation_rules and templates are defined in the schema and migration files.

```mermaid
flowchart TD
Start(["Row UPDATE on validation_rules/templates"]) --> FireTrigger["Trigger fires"]
FireTrigger --> ExecFn["Execute update_updated_at_column()"]
ExecFn --> SetTS["Set NEW.updated_at = NOW()"]
SetTS --> Commit["Commit transaction"]
Commit --> End(["Update complete"])
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L289-L306)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L289-L306)

### Materialized View Refresh System
The system tracks template inheritance statistics and supports concurrent refresh to minimize downtime.

- Materialized View: template_inheritance_stats
  - Aggregates inheritance counts, customization counts, and last inheritance timestamps for global templates.
- Refresh Function: refresh_template_inheritance_stats()
  - Performs a concurrent refresh of the materialized view to avoid blocking reads.
- Usage pattern:
  - Call the refresh function after bulk inheritance operations to keep analytics current.

```mermaid
sequenceDiagram
participant Admin as "Admin Operation"
participant DB as "PostgreSQL Database"
participant MV as "Materialized View"
Admin->>DB : Perform inheritance operations
Admin->>DB : Call refresh_template_inheritance_stats()
DB->>MV : REFRESH MATERIALIZED VIEW CONCURRENTLY
MV-->>DB : Refresh complete (no lock on reads)
DB-->>Admin : Success
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L347-L372)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L254-L283)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L309-L316)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L347-L372)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L254-L283)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L309-L316)

### Zero-Knowledge Compliance Enforcement
Zero-knowledge architecture is enforced through database constraints and check constraints to prevent storing document content.

- Analytics constraints:
  - content_uploaded must remain FALSE (audit trail integrity).
  - source_type restricted to approved values.
- Additional email analytics fields:
  - New columns added with appropriate indexes for performance and filtering.
- Application-level monitoring:
  - Utility function validates schema does not contain forbidden content columns.

```mermaid
flowchart TD
Insert["INSERT INTO validation_analytics"] --> CheckContent["Check content_uploaded = FALSE"]
CheckContent --> CheckSource["Check source_type in ('browser_extension','desktop_app','word_addin','email_attachment','api')"]
CheckContent --> |Fail| Block["Block insert/update"]
CheckSource --> |Fail| Block
CheckContent --> |Pass| Allow["Allow record"]
CheckSource --> |Pass| Allow
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L213-L273)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L21-L63)
- [database.py](file://app/core/database.py#L204-L246)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L213-L273)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L21-L63)
- [database.py](file://app/core/database.py#L204-L246)

### Function-Based Triggers and Audit Trails
Triggers act as function-based safeguards to maintain audit trails and enforce business rules.

- Audit trail maintenance:
  - updated_at timestamps are automatically updated on modifications.
- Business rule enforcement:
  - Check constraints on validation_rules ensure template and tenant scoping rules.
  - RLS policies govern access to data at the database level.
- Integration with application:
  - Endpoints and services rely on these constraints to maintain data integrity.

```mermaid
classDiagram
class ValidationRule {
+id : UUID
+tenant_id : UUID?
+is_template : bool
+validator_level : int
+updated_at : timestamptz
+is_active : bool
+version : int
}
class APIKey {
+access_level : string
+tenant_id : UUID?
}
class ValidationAnalytics {
+content_uploaded : bool
+source_type : string
+validated_at : timestamptz
}
ValidationRule <.. ValidationRule : "inherited_from_template_id FK"
APIKey ..> ValidationAnalytics : "tenant scoping"
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L158-L203)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L213-L273)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L158-L203)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L213-L273)

### Examples of Trigger Execution and Function Usage Patterns
- Trigger execution:
  - On UPDATE of validation_rules or templates, the trigger invokes update_updated_at_column(), setting updated_at to the current time.
- Function usage:
  - refresh_template_inheritance_stats() is called after inheritance operations to refresh the materialized view concurrently.
- Application integration:
  - Endpoints retrieve rules and analytics, relying on database constraints and triggers for consistency and compliance.

```mermaid
sequenceDiagram
participant App as "Application"
participant DB as "PostgreSQL"
participant MV as "Materialized View"
App->>DB : UPDATE validation_rules SET ... WHERE id=...
DB->>DB : Trigger fires -> update_updated_at_column()
DB-->>App : Update acknowledged
App->>DB : SELECT * FROM validation_rules WHERE ...
DB-->>App : Results (with updated_at updated)
App->>DB : REFRESH MATERIALIZED VIEW CONCURRENTLY
DB->>MV : Concurrent refresh
MV-->>DB : Ready
DB-->>App : Refresh complete
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L309-L316)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L309-L316)

### Performance Implications of Triggers and Functions in the Validation Workflow
- Triggers:
  - Minimal overhead per UPDATE; negligible impact on write performance.
  - Ensure audit trail integrity without application-level boilerplate.
- Materialized view refresh:
  - Concurrent refresh avoids table locks, allowing reads during refresh.
  - Periodic refresh after bulk inheritance operations balances accuracy and performance.
- Indexes and constraints:
  - Proper indexing on tenant_id, is_template, and validator hierarchy improves query performance.
  - Check constraints prevent invalid data entry, reducing downstream processing costs.

[No sources needed since this section provides general guidance]

## Dependency Analysis
The application depends on database-level constraints and triggers for correctness and compliance. Endpoints and services query the database, and the database enforces zero-knowledge and business rules.

```mermaid
graph TB
API["validation_rules API"] --> Service["ValidationRulesSyncService"]
Service --> ORM["SQLAlchemy ORM Models"]
ORM --> DB["PostgreSQL with Triggers & Constraints"]
DB --> TR1["update_updated_at_column()"]
DB --> TR2["refresh_template_inheritance_stats()"]
DB --> C1["Zero-knowledge constraints"]
DB --> C2["Business logic constraints"]
```

**Diagram sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L102-L116)

**Section sources**
- [validation_rules.py](file://app/api/v1/endpoints/validation_rules.py#L108-L144)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L102-L116)

## Performance Considerations
- Use concurrent refresh for materialized views to avoid blocking reads.
- Keep indexes aligned with common query filters (tenant_id, is_template, validator hierarchy).
- Monitor trigger overhead; it is minimal but should be considered in high-write scenarios.
- Apply zero-knowledge constraints early to prevent expensive retries and cleanup.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Updated timestamps not updating:
  - Verify triggers exist and function executes on UPDATE.
  - Confirm session search_path includes draft schema.
- Materialized view stale data:
  - Ensure refresh_template_inheritance_stats() is invoked after inheritance operations.
  - Check concurrent refresh completion.
- Zero-knowledge violations:
  - Validate analytics inserts conform to content_uploaded and source_type constraints.
  - Use schema compliance utility to detect forbidden columns.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L378-L397)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L309-L316)
- [database.py](file://app/core/database.py#L204-L246)

## Conclusion
The database functions and triggers implement a robust, zero-knowledge, and efficient validation framework. Auto-update timestamps, materialized view refreshes, and strict constraints ensure data integrity, auditability, and performance. Application integration relies on these database-level safeguards, enabling scalable and secure rule synchronization and validation workflows.