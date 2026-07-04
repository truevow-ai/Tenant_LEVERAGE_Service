# Indexes and Constraints

<cite>
**Referenced Files in This Document**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [analytics_v2.py](file://app/models/analytics_v2.py)
- [rules_service_v2.py](file://app/services/rules_service_v2.py)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [seed_draft_templates.sql](file://database/seeds/seed_draft_templates.sql)
- [apply_draft_schema_to_tenants.sql](file://database/migrations/apply_draft_schema_to_tenants.sql)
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
This document explains the database indexing and constraint system for the multi-tenant validation platform. It covers:
- Tenant isolation indexes and template inheritance indexes
- Validator hierarchy indexes optimized for multi-level scoping
- Composite indexes for common query patterns (tenant-document-type and template-practice-area)
- Business logic constraints enforcing template validation rules and tenant scoping
- Foreign key relationships and referential integrity
- Materialized view system for template inheritance statistics and refresh mechanisms
- Performance considerations and query optimization strategies
- Examples of index usage patterns and how they support the hierarchical validation workflow

## Project Structure
The indexing and constraints are defined in the schema and enforced by both the database and ORM models. The application services and endpoints leverage these indexes to optimize tenant-scoped queries and inheritance workflows.

```mermaid
graph TB
subgraph "Database Schema"
VR["validation_rules<br/>tenant_id, is_template,<br/>inherited_from_template_id,<br/>validator_level, practice_area,<br/>document_type, jurisdiction_*"]
VA["validation_analytics<br/>tenant_id, document_type,<br/>validated_at, source_type"]
MV["template_inheritance_stats<br/>materialized view"]
end
subgraph "Application Layer"
ORM["SQLAlchemy Models<br/>ValidationRule, ValidationAnalytics"]
SVC["Services<br/>GlobalRuleTemplatesService,<br/>TenantRulesService,<br/>TemplateInheritanceService"]
API["API Endpoints<br/>Template Inheritance"]
end
VR --> ORM
VA --> ORM
MV --> SVC
SVC --> API
API --> SVC
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L26-L155)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L26-L155)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)

## Core Components
- validation_rules: central table for both global templates and tenant-specific rules, with tenant scoping, template inheritance, and validator hierarchy fields
- validation_analytics: stores validation metadata (no document content) with tenant scoping and timestamps
- template_inheritance_stats: materialized view summarizing template inheritance across tenants
- ORM models: ValidationRule and ValidationAnalytics define indexes and constraints alongside the database schema
- Services and endpoints: enforce tenant isolation and drive queries that benefit from the indexes

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L26-L155)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)
- [analytics_v2.py](file://app/models/analytics_v2.py#L26-L71)

## Architecture Overview
The indexing strategy is aligned with the multi-tenant architecture and hierarchical validation workflow:
- Tenant isolation via tenant_id and is_template flags
- Template inheritance via inherited_from_template_id with referential integrity
- Validator hierarchy via validator_level and scoped fields (practice_area, document_type, jurisdiction)
- Composite indexes for frequent queries (tenant-document-type, template-practice-area)
- Materialized view for cross-tenant inheritance analytics

```mermaid
erDiagram
VALIDATION_RULES {
uuid id PK
uuid tenant_id
bool is_template
uuid inherited_from_template_id FK
int validator_level
varchar practice_area
varchar document_type
varchar jurisdiction_state
timestamptz created_at
timestamptz updated_at
}
VALIDATION_ANALYTICS {
uuid id PK
uuid tenant_id
varchar document_type
timestamptz validated_at
varchar source_type
}
VALIDATION_RULES }o--|| VALIDATION_RULES : "inherits from (self-ref)"
VALIDATION_RULES ||--o{ VALIDATION_ANALYTICS : "scoped by"
```

**Diagram sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L30-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L217-L273)

## Detailed Component Analysis

### Index Strategy for Tenant Isolation and Template Inheritance
- Tenant isolation indexes:
  - tenant_id: isolates tenant-specific rules
  - is_template: filters global templates vs tenant rules
  - inherited_from_template_id: supports inheritance queries
- Template inheritance index:
  - inherited_from_template_id with WHERE clause to index only non-null values
- Validator hierarchy indexes:
  - validator_level, practice_area, specialization, document_type, jurisdiction_state
  - Each index uses a WHERE clause to index only non-null values for selective coverage
- Status and selection filters:
  - is_active, is_enabled_for_validation, archived_at
- Performance indexes:
  - created_at, updated_at descending for time-series queries
- Composite indexes for common queries:
  - tenant_id + document_type
  - is_template + practice_area

These indexes enable efficient tenant-scoped queries, inheritance lookups, and hierarchical filtering.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L122-L155)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L117-L132)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L80-L97)

### Validator Hierarchy Indexes
- validator_level: supports level-based filtering and ordering
- practice_area, specialization, document_type, jurisdiction_state: each indexed with WHERE clause to target non-null values
- These indexes align with the 5-level validator hierarchy and enable targeted scoping during rule selection

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L129-L135)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L84-L89)

### Composite Indexes for Common Queries
- tenant_id + document_type: optimizes tenant-scoped rule retrieval by document type
- is_template + practice_area: optimizes browsing global templates filtered by practice area
- Additional analytics composite indexes:
  - tenant_id + validated_at DESC
  - tenant_id + document_type

These composite indexes reduce index scans and improve query performance for frequent filter combinations.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L147-L155)
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L130-L131)
- [analytics_v2.py](file://app/models/analytics_v2.py#L67-L68)

### Business Logic Constraints and Data Integrity
- Template validation rules:
  - is_template = TRUE requires template_name and tenant_id = NULL
  - is_template = FALSE requires tenant_id IS NOT NULL
- Severity and level constraints:
  - validator_level between 1 and 5
  - severity in ('error', 'warning', 'info')
- Zero-knowledge analytics:
  - content_uploaded must be FALSE
  - source_type restricted to predefined values
- Foreign key constraints:
  - inherited_from_template_id references validation_rules.id with ON DELETE SET NULL

These constraints ensure data integrity and enforce the intended architecture.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L102-L116)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L232-L238)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L66-L78)
- [analytics_v2.py](file://app/models/analytics_v2.py#L49-L57)

### Foreign Key Relationships and Referential Integrity
- Self-reference:
  - validation_rules.inherited_from_template_id -> validation_rules.id
  - ON DELETE SET NULL allows deletion of parent templates while preserving child rules
- Application services:
  - TemplateInheritanceService prevents duplicate inheritance attempts
  - Rule selection services filter by tenant_id and active/inherited status

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L103-L112)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L690-L715)

### Materialized View System for Template Inheritance Statistics
- Materialized view:
  - Aggregates inheritance counts, customization counts, and last-inherited timestamps
  - Groups by template identity and classification fields
- Refresh mechanism:
  - Function refresh_template_inheritance_stats performs concurrent refresh
  - Supports periodic or post-operation refreshes after inheritance changes
- Index on MV:
  - template_id index for efficient lookups by template

This system enables cross-tenant reporting and insights without expensive runtime joins.

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L351-L373)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L399-L405)

### Index Usage Patterns and Hierarchical Validation Workflow
- Browse global templates:
  - Filters by is_template = TRUE and tenant_id IS NULL
  - Uses is_template + practice_area composite index for efficient filtering
- Inherit template:
  - Checks for existing inheritance via tenant_id + inherited_from_template_id
  - Creates tenant-specific rule with inherited_from_template_id set
- Select rules for validation:
  - Filters by tenant_id, is_template = FALSE, is_active = TRUE, is_enabled_for_validation = TRUE
  - Applies document_type, practice_area, and jurisdiction filters leveraging hierarchy indexes
- Analytics queries:
  - Uses tenant_id + validated_at DESC and tenant_id + document_type composites for time-series and grouping

```mermaid
sequenceDiagram
participant Client as "Client App"
participant API as "Template Inheritance API"
participant Svc as "TemplateInheritanceService"
participant DB as "PostgreSQL"
Client->>API : POST /tenant/rule-templates/{id}/inherit
API->>Svc : inherit_template(template_id, customize)
Svc->>DB : SELECT is_template=TRUE AND tenant_id IS NULL
DB-->>Svc : Template record
Svc->>DB : SELECT tenant_id=? AND inherited_from_template_id=template.id
DB-->>Svc : Existing inherited rule?
alt Already inherited
Svc-->>API : 409 Conflict
else New inheritance
Svc->>DB : INSERT tenant-specific rule (inherited_from_template_id set)
DB-->>Svc : New rule
Svc-->>API : 201 Created (rule_id, inherited_at, is_customized)
end
API-->>Client : Response
```

**Diagram sources**
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L669-L745)

**Section sources**
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L61-L107)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L566-L630)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L763-L833)

### Indexes Supporting Analytics and Reporting
- validation_analytics indexes:
  - tenant_id, user_id, document_type, practice_area, validated_at, source_type, validation_passed
  - tenant_id + validated_at DESC and tenant_id + document_type composites
- These indexes support dashboards, trend analysis, and compliance monitoring

**Section sources**
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L275-L290)
- [analytics_v2.py](file://app/models/analytics_v2.py#L59-L71)

## Dependency Analysis
The indexing and constraints depend on:
- Database schema definitions and Alembic migrations
- ORM model definitions that mirror schema indexes and constraints
- Services that construct tenant-scoped queries aligned with the indexes
- Materialized view refresh triggers and functions

```mermaid
graph LR
Schema["Schema & Migrations"] --> ORM["ORM Models"]
ORM --> Services["Services"]
Services --> Endpoints["API Endpoints"]
Schema --> MV["Materialized View"]
MV --> Services
```

**Diagram sources**
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L27-L132)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L80-L97)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)

**Section sources**
- [001_initial_schema_v2.py](file://database/migrations/versions/001_initial_schema_v2.py#L27-L132)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L80-L97)
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L300)

## Performance Considerations
- Use composite indexes for multi-column filters (tenant_id + document_type, is_template + practice_area)
- Leverage WHERE clauses on indexes to target non-null values for selective coverage
- Prefer tenant-scoped queries with tenant_id to avoid full-table scans
- Use materialized view refresh during low-traffic periods or after bulk inheritance operations
- Monitor query plans to ensure index usage for inheritance and hierarchy filters
- Keep updated_at auto-updated via triggers to support time-based analytics

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Duplicate inheritance errors:
  - Symptom: 409 Conflict when inheriting a template already inherited by the tenant
  - Cause: Service enforces uniqueness of inheritance per tenant
  - Resolution: Check existing inherited rule before attempting inheritance
- Missing inheritance data:
  - Symptom: Inherited rule not found despite template being present
  - Cause: tenant_id mismatch or archived template
  - Resolution: Verify tenant_id and is_active flags
- Slow analytics queries:
  - Symptom: Slow aggregation on validation_analytics
  - Cause: Missing tenant_id + validated_at DESC composite index
  - Resolution: Ensure analytics composite indexes are present and used
- Materialized view stale data:
  - Symptom: Inheritance stats outdated
  - Cause: MV not refreshed after inheritance operations
  - Resolution: Invoke refresh_template_inheritance_stats concurrently

**Section sources**
- [rules_service_v2.py](file://app/services/rules_service_v2.py#L690-L715)
- [template_inheritance.py](file://app/api/v1/endpoints/template_inheritance.py#L174-L195)
- [draft_v2_correct.sql](file://database/schemas/draft_v2_correct.sql#L399-L405)

## Conclusion
The indexing and constraint system is designed to support a robust, multi-tenant validation platform with strong tenant isolation, efficient template inheritance, and scalable analytics. The composite indexes and WHERE-clause optimizations enable fast tenant-scoped queries, while business logic constraints and foreign keys maintain data integrity. The materialized view system provides efficient cross-tenant insights, and the refresh mechanism keeps statistics current. Together, these components power the hierarchical validation workflow with predictable performance and clear data governance.