# Admin Management Endpoints

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/api/v1/router.py](file://app/api/v1/router.py)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py)
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py)
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/core/auth_v2.py](file://app/core/auth_v2.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/models/analytics_v2.py](file://app/models/analytics_v2.py)
- [app/services/compliance.py](file://app/services/compliance.py)
- [app/services/analytics.py](file://app/services/analytics.py)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py)
- [app/core/database.py](file://app/core/database.py)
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
This document provides comprehensive API documentation for administrative management endpoints that enable SaaS Admin users to manage validation rules and templates, monitor compliance, and generate analytics. It covers HTTP methods, URL patterns, request/response schemas, parameter specifications, role-based access controls, audit logging, data export capabilities, integration patterns, and performance considerations for large-scale compliance monitoring.

## Project Structure
The administrative endpoints are organized under the API v1 router and grouped by functional domains:
- Admin rule templates management
- Admin template management
- Admin analytics dashboard
- Admin compliance reporting and audit trails
- Legacy admin endpoints for validation rules and templates

```mermaid
graph TB
subgraph "API v1 Router"
A["/api/v1/admin/*"]
B["/api/v1/admin/rule-templates/*"]
C["/api/v1/admin/templates/*"]
D["/api/v1/admin/analytics/*"]
E["/api/v1/admin/draft/compliance/*"]
end
subgraph "Endpoints"
A1["Validation Rules CRUD<br/>POST/GET/PUT/DELETE /admin/validation-rules"]
B1["Global Rule Templates<br/>GET/POST/PUT/DELETE /admin/rule-templates"]
C1["Template Library<br/>GET /admin/rule-templates/library"]
C2["Template Stats<br/>GET /admin/templates/stats"]
C3["Template CRUD<br/>GET/POST/PUT/DELETE /admin/templates"]
D1["Analytics Dashboard<br/>GET /admin/analytics"]
E1["Compliance Reports<br/>GET/POST /admin/draft/compliance/reports"]
E2["Audit Trail<br/>GET /admin/draft/compliance/audit-trail"]
E3["Compliance Stats<br/>GET /admin/draft/compliance/stats"]
E4["Report Export<br/>GET /admin/draft/compliance/reports/{id}/export"]
end
A --> A1
B --> B1
B --> C1
C --> C2
C --> C3
D --> D1
E --> E1
E --> E2
E --> E3
E --> E4
```

**Diagram sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L36-L52)
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L228)
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L70-L284)
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L22-L452)
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L24-L568)

