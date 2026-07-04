# Database Design

<cite>
**Referenced Files in This Document**
- [draft.sql](file://database/schemas/draft.sql)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py)
- [apply_draft_schema_to_tenants.sql](file://database/migrations/apply_draft_schema_to_tenants.sql)
- [seed_draft_templates.sql](file://database/seeds/seed_draft_templates.sql)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [template.py](file://app/models/template.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [database.py](file://app/core/database.py)
- [config.py](file://app/core/config.py)
- [999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql)
- [env.py](file://database/migrations/env.py)
- [alembic.ini](file://alembic.ini)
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
This document provides comprehensive database design documentation for the TrueVow DRAFT™ Service. It covers the multi-tenant validation system’s data model, including validation rules, templates, analytics, and administrative entities. It explains entity relationships, field definitions, data types, constraints, indexes, and triggers. It also documents the zero-knowledge architecture, security and access control mechanisms (including Row Level Security), migration and schema evolution strategies, and operational considerations such as caching, performance, data lifecycle, and retention.

## Project Structure
The database design is implemented through:
- Centralized schemas for the SaaS-managed service
- Per-tenant schemas for tenant isolation
- Alembic migrations for controlled schema evolution
- Row Level Security policies for access control
- Seed scripts for onboarding templates

```mermaid
graph TB
subgraph "Centralized Service"
VR["validation_rules<br/>Global + Tenant Rules"]
AK["api_keys<br/>Hashed API Keys"]
VA["validation_analytics<br/>Metadata Only"]
TM["templates<br/>Document Templates"]
MV["materialized_view<br/>template_inheritance_stats"]
end
subgraph "Per-Tenant Isolation"
T_VR["validation_rules<br/>Tenant Rules Only"]
T_TL["template_library<br/>State/Federal Templates"]
T_VH["validation_history<br/>Validation Events"]
T_RS["rule_sets<br/>Organized Rule Collections"]
T_AV["validation_analytics_summary<br/>Aggregated View"]
end
VR --- MV
T_VR --- T_TL
T_VR --- T_RS
T_VH --- T_AV
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L161-L203)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L217-L273)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L337)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L351-L372)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L22-L68)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L89-L127)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L146-L190)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L210-L235)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L256-L272)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L22-L469)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L1-L497)

## Core Components
This section outlines the core entities and their responsibilities in the DRAFT™ Service database.

- validation_rules
  - Stores both global rule templates (managed by SaaS Admin) and tenant-specific rules (managed by law firms).
  - Supports a 5-level hierarchical validator system (universal, practice area, specialization, document type, jurisdiction).
  - Enforces zero-knowledge by containing only validation logic and metadata.
- api_keys
  - Stores hashed API keys for authentication and authorization.
  - Supports access levels: tenant, admin, external.
- validation_analytics
  - Stores validation metadata (no document content).
  - Tracks validation events, sources, and performance metrics.
- templates
  - Stores legal document templates (attorney’s work product).
  - Content is encrypted; merge fields and classification fields are stored.
- materialized_view template_inheritance_stats
  - Tracks template adoption and customization across tenants.

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [template.py](file://app/models/template.py#L18-L146)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L161-L203)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L217-L273)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L337)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L351-L372)

## Architecture Overview
The DRAFT™ Service employs a hybrid architecture:
- Centralized schema for SaaS Admin-managed global templates and analytics
- Per-tenant schemas for tenant-specific rules, templates, and validation history
- Zero-knowledge architecture: no document content is stored; only metadata and encrypted templates
- Row Level Security (RLS) policies for tenant isolation and role-based access
- Alembic migrations for controlled schema evolution

```mermaid
erDiagram
VALIDATION_RULES {
uuid id PK
uuid tenant_id
boolean is_template
uuid inherited_from_template_id FK
boolean is_customized
integer version
boolean is_active
boolean is_required
boolean is_enabled_for_validation
integer validator_level
string validator_name
string validator_type
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
string jurisdiction_court
jsonb validator_config
text error_message
text warning_message
text info_message
string severity
uuid[] depends_on_rule_ids
uuid created_by
timestamptz created_at
timestamptz updated_at
timestamptz archived_at
text notes
}
API_KEYS {
uuid id PK
text key_hash UK
string key_prefix
string access_level
uuid tenant_id
text description
boolean is_active
timestamptz expires_at
timestamptz last_used_at
integer usage_count
integer rate_limit_per_minute
integer rate_limit_per_hour
uuid created_by
timestamptz created_at
timestamptz revoked_at
}
VALIDATION_ANALYTICS {
uuid id PK
uuid tenant_id
uuid user_id
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
string source_type
boolean validation_passed
integer errors_count
integer warnings_count
integer info_count
uuid[] selected_rule_ids
integer rules_checked
integer rules_passed
integer rules_failed
integer validation_duration_ms
bigint document_size_bytes
string document_format
string email_message_id
string email_subject_hash
string attachment_filename
string attachment_mime_type
bigint attachment_size_bytes
string client_type
string client_version
string device_id
uuid session_id
timestamptz validated_at
boolean content_uploaded
text notes
}
TEMPLATES {
uuid id PK
uuid tenant_id
boolean is_global
string template_name
text template_description
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
text encrypted_content
string content_format
bigint content_size_bytes
integer usage_count
timestamptz last_used_at
boolean is_active
integer version
uuid created_by
timestamptz created_at
timestamptz updated_at
timestamptz archived_at
text notes
}
VALIDATION_RULES }o--|| VALIDATION_RULES : "inherits from (self-ref)"
VALIDATION_RULES ||--o{ VALIDATION_ANALYTICS : "used in"
VALIDATION_RULES ||--o{ TEMPLATES : "linked via ids"
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L161-L203)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L217-L273)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L337)

## Detailed Component Analysis

### Validation Rules (validation_rules)
- Purpose: Store both global templates (SaaS Admin) and tenant-specific rules (law firms). Support hierarchical validators (levels 1–5).
- Key fields:
  - tenant_id: NULL for global templates; tenant UUID for tenant-specific rules
  - is_template: TRUE for global templates; FALSE for tenant rules
  - validator_level, validator_name, validator_type: Hierarchical validator identity
  - practice_area, specialization, document_type, jurisdiction_*: Scope filters
  - validator_config: JSONB configuration for rule logic
  - severity, error/warning/info messages, is_active, is_required, is_enabled_for_validation
  - depends_on_rule_ids: Rule dependencies
  - created_by, timestamps, archived_at, notes
- Constraints and indexes:
  - Business logic constraints ensure template vs tenant rule integrity
  - Extensive indexes for tenant scoping, hierarchy, status, and composite queries
- Relationships:
  - Self-reference via inherited_from_template_id for template inheritance
  - Linked to analytics via selected_rule_ids

```mermaid
classDiagram
class ValidationRule {
+uuid id
+uuid tenant_id
+boolean is_template
+uuid inherited_from_template_id
+boolean is_customized
+integer version
+boolean is_active
+boolean is_required
+boolean is_enabled_for_validation
+integer validator_level
+string validator_name
+string validator_type
+string practice_area
+string specialization
+string document_type
+string jurisdiction_state
+string jurisdiction_county
+string jurisdiction_court
+dict validator_config
+string severity
+uuid[] depends_on_rule_ids
+datetime created_at
+datetime updated_at
+datetime archived_at
}
ValidationRule ||--o{ ValidationRule : "inherits from"
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)

**Section sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)

### API Keys (api_keys)
- Purpose: Authentication and authorization for tenants, SaaS Admin, and external users.
- Key fields:
  - key_hash (bcrypt), key_prefix, access_level, tenant_id, description
  - is_active, expires_at, last_used_at, usage_count
  - rate_limit_per_minute, rate_limit_per_hour
  - created_by, timestamps, revoked_at
- Constraints:
  - Access level and tenant association constraints
  - Indexes for tenant scoping, activity, and expiration

```mermaid
erDiagram
API_KEYS {
uuid id PK
text key_hash UK
string key_prefix
string access_level
uuid tenant_id
text description
boolean is_active
timestamptz expires_at
timestamptz last_used_at
integer usage_count
integer rate_limit_per_minute
integer rate_limit_per_hour
uuid created_by
timestamptz created_at
timestamptz revoked_at
}
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L161-L203)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L161-L203)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L520)

### Validation Analytics (validation_analytics)
- Purpose: Track validation usage and performance (metadata only).
- Key fields:
  - tenant_id, user_id, practice_area, specialization, document_type, jurisdiction_*
  - source_type, validation_passed, counts for errors/warnings/info
  - selected_rule_ids, rules_checked, rules_passed, rules_failed
  - validation_duration_ms, document_size_bytes, document_format
  - email_* fields for email attachments (subject hashed)
  - client_type, client_version, device_id, session_id
  - validated_at, content_uploaded (must be FALSE), notes
- Constraints:
  - Zero-knowledge constraint: content_uploaded = FALSE
  - Source type enumeration

```mermaid
erDiagram
VALIDATION_ANALYTICS {
uuid id PK
uuid tenant_id
uuid user_id
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
string source_type
boolean validation_passed
integer errors_count
integer warnings_count
integer info_count
uuid[] selected_rule_ids
integer rules_checked
integer rules_passed
integer rules_failed
integer validation_duration_ms
bigint document_size_bytes
string document_format
string email_message_id
string email_subject_hash
string attachment_filename
string attachment_mime_type
bigint attachment_size_bytes
string client_type
string client_version
string device_id
uuid session_id
timestamptz validated_at
boolean content_uploaded
text notes
}
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L217-L273)

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L217-L273)

### Templates (templates)
- Purpose: Store legal document templates (attorney’s work product).
- Key fields:
  - tenant_id, is_global, template_name, template_description
  - practice_area, specialization, document_type, jurisdiction_*
  - encrypted_content (Fernet), content_format, content_size_bytes
  - usage_count, last_used_at, is_active, version
  - created_by, timestamps, archived_at, notes
- Constraints and indexes:
  - Tenant scoping and activity filters
  - Indexes for classification and status

```mermaid
erDiagram
TEMPLATES {
uuid id PK
uuid tenant_id
boolean is_global
string template_name
text template_description
string practice_area
string specialization
string document_type
string jurisdiction_state
string jurisdiction_county
text encrypted_content
string content_format
bigint content_size_bytes
integer usage_count
timestamptz last_used_at
boolean is_active
integer version
uuid created_by
timestamptz created_at
timestamptz updated_at
timestamptz archived_at
text notes
}
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L337)

