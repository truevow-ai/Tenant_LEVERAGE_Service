# Deployment Topology

<cite>
**Referenced Files in This Document**
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [app/main.py](file://app/main.py)
- [alembic.ini](file://alembic.ini)
- [database/migrations/env.py](file://database/migrations/env.py)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md)
- [database/schemas/draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql)
- [database/schemas/draft.sql](file://database/schemas/draft.sql)
- [database/migrations/apply_draft_schema_to_tenants.sql](file://database/migrations/apply_draft_schema_to_tenants.sql)
- [database/README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md)
- [requirements.txt](file://requirements.txt)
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
This document describes the deployment topology for the TrueVow DRAFT™ Service. It covers infrastructure requirements for PostgreSQL, connection pooling, and tenant database isolation. It explains the deployment architecture for multiple tenant applications with separate database schemas and rule configurations, and outlines containerization and orchestration strategies for scalable deployments. It also documents the database migration system using Alembic, schema evolution patterns, and tenant database application processes. Infrastructure diagrams illustrate relationships among SaaS Admin, Tenant Applications, and the DRAFT service backend. High availability, backup, monitoring, and disaster recovery considerations are included, along with deployment checklists and production readiness validation steps.

## Project Structure
The DRAFT Service is a FastAPI application with a modular structure:
- Core configuration and database management live under app/core
- API endpoints are organized under app/api/v1
- Database schema and migrations are under database/
- Deployment and operational documentation is under docs/deployment
- Containerization and orchestration examples are provided in the deployment guide

```mermaid
graph TB
subgraph "Application"
A["app/main.py"]
B["app/core/config.py"]
C["app/core/database.py"]
D["app/api/v1/router.py"]
end
subgraph "Database"
E["PostgreSQL"]
F["alembic.ini"]
G["database/migrations/env.py"]
H["database/schemas/draft_per_tenant.sql"]
I["database/migrations/apply_draft_schema_to_tenants.sql"]
end
subgraph "Docs"
J["docs/deployment/DEPLOYMENT_GUIDE.md"]
end
A --> B
A --> C
A --> D
D --> C
C --> E
F --> G
G --> E
H --> E
I --> E
J --> A
J --> E
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [alembic.ini](file://alembic.ini#L1-L79)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)
- [database/schemas/draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L1-L497)
- [database/migrations/apply_draft_schema_to_tenants.sql](file://database/migrations/apply_draft_schema_to_tenants.sql#L1-L330)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)

## Core Components
- Configuration management: centralizes environment-driven settings, including database URLs, secrets, CORS, rate limits, and logging.
- Database connectivity: manages SQLAlchemy engine, connection pooling, session lifecycle, and zero-knowledge compliance checks.
- Application lifecycle: FastAPI app with middleware, exception handlers, and health endpoints.
- Migration system: Alembic-driven schema evolution with environment-aware configuration and version table schema.

Key configuration highlights:
- Database URL resolution supports multiple environment variables and normalization for the psycopg3 driver.
- Connection pooling parameters are configurable via environment variables.
- Zero-knowledge compliance enforces that no document content is stored.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/main.py](file://app/main.py#L1-L252)
- [alembic.ini](file://alembic.ini#L1-L79)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)

## Architecture Overview
The DRAFT Service supports a per-tenant database architecture:
- Each tenant operates with its own database containing the draft schema.
- The service connects to the tenant’s database using a tenant-scoped database URL.
- Alembic migrations evolve tenant schemas independently.
- SaaS Admin and Tenant Applications communicate with the DRAFT service via authenticated endpoints.

```mermaid
graph TB
subgraph "SaaS Admin"
SA["Admin UI / API"]
end
subgraph "Tenant Applications"
TA1["Tenant App A"]
TA2["Tenant App B"]
end
subgraph "DRAFT Service"
API["FastAPI App"]
CFG["Settings"]
DBM["Database Manager"]
end
subgraph "PostgreSQL"
TDB1["Tenant DB A"]
TDB2["Tenant DB B"]
end
SA --> API
TA1 --> API
TA2 --> API
API --> CFG
API --> DBM
DBM --> TDB1
DBM --> TDB2
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [database/schemas/draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L1-L497)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)

## Detailed Component Analysis

### Database Configuration and Connection Pooling
- The configuration class resolves the database URL from multiple sources, normalizes it, and injects the psycopg3 driver variant.
- Connection pooling is configured via environment variables for pool size and overflow, with pre-ping enabled for connection health.
- Session factory initializes lazily and binds to the engine; search_path is set to the draft schema plus public.

```mermaid
flowchart TD
Start(["Load Settings"]) --> ResolveURL["Resolve DATABASE_URL<br/>or TENANT_APPLICATION_* URLs"]
ResolveURL --> Normalize["Normalize URL<br/>psycopg driver injection"]
Normalize --> CreateEngine["Create SQLAlchemy Engine<br/>with pool settings"]
CreateEngine --> SetSession["Set search_path to draft, public"]
SetSession --> LazySession["Lazy Session Factory"]
LazySession --> End(["Ready"])
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/database.py](file://app/core/database.py#L52-L100)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L35-L48)
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/database.py](file://app/core/database.py#L52-L100)

### Tenant Database Isolation and Schema
- The per-tenant schema defines four core tables: validation_rules, template_library, validation_history, and rule_sets.
- Functions and views support rule retrieval, template application, and analytics summarization.
- Migration scripts apply the schema to tenant databases and seed state-specific templates.

```mermaid
erDiagram
DRAFT_SCHEMA {
string name
}
VALIDATION_RULES {
uuid id PK
string rule_name
string rule_type
string document_type
jsonb rule_config
string severity
boolean is_active
boolean is_archived
timestampz created_at
timestampz updated_at
}
TEMPLATE_LIBRARY {
uuid id PK
string template_name
string template_category
string state
jsonb rules
string template_source
integer times_used
timestampz last_used_at
boolean is_active
}
VALIDATION_HISTORY {
uuid id PK
string document_type
string source_type
boolean validation_passed
integer errors_count
integer warnings_count
integer total_rules_checked
uuid[] rules_applied
jsonb errors
jsonb warnings
jsonb info
timestampz validated_at
}
RULE_SETS {
uuid id PK
string rule_set_name
string document_type
uuid[] rule_ids
boolean is_default
boolean is_active
}
DRAFT_SCHEMA ||--o{ VALIDATION_RULES : "contains"
DRAFT_SCHEMA ||--o{ TEMPLATE_LIBRARY : "contains"
DRAFT_SCHEMA ||--o{ VALIDATION_HISTORY : "contains"
DRAFT_SCHEMA ||--o{ RULE_SETS : "contains"
```

**Diagram sources**
- [database/schemas/draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L22-L249)

**Section sources**
- [database/schemas/draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L1-L497)
- [database/README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L1-L394)

### Database Migration System (Alembic)
- Alembic configuration loads the database URL from settings and targets the draft schema for version tables.
- The environment script registers models and sets the target metadata for migrations.
- Migration scripts support applying the schema to tenants and seeding templates.

```mermaid
sequenceDiagram
participant Dev as "Developer"
participant Alembic as "Alembic CLI"
participant Env as "env.py"
participant Settings as "Settings"
participant DB as "PostgreSQL"
Dev->>Alembic : "alembic upgrade head"
Alembic->>Env : "load_config()"
Env->>Settings : "get_settings()"
Settings-->>Env : "database_url_computed"
Env->>DB : "configure connection with version_table_schema='draft'"
DB-->>Env : "connection"
Env->>DB : "run_migrations()"
DB-->>Dev : "migration status"
```

**Diagram sources**
- [alembic.ini](file://alembic.ini#L33-L34)
- [database/migrations/env.py](file://database/migrations/env.py#L27-L83)

**Section sources**
- [alembic.ini](file://alembic.ini#L1-L79)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)

### Containerization Strategy
- The deployment guide provides a minimal Dockerfile and docker-compose example.
- The container exposes the service port and runs via Uvicorn.
- The compose file demonstrates linking the service to a PostgreSQL service with persistent volume.

```mermaid
graph TB
subgraph "Container Runtime"
SVC["draft-service container"]
PG["postgres:14 container"]
end
SVC --> |connects to| PG
SVC -.->|"exposes"| PORT["8000/tcp"]
```

**Diagram sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L395-L456)

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L393-L456)

### Orchestration Patterns
- The deployment guide recommends Uvicorn workers for production and includes health checks and API documentation endpoints.
- For orchestration, deploy multiple replicas behind a load balancer, expose the health endpoint for probes, and mount persistent volumes for logs.

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L299-L344)

### Zero-Knowledge Compliance and Security
- The configuration validates that no document content storage keys are present.
- Database-level checks prevent forbidden columns from appearing in the draft schema.
- API keys are required for all endpoints; rate limiting is configurable.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/database.py](file://app/core/database.py#L204-L246)
- [app/main.py](file://app/main.py#L137-L147)

## Dependency Analysis
The application depends on FastAPI, SQLAlchemy, Alembic, and PostgreSQL. The database layer depends on configuration for URL resolution and connection pooling. Alembic depends on environment configuration to target the correct schema.

```mermaid
graph LR
FastAPI["FastAPI"] --> AppMain["app/main.py"]
AppMain --> Config["app/core/config.py"]
AppMain --> DBMgr["app/core/database.py"]
DBMgr --> SQLAlchemy["SQLAlchemy"]
SQLAlchemy --> Postgres["PostgreSQL"]
Alembic["Alembic"] --> DBMgr
Alembic --> Config
Config --> Settings["Settings"]
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [alembic.ini](file://alembic.ini#L1-L79)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [alembic.ini](file://alembic.ini#L1-L79)

## Performance Considerations
- Connection pooling: tune DATABASE_POOL_SIZE and DATABASE_MAX_OVERFLOW according to expected concurrency and database capacity.
- Search path and indexes: the database manager sets search_path to draft, public; ensure indexes exist on frequently queried columns.
- Logging and observability: enable structured logging and consider integrating with a log aggregation platform.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection failures: verify DATABASE_URL format, credentials, and network reachability; confirm the database is accepting connections.
- Migration failures: check current migration version, downgrade and re-run, or reset the schema after backing up.
- API key authentication failures: validate key format and presence in the database; regenerate keys if necessary.

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L510-L551)

## Conclusion
The DRAFT Service is designed for per-tenant database isolation with a robust configuration and migration system. The deployment guide provides practical steps for environment setup, database provisioning, migrations, containerization, and operational checks. Adhering to the zero-knowledge architecture and following the production readiness checklist ensures secure, scalable, and maintainable deployments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Infrastructure Diagrams

#### Multi-Tenant Deployment Topology
```mermaid
graph TB
subgraph "SaaS Admin"
SA_Admin["SaaS Admin UI"]
end
subgraph "Tenant A"
TA_AppA["Tenant App A"]
TA_DB_A["Tenant DB A"]
end
subgraph "Tenant B"
TA_AppB["Tenant App B"]
TA_DB_B["Tenant DB B"]
end
subgraph "DRAFT Service"
DS_API["DRAFT API"]
DS_DB["Connection Pool"]
end
SA_Admin --> DS_API
TA_AppA --> DS_API
TA_AppB --> DS_API
DS_API --> DS_DB
DS_DB --> TA_DB_A
DS_DB --> TA_DB_B
```

**Diagram sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)
- [database/schemas/draft_per_tenant.sql](file://database/schemas/draft_per_tenant.sql#L1-L497)

### High Availability, Backups, Monitoring, and DR
- High availability: run multiple service replicas behind a load balancer; use health checks for liveness/readiness.
- Backups: schedule regular logical backups of tenant databases; test restore procedures.
- Monitoring: collect application logs and database metrics; alert on connection saturation and migration failures.
- Disaster recovery: maintain offsite backups; define RPO/RTO targets; practice failover drills.

[No sources needed since this section provides general guidance]

### Deployment Checklist
- Pre-deployment
  - Confirm PostgreSQL 14+ is available and reachable
  - Create tenant databases and users
  - Generate API keys for SaaS Admin and tenants
- Database setup
  - Run Alembic migrations targeting the draft schema
  - Seed templates for each tenant
- Service deployment
  - Build and run containers or deploy to orchestrator
  - Configure environment variables and secrets
  - Verify health endpoint and API documentation
- Post-deployment
  - Validate admin and tenant endpoints
  - Confirm logs and metrics collection
  - Schedule backups and monitor performance

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L9-L507)

### Production Readiness Validation
- Environment configuration management
  - Use separate .env files per environment
  - Store secrets externally and inject via environment variables
- Security hardening
  - Enforce HTTPS, strict CORS, and rate limiting
  - Rotate API keys periodically
- Operational excellence
  - Automate migrations and backups
  - Establish alerting and runbooks

**Section sources**
- [app/core/config.py](file://app/core/config.py#L59-L66)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L555-L568)