**Section sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L24-L65)
- [app/main.py](file://app/main.py#L203-L203)

## Core Components
- Role-based access control enforces SaaS Admin-only access to administrative endpoints via API key authentication.
- Data models support both global rule templates (SaaS Admin) and tenant-specific rules with inheritance.
- Services encapsulate business logic for compliance reporting, analytics aggregation, and template management.
- Zero-knowledge architecture ensures document content and client data are never stored.

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L242)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [app/models/analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [app/services/compliance.py](file://app/services/compliance.py#L20-L314)
- [app/services/analytics.py](file://app/services/analytics.py#L19-L331)

## Architecture Overview
Administrative workflows are secured by API key authentication and authorization. SaaS Admin users authenticate with admin-level API keys and perform operations scoped to global templates and compliance analytics. Tenant isolation helpers ensure admin access while preventing unauthorized tenant data access.

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin Client"
participant API as "FastAPI Router"
participant Auth as "require_admin_access"
participant DB as "Database Session"
participant Service as "Compliance/Analytics Service"
Admin->>API : "HTTP Request with Bearer API Key"
API->>Auth : "Validate API key and access level"
Auth-->>API : "Admin key data (access_level=admin)"
API->>DB : "Execute database query"
DB-->>API : "Query results"
API->>Service : "Invoke service method"
Service-->>API : "Processed data"
API-->>Admin : "HTTP Response"
```

**Diagram sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L242)
- [app/api/v1/router.py](file://app/api/v1/router.py#L36-L52)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L172-L368)
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)

## Detailed Component Analysis

### Admin Rule Templates Management
- Purpose: Create, update, list, and archive global rule templates; browse template library.
- Authentication: Admin-only.
- Key endpoints:
  - GET /api/v1/admin/rule-templates
  - GET /api/v1/admin/rule-templates/{id}
  - POST /api/v1/admin/rule-templates
  - PUT /api/v1/admin/rule-templates/{id}
  - DELETE /api/v1/admin/rule-templates/{id}
  - GET /api/v1/admin/rule-templates/library
  - GET /api/v1/admin/rule-templates/health

Parameters and schemas:
- CreateRuleTemplateRequest: template_name, template_description, validator_level, validator_name, validator_type, practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county, jurisdiction_court, validator_config, error_message, warning_message, info_message, severity.
- UpdateRuleTemplateRequest: template_name, template_description, validator_config, error_message, warning_message, info_message, severity, is_active.

Operational notes:
- Versioning increments on updates; inherited tenant rules remain unaffected until re-inherited.
- Archive behavior marks templates inactive and prevents new inheritance.

```mermaid
sequenceDiagram
participant Admin as "SaaS Admin"
participant API as "admin_rule_templates"
participant Service as "GlobalRuleTemplatesService"
participant DB as "Database"
Admin->>API : "POST /admin/rule-templates"
API->>Service : "create_template(template_data)"
Service->>DB : "INSERT ValidationRule (is_template=true)"
DB-->>Service : "New template record"
Service-->>API : "Template metadata"
API-->>Admin : "201 Created with id/version"
```

**Diagram sources**
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L148-L183)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L128-L170)

**Section sources**
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L70-L284)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L32-L240)

### Admin Template Management (Legacy)
- Purpose: Manage global templates with inheritance counts and statistics.
- Authentication: Admin-only.
- Endpoints:
  - GET /api/v1/admin/templates/stats
  - GET /api/v1/admin/templates
  - POST /api/v1/admin/templates
  - PUT /api/v1/admin/templates/{template_id}
  - DELETE /api/v1/admin/templates/{template_id}
  - GET /api/v1/admin/templates/{template_id}

Operational notes:
- Statistics include total templates, active templates, practice areas, total rules, and most inherited template.
- Deletion affects inherited rules by removing the template but not the tenant rules that inherited from it.

**Section sources**
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L22-L452)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L555-L745)

### Admin Validation Rules Management (Legacy)
- Purpose: Create, list, update, and archive validation rules.
- Authentication: Admin-only.
- Endpoints:
  - POST /api/v1/admin/validation-rules
  - GET /api/v1/admin/validation-rules
  - PUT /api/v1/admin/validation-rules/{rule_id}
  - DELETE /api/v1/admin/validation-rules/{rule_id}

Parameters and schemas:
- CreateValidationRuleRequest: validator_level, validator_name, practice_area, specialization, document_type, jurisdiction_state, jurisdiction_county, jurisdiction_court, validator_config, error_message, warning_message, info_message, severity, is_required, notes.
- UpdateValidationRuleRequest: validator_config, error_message, warning_message, info_message, severity, is_active, is_required, notes.

**Section sources**
- [app/api/v1/endpoints/admin.py](file://app/api/v1/endpoints/admin.py#L83-L228)

### Admin Analytics Dashboard
- Purpose: Retrieve comprehensive validation analytics across all tenants for dashboard consumption.
- Authentication: Admin-only.
- Endpoint:
  - GET /api/v1/admin/analytics

Query parameters:
- from_date: ISO date (optional)
- to_date: ISO date (optional)

Response includes:
- Overview metrics with trends (total validations, success rate, active tenants, average validation time)
- Practice area distribution
- Document type distribution
- Severity distribution
- Top failing rules
- Tenant usage
- Timeline data

**Section sources**
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)
- [app/services/analytics.py](file://app/services/analytics.py#L119-L199)

### Admin DRAFT Compliance Monitoring
- Purpose: Generate compliance reports, retrieve audit trails, and export reports.
- Authentication: Admin-only.
- Endpoints:
  - GET /api/v1/admin/draft/compliance/stats
  - GET /api/v1/admin/draft/compliance/reports
  - POST /api/v1/admin/draft/compliance/reports
  - GET /api/v1/admin/draft/compliance/reports/{report_id}
  - GET /api/v1/admin/draft/compliance/reports/{report_id}/export
  - GET /api/v1/admin/draft/compliance/audit-trail

Report generation parameters:
- from_date: Required (ISO date)
- to_date: Required (ISO date)
- tenant_id: Optional (UUID)
- practice_area: Optional

Export formats:
- pdf, csv, json (pdf currently returns JSON note)

Audit trail parameters:
- tenant_id: Optional
- action_type: Optional
- from_date: Optional
- to_date: Optional
- limit: Optional (default 100)

**Section sources**
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L24-L568)
- [app/services/compliance.py](file://app/services/compliance.py#L39-L131)

## Dependency Analysis
Administrative endpoints depend on:
- Authentication: require_admin_access validates API key and enforces admin-only access.
- Database: SQLAlchemy sessions for data persistence and queries.
- Services: Business logic for compliance reporting, analytics aggregation, and template management.
- Models: ValidationRule and ValidationAnalytics define schema and constraints.

```mermaid
graph TB
AdminRT["admin_rule_templates.py"] --> SRV1["rules_service_v2.py"]
AdminT["admin_templates.py"] --> SRV1
AdminA["admin_analytics.py"] --> SRV2["analytics.py"]
AdminC["admin_compliance.py"] --> SRV3["compliance.py"]
AdminLegacy["admin.py"] --> DB["SQLAlchemy Session"]
AdminRT --> DB
AdminT --> DB
AdminA --> DB
AdminC --> DB
Auth["auth_v2.py"] --> AdminRT
Auth --> AdminT
Auth --> AdminA
Auth --> AdminC
Auth --> AdminLegacy
```

**Diagram sources**
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L22-L27)
- [app/api/v1/endpoints/admin_templates.py](file://app/api/v1/endpoints/admin_templates.py#L13-L19)
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L13-L18)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L15-L19)
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L242)

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L242)
- [app/core/database.py](file://app/core/database.py#L141-L161)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L520)
- [app/models/analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)

## Performance Considerations
- Pagination and limits: Many endpoints support skip/limit parameters to control result sizes.
- Filtering: Use query parameters to narrow datasets (e.g., practice_area, document_type, jurisdiction_state, status).
- Aggregation queries: Compliance and analytics endpoints perform aggregations; ensure appropriate indexes exist on filtered columns.
- Batch operations: Prefer bulk operations where supported to reduce round trips.
- Caching: Consider caching frequently accessed template libraries and compliance summaries.
- Database tuning: Adjust connection pool sizes and timeouts for high-throughput environments.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Authentication failures:
  - Ensure Authorization header uses Bearer token format with a valid admin API key.
  - Confirm API key is active, not expired, and not revoked.
- Access denied:
  - Admin-only endpoints reject non-admin keys; verify access_level is admin.
- Database connectivity:
  - Use health endpoints to verify database status.
  - Check connection pool configuration and network connectivity.
- Compliance report generation:
  - Validate from_date and to_date formats and ranges.
  - Confirm tenant_id format if filtering by tenant.
- Export failures:
  - Verify requested format is supported (pdf, csv, json).
  - Check server logs for detailed error messages.

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L130-L201)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L414-L491)
- [app/main.py](file://app/main.py#L221-L234)

## Conclusion
The administrative management endpoints provide a secure, scalable foundation for SaaS Admin oversight of validation rules, templates, analytics, and compliance. By leveraging role-based access control, robust data models, and service-layer abstractions, the system supports large-scale compliance monitoring while maintaining strict zero-knowledge architecture principles.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Administrative Workflows

#### Template Publishing Workflow
- Create a global rule template via POST /api/v1/admin/rule-templates with validator configuration.
- Publish template to the library; tenants can browse and inherit.
- Update template to refine validation logic; version increments automatically.
- Archive template to prevent new inheritance while preserving existing tenant rules.

```mermaid
flowchart TD
Start(["Start"]) --> Create["POST /admin/rule-templates"]
Create --> Publish["Template available in library"]
Publish --> Update["PUT /admin/rule-templates/{id}"]
Update --> Archive["DELETE /admin/rule-templates/{id}"]
Archive --> End(["End"])
```

**Diagram sources**
- [app/api/v1/endpoints/admin_rule_templates.py](file://app/api/v1/endpoints/admin_rule_templates.py#L148-L245)
- [app/services/rules_service_v2.py](file://app/services/rules_service_v2.py#L172-L240)

#### Analytics Dashboard Query Workflow
- Query GET /api/v1/admin/analytics with optional date range filters.
- Review overview metrics, distributions, top failing rules, and timeline charts.
- Use filters to focus on specific practice areas or document types.

**Section sources**
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)
- [app/services/analytics.py](file://app/services/analytics.py#L119-L199)

#### Compliance Report Generation Workflow
- POST /api/v1/admin/draft/compliance/reports with from_date, to_date, optional tenant_id/practice_area.
- Retrieve report via GET /admin/draft/compliance/reports/{report_id}.
- Export report in pdf, csv, or json via GET /admin/draft/compliance/reports/{report_id}/export.

**Section sources**
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L172-L491)
- [app/services/compliance.py](file://app/services/compliance.py#L39-L131)

### Role-Based Access Controls
- Admin API keys:
  - Access level: admin
  - Scope: All tenants
  - Capabilities: Manage global templates, view analytics, generate compliance reports
- Tenant API keys:
  - Access level: tenant
  - Scope: Own tenant only
  - Capabilities: Manage tenant-specific rules and templates

**Section sources**
- [app/core/auth_v2.py](file://app/core/auth_v2.py#L208-L286)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L426-L518)

### Audit Logging Requirements
- ValidationAnalytics captures metadata-only events (no document content).
- Audit trail endpoint aggregates validation events with timestamps, tenant identifiers, and result details.
- Zero-knowledge compliance enforced by schema constraints and runtime checks.

**Section sources**
- [app/models/analytics_v2.py](file://app/models/analytics_v2.py#L26-L375)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L494-L568)
- [app/core/database.py](file://app/core/database.py#L204-L246)

### Data Export Capabilities
- Supported formats: pdf, csv, json
- Export endpoint: GET /api/v1/admin/draft/compliance/reports/{report_id}/export
- Note: PDF generation placeholder returns JSON with explanatory note

**Section sources**
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L414-L491)

### Integration Patterns
- SaaS Admin dashboards:
  - Use GET /admin/analytics for dashboard widgets
  - Use GET /admin/draft/compliance/stats for compliance overview
- Third-party compliance systems:
  - Integrate via POST /admin/draft/compliance/reports for scheduled report generation
  - Consume audit trail via GET /admin/draft/compliance/audit-trail for external monitoring

**Section sources**
- [app/api/v1/router.py](file://app/api/v1/router.py#L36-L52)
- [app/api/v1/endpoints/admin_analytics.py](file://app/api/v1/endpoints/admin_analytics.py#L23-L296)
- [app/api/v1/endpoints/admin_compliance.py](file://app/api/v1/endpoints/admin_compliance.py#L24-L568)