**Section sources**
- [template.py](file://app/models/template.py#L18-L146)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L295-L337)

### Materialized View: template_inheritance_stats
- Purpose: Track template adoption and customization across tenants.
- Key fields: template_id, template_name, practice_area, document_type, inheritance_count, total_inherited_rules, customized_count, last_inherited_at
- Refreshed via refresh_template_inheritance_stats function

```mermaid
flowchart TD
Start(["Refresh Stats"]) --> Query["SELECT template and inherited rule counts"]
Query --> Group["GROUP BY template"]
Group --> Insert["Insert/update materialized view"]
Insert --> End(["Stats Updated"])
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L351-L372)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L399-L406)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L351-L372)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L399-L406)

### Per-Tenant Schema Entities
For completeness, the per-tenant schema includes:
- validation_rules: Tenant-specific rules with template inheritance
- template_library: State/federal templates seeded on onboarding
- validation_history: Validation events (metadata only)
- rule_sets: Organized collections of rules
- Analytics view: Aggregated daily summaries
- Functions: get_rules_for_document_type, apply_template, get_validation_statistics

```mermaid
erDiagram
T_VR {
uuid id PK
string rule_name
text rule_description
string rule_type
string document_type
string practice_area
string jurisdiction
jsonb rule_config
string severity
boolean is_from_template
string template_source
string template_version
boolean is_customized
boolean is_active
boolean is_archived
uuid created_by
uuid updated_by
timestamptz created_at
timestamptz updated_at
}
T_TL {
uuid id PK
string template_name
text template_description
string template_category
string state
string jurisdiction_type
jsonb rules
string template_source
string template_version
integer times_used
timestamptz last_used_at
boolean is_active
uuid created_by
timestamptz created_at
timestamptz updated_at
}
T_VH {
uuid id PK
string document_type
string source_type
boolean validation_passed
integer errors_count
integer warnings_count
integer info_count
integer total_rules_checked
uuid[] rules_applied
jsonb errors
jsonb warnings
jsonb info
string email_message_id
string attachment_filename
string attachment_mime_type
bigint attachment_size_bytes
integer validation_duration_ms
string client_version
string client_platform
timestamptz validated_at
uuid validated_by
}
T_RS {
uuid id PK
string rule_set_name
text rule_set_description
string document_type
uuid[] rule_ids
boolean is_default
boolean is_active
uuid created_by
uuid updated_by
timestamptz created_at
timestamptz updated_at
}
T_VR ||--o{ T_TL : "applied via template"
T_VR ||--o{ T_VH : "used in validation"
T_RS ||--o{ T_VR : "organizes"
```

**Diagram sources**
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L22-L68)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L89-L127)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L146-L190)
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L210-L235)

**Section sources**
- [draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L22-L497)

## Dependency Analysis
This section maps dependencies among database components and external systems.

```mermaid
graph TB
subgraph "Application Layer"
M1["validation_rule_v2.py"]
M2["template.py"]
M3["analytics_v2.py"]
CFG["config.py"]
DB["database.py"]
end
subgraph "Database Layer"
VR["validation_rules"]
AK["api_keys"]
VA["validation_analytics"]
TM["templates"]
MV["template_inheritance_stats"]
RLS["RLS Policies"]
end
subgraph "Migrations"
ALEMBIC["Alembic env.py"]
MIG001["001_initial_schema_v2.py"]
MIG004["004_add_email_validation_fields.py"]
end
M1 --> VR
M2 --> TM
M3 --> VA
CFG --> DB
DB --> VR
DB --> AK
DB --> VA
DB --> TM
DB --> MV
RLS --> VR
RLS --> VA
RLS --> TM
ALEMBIC --> MIG001
ALEMBIC --> MIG004
```

**Diagram sources**
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L424)
- [template.py](file://app/models/template.py#L18-L146)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [config.py](file://app/core/config.py#L11-L367)
- [database.py](file://app/core/database.py#L1-L284)
- [env.py](file://database/migrations/env.py#L1-L91)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L1-L335)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L1-L78)
- [999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)

**Section sources**
- [env.py](file://database/migrations/env.py#L1-L91)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L1-L335)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L1-L78)
- [database.py](file://app/core/database.py#L1-L284)
- [config.py](file://app/core/config.py#L1-L367)

## Performance Considerations
- Indexing strategy:
  - Tenant scoping and template flags: idx_validation_rules_tenant_id, idx_validation_rules_is_template
  - Inheritance and hierarchy: idx_validation_rules_inherited_from, idx_validation_rules_level
  - Status and selection: idx_validation_rules_active, idx_validation_rules_enabled
  - Composite indexes: idx_validation_rules_tenant_document_type, idx_validation_rules_template_practice_area
  - Analytics: idx_validation_analytics_tenant_date, idx_validation_analytics_tenant_document_type
- Triggers and auto-updated timestamps reduce application overhead
- Materialized view refresh (CONCURRENTLY) minimizes lock times
- Connection pooling and UTC timezone enforcement improve stability
- JSONB fields enable flexible rule configuration while maintaining performance via targeted indexing

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Zero-knowledge violations:
  - Symptom: Attempt to store document content
  - Resolution: Use encrypted templates for attorney work product; ensure content_uploaded remains FALSE; rely on compliance checks
- RLS access denied:
  - Symptom: Unauthorized access to tenant data
  - Resolution: Ensure Clerk user ID is set in session; verify is_team_member and role checks; confirm RLS policies are enabled
- Migration failures:
  - Symptom: Schema upgrade/downgrade errors
  - Resolution: Use Alembic env.py with proper target_metadata; verify version_table_schema; re-run migrations with explicit revision IDs
- Connection problems:
  - Symptom: Database connectivity errors
  - Resolution: Check DATABASE_URL computation; verify pool settings; confirm timezone and search_path are set

**Section sources**
- [database.py](file://app/core/database.py#L204-L247)
- [999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L159-L357)
- [env.py](file://database/migrations/env.py#L39-L90)

## Conclusion
The DRAFT™ Service database design balances multi-tenancy, scalability, and zero-knowledge compliance. Centralized schemas manage global templates and analytics, while per-tenant schemas isolate tenant data. Robust constraints, indexes, and RLS policies enforce data governance. Alembic migrations ensure controlled evolution. The design supports efficient validation workflows, comprehensive analytics, and secure access controls.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Data Lifecycle and Retention
- Validation analytics:
  - Retain metadata for reporting and compliance monitoring
  - Use tenant-scoped queries to anonymize data
- Templates:
  - Encrypted content retained per tenant policy
  - Usage statistics kept as metadata
- API keys:
  - Hashed keys retained until revocation; enforce expiration and rate limits

[No sources needed since this section provides general guidance]

### Security and Privacy
- Zero-knowledge architecture:
  - No document content stored; only metadata and encrypted templates
  - Email subjects hashed (SHA-256); raw content never stored
- Access control:
  - RLS policies restrict access by tenant and role
  - API keys with hashed secrets and rate limiting
- Encryption:
  - Fernet encryption for templates and rules sync (configuration keys managed securely)

**Section sources**
- [analytics_v2.py](file://app/models/analytics_v2.py#L32-L38)
- [999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L1-L358)
- [config.py](file://app/core/config.py#L59-L66)

### Migration and Schema Evolution
- Alembic configuration:
  - env.py registers models and sets version_table_schema
  - alembic.ini defines script locations and post-write hooks
- Initial schema:
  - 001_initial_schema_v2.py creates core tables and materialized view
- Incremental changes:
  - 004_add_email_validation_fields.py adds email-specific analytics fields
- Per-tenant migration:
  - apply_draft_schema_to_tenants.sql provides migration functions and batch operations

```mermaid
sequenceDiagram
participant Dev as "Developer"
participant Alembic as "Alembic CLI"
participant Env as "env.py"
participant DB as "PostgreSQL"
Dev->>Alembic : "alembic upgrade head"
Alembic->>Env : "load config and models"
Env->>DB : "configure connection and version schema"
DB-->>Env : "execute migrations"
Env-->>Alembic : "apply upgrades"
Alembic-->>Dev : "migration complete"
```

**Diagram sources**
- [env.py](file://database/migrations/env.py#L1-L91)
- [alembic.ini](file://alembic.ini#L1-L79)

**Section sources**
- [env.py](file://database/migrations/env.py#L1-L91)
- [alembic.ini](file://alembic.ini#L1-L79)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L1-L335)
- [004_add_email_validation_fields.py](file://database/migrations/versions/004_add_email_validation_fields.py#L1-L78)
- [apply_draft_schema_to_tenants.sql](file://database/migrations/apply_draft_schema_to_tenants.sql#L1-L330)

### Tenant Database Integration and Template Distribution
- Onboarding:
  - seed_draft_templates.sql loads state-specific and federal templates for new tenants
  - apply_draft_schema_to_tenants.sql migrates existing tenants and seeds templates
- Distribution:
  - Global templates are available to all tenants via RLS read policy
  - Tenant-specific templates remain isolated and governed by RLS

**Section sources**
- [seed_draft_templates.sql](file://database/seeds/seed_draft_templates.sql#L1-L542)
- [apply_draft_schema_to_tenants.sql](file://database/migrations/apply_draft_schema_to_tenants.sql#L1-L330)
- [999_rls_policies_draft_service.sql](file://supabase/migrations/999_rls_policies_draft_service.sql#L172-L195)

### Administration, Backups, and Monitoring
- Administration:
  - Use Alembic for schema changes; maintain version control
  - Monitor RLS policy effectiveness and compliance
- Backups:
  - Regular logical backups of tenant databases
  - Ensure encrypted templates are backed up with database
- Monitoring:
  - Track validation analytics and performance metrics
  - Use connection pooling and UTC timezone for consistent monitoring

[No sources needed since this section provides general guidance]