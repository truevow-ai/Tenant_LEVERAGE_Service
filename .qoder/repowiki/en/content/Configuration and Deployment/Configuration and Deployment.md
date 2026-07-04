# Configuration and Deployment

<cite>
**Referenced Files in This Document**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md)
- [config.py](file://app/core/config.py)
- [database.py](file://app/core/database.py)
- [main.py](file://app/main.py)
- [security_middleware.py](file://app/core/security_middleware.py)
- [router.py](file://app/api/v1/router.py)
- [requirements.txt](file://requirements.txt)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts)
- [tenant-app-api-config.js](file://config/tenant-app-api-config.js)
- [tenant-app-routing.py](file://config/tenant-app-routing.py)
- [configure-all.ps1](file://scripts/configure-all.ps1)
- [integrate-all.ps1](file://scripts/integrate-all.ps1)
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md)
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
This document provides comprehensive configuration and deployment guidance for the TrueVow DRAFT™ Service. It covers environment configuration management, database setup, security settings, containerization, load balancing and scaling, integration with tenant applications and the SaaS Admin dashboard, production deployment guidelines, monitoring and maintenance, secrets management, troubleshooting, performance optimization, capacity planning, backup and disaster recovery, security hardening, compliance validation, CI/CD and blue-green deployments, and health check and alerting.

## Project Structure
The DRAFT Service is a FastAPI application with modular components:
- Core configuration and environment management
- Database connection and session management
- Security middleware for API key handling, request limits, timeouts, and audit logging
- API routers aggregating tenant and admin endpoints
- Scripts for configuration and integration
- Configuration files for SaaS Admin and Tenant App integrations
- Database schema and migration assets

```mermaid
graph TB
subgraph "Application"
MAIN["app/main.py"]
CFG["app/core/config.py"]
DB["app/core/database.py"]
SEC["app/core/security_middleware.py"]
APIR["app/api/v1/router.py"]
end
subgraph "Configurations"
TS["config/saas-admin-api-config.ts"]
JS["config/tenant-app-api-config.js"]
PY["config/tenant-app-routing.py"]
end
subgraph "Scripts"
CFGALL["scripts/configure-all.ps1"]
INTALL["scripts/integrate-all.ps1"]
end
subgraph "Database Assets"
DBREAD["database/README_PHASE1_COMPLETE.md"]
end
MAIN --> CFG
MAIN --> DB
MAIN --> SEC
MAIN --> APIR
APIR --> TS
APIR --> JS
CFGALL --> TS
CFGALL --> JS
INTALL --> PY
DB --> DBREAD
```

**Diagram sources**
- [main.py](file://app/main.py#L1-L252)
- [config.py](file://app/core/config.py#L1-L367)
- [database.py](file://app/core/database.py#L1-L284)
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [router.py](file://app/api/v1/router.py#L1-L84)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)
- [tenant-app-routing.py](file://config/tenant-app-routing.py#L1-L42)
- [configure-all.ps1](file://scripts/configure-all.ps1#L1-L39)
- [integrate-all.ps1](file://scripts/integrate-all.ps1#L1-L39)
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L1-L394)

**Section sources**
- [main.py](file://app/main.py#L1-L252)
- [config.py](file://app/core/config.py#L1-L367)
- [database.py](file://app/core/database.py#L1-L284)
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [router.py](file://app/api/v1/router.py#L1-L84)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)
- [tenant-app-routing.py](file://config/tenant-app-routing.py#L1-L42)
- [configure-all.ps1](file://scripts/configure-all.ps1#L1-L39)
- [integrate-all.ps1](file://scripts/integrate-all.ps1#L1-L39)
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L1-L394)

## Core Components
- Configuration management loads environment variables and validates settings, including database URL computation, secret key derivation, encryption keys, CORS, rate limiting, analytics, compliance monitoring, and logging.
- Database connection management provides lazy initialization, connection pooling, UTC timezone enforcement, schema search path, and zero-knowledge compliance checks.
- Security middleware enforces API key extraction (Bearer or X-API-Key), UUID validation, request size limits, timeouts, audit logging, error sanitization, and security headers.
- API router aggregates tenant and admin endpoints under a single prefix.
- Deployment guide outlines environment setup, database creation and migrations, API key generation, seeding, service startup, Docker deployment, monitoring, verification checklist, troubleshooting, and security checklist.

**Section sources**
- [config.py](file://app/core/config.py#L1-L367)
- [database.py](file://app/core/database.py#L1-L284)
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [router.py](file://app/api/v1/router.py#L1-L84)
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)

## Architecture Overview
The DRAFT Service is a standalone FastAPI application with:
- Zero-knowledge architecture: documents are never stored on the server.
- Centralized database with tenant isolation via API keys and tenant-scoped records.
- REST API secured with API keys (admin and tenant).
- Integration points for SaaS Admin and Tenant Applications.

```mermaid
graph TB
subgraph "External Clients"
SAAS["SaaS Admin Dashboard"]
TENANT["Tenant Application"]
CLIENT["Browser Extension / Desktop App / Word Add-in"]
end
subgraph "DRAFT Service"
MAIN["FastAPI App (app/main.py)"]
CFG["Settings (app/core/config.py)"]
DB["DB Engine & Sessions (app/core/database.py)"]
SEC["Security Middleware (app/core/security_middleware.py)"]
APIR["API Router (app/api/v1/router.py)"]
end
subgraph "Database"
PG["PostgreSQL (draft schema)"]
end
SAAS --> |Admin API| MAIN
TENANT --> |Tenant API| MAIN
CLIENT --> |Client-Side Validation| MAIN
MAIN --> CFG
MAIN --> DB
MAIN --> SEC
MAIN --> APIR
APIR --> PG
```

**Diagram sources**
- [main.py](file://app/main.py#L1-L252)
- [config.py](file://app/core/config.py#L1-L367)
- [database.py](file://app/core/database.py#L1-L284)
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [router.py](file://app/api/v1/router.py#L1-L84)
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L1-L394)

## Detailed Component Analysis

### Configuration Management
- Loads settings from .env and .env.local files with case sensitivity and ignores extras.
- Computes database URL prioritizing external pooler URL, then standard DATABASE_URL, then tenant naming, then individual host/port/user/password.
- Derives SECRET_KEY from SECRET_KEY or DRAFT_SERVICE_API_KEY fallback.
- Generates API key and rules encryption keys with production enforcement and development fallbacks.
- Validates zero-knowledge compliance by forbidding document storage configuration keys.
- Provides computed lists for CORS origins/methods and environment validators.

```mermaid
flowchart TD
Start(["Load Settings"]) --> CheckEnv["Validate APP_ENVIRONMENT"]
CheckEnv --> ComputeDBURL["Compute DATABASE_URL"]
ComputeDBURL --> DBURLSet{"DATABASE_URL set?"}
DBURLSet --> |Yes| UseDBURL["Use provided DATABASE_URL"]
DBURLSet --> |No| ComputeIndiv["Compute from host/port/user/password"]
UseDBURL --> Normalize["Normalize to psycopg driver"]
ComputeIndiv --> Normalize
Normalize --> ComputeSecret["Compute SECRET_KEY"]
ComputeSecret --> ComputeKeys["Compute API Key & Rules Encryption Keys"]
ComputeKeys --> ZKCheck["Validate Zero-Knowledge Compliance"]
ZKCheck --> Done(["Settings Ready"])
```

**Diagram sources**
- [config.py](file://app/core/config.py#L139-L302)

**Section sources**
- [config.py](file://app/core/config.py#L1-L367)

### Database Setup and Compliance
- Lazy engine initialization with pool size and overflow, UTC timezone, and search_path to draft schema.
- Session factory created on first use; database initialization via Alembic recommended in production.
- Zero-knowledge compliance checks at runtime to prevent forbidden columns in the draft schema.
- Connection health check utility for readiness probes.

```mermaid
flowchart TD
Init(["Import Database"]) --> GetEngine["get_engine()"]
GetEngine --> HasURL{"database_url_computed available?"}
HasURL --> |No| AllowDummy["Allow dummy engine if env flag set"]
HasURL --> |Yes| CreateEngine["Create SQLAlchemy Engine<br/>pool_size/max_overflow/pool_pre_ping"]
CreateEngine --> SetTZ["Event: SET TIME ZONE 'UTC'"]
SetTZ --> SetSP["Event: SET search_path TO draft, public"]
SetSP --> SessionFactory["sessionmaker()"]
SessionFactory --> Health["check_db_connection()"]
Health --> Done(["Ready"])
```

**Diagram sources**
- [database.py](file://app/core/database.py#L23-L198)

**Section sources**
- [database.py](file://app/core/database.py#L1-L284)
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L1-L394)

### Security Middleware and API Key Handling
- Converts X-API-Key header to Authorization: Bearer for unified auth handling.
- Enforces request size limits per endpoint and default timeouts.
- Validates UUIDs in path/query parameters.
- Sanitizes error responses to avoid information disclosure.
- Adds audit logging with request metadata and security headers to responses.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Sec as "SecurityMiddleware"
participant Next as "Next Handler"
participant Resp as "Response"
Client->>Sec : HTTP Request (may include X-API-Key)
Sec->>Sec : Convert X-API-Key to Authorization
Sec->>Sec : Validate UUIDs (if any)
Sec->>Sec : Check request size limit
Sec->>Sec : Set timeout per endpoint
Sec->>Next : Call next handler
Next-->>Sec : Response or Exception
Sec->>Sec : Sanitize error if exception
Sec->>Resp : Add security headers and audit log
Sec-->>Client : Response
```

**Diagram sources**
- [security_middleware.py](file://app/core/security_middleware.py#L300-L425)

**Section sources**
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)

### API Endpoints and Integration
- API router includes tenant and admin endpoints under /api/v1.
- Root and health endpoints provide service metadata and database connectivity status.
- Integration configs for SaaS Admin and Tenant App define API base URLs and endpoint mappings.

```mermaid
graph LR
A["/ (root)"] --> V["/health"]
A --> R["/api/v1/router"]
R --> Admin["Admin Endpoints"]
R --> Tenant["Tenant Endpoints"]
Admin --> SAASCFG["SaaS Admin Config (ts)"]
Tenant --> TCFG["Tenant App Config (js)"]
```

**Diagram sources**
- [router.py](file://app/api/v1/router.py#L1-L84)
- [main.py](file://app/main.py#L206-L235)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

**Section sources**
- [router.py](file://app/api/v1/router.py#L1-L84)
- [main.py](file://app/main.py#L1-L252)
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)

### Containerization and Deployment
- Dockerfile builds a slim Python 3.11 image, installs dependencies, exposes port 8000, and runs Uvicorn.
- docker-compose defines service and database with environment variables and persistent volume.
- Deployment guide includes steps for environment setup, dependency installation, database creation and migrations, API key generation, service startup, and Docker deployment.

```mermaid
flowchart TD
Build["Build Docker Image"] --> Run["Run Container"]
Run --> Env["Set DATABASE_URL, SECRET_KEY"]
Env --> Migrate["Alembic Upgrade"]
Migrate --> Start["Start Uvicorn"]
Start --> Health["/health endpoint"]
```

**Diagram sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L393-L457)

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L393-L457)

### Secrets Management and Environment Variables
- Environment variables include database URL, API host/port, reload toggle, secret keys, encryption keys, CORS origins, logging, rate limiting, analytics, compliance monitoring, and monitoring/logging settings.
- Configuration module validates environment and log levels and computes derived values.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L51-L74)
- [config.py](file://app/core/config.py#L1-L367)

### Monitoring and Logging
- Application logs can be viewed via systemd journalctl, Docker logs, or PM2 logs depending on deployment.
- Database monitoring includes active connections and table sizes.
- Audit logging captures request metadata and security headers are added to responses.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L460-L491)
- [security_middleware.py](file://app/core/security_middleware.py#L255-L294)

### Integration with Tenant Applications and SaaS Admin
- SaaS Admin configuration provides API base URL and endpoint mappings.
- Tenant App configuration provides API base URL, API key retrieval, and tenant ID handling.
- Tenant App routing serves static portal files and integrates into the Tenant App’s router.

**Section sources**
- [saas-admin-api-config.ts](file://config/saas-admin-api-config.ts#L1-L47)
- [tenant-app-api-config.js](file://config/tenant-app-api-config.js#L1-L75)
- [tenant-app-routing.py](file://config/tenant-app-routing.py#L1-L42)
- [configure-all.ps1](file://scripts/configure-all.ps1#L1-L39)
- [integrate-all.ps1](file://scripts/integrate-all.ps1#L1-L39)

## Dependency Analysis
- The application depends on FastAPI, Uvicorn, Pydantic, SQLAlchemy, Psycopg, Alembic, cryptography, and related libraries.
- Database dependencies include SQLAlchemy 2.x and Psycopg3.
- Security middleware depends on UUID validation and request/response sanitization.

```mermaid
graph TB
REQ["requirements.txt"] --> FA["FastAPI"]
REQ --> UV["Uvicorn"]
REQ --> PD["Pydantic"]
REQ --> SQ["SQLAlchemy"]
REQ --> PS["Psycopg"]
REQ --> AL["Alembic"]
REQ --> CR["Cryptography"]
REQ --> LG["Loguru"]
MAIN["app/main.py"] --> FA
MAIN --> UV
MAIN --> PD
MAIN --> SQ
MAIN --> PS
MAIN --> CR
MAIN --> LG
DB["app/core/database.py"] --> SQ
DB --> PS
DB --> AL
SEC["app/core/security_middleware.py"] --> CR
SEC --> PD
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L1-L88)
- [main.py](file://app/main.py#L1-L252)
- [database.py](file://app/core/database.py#L1-L284)
- [security_middleware.py](file://app/core/security_middleware.py#L1-L544)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)

## Performance Considerations
- Use production-grade ASGI workers (Gunicorn with Uvicorn workers) and appropriate worker counts based on CPU cores.
- Tune database pool size and overflow according to expected concurrency and database capacity.
- Enable connection pre-ping to detect stale connections.
- Monitor database connection counts and table sizes to identify bottlenecks.
- Implement rate limiting headers and enforce request size limits at the middleware level.
- Use health checks (/health) for load balancer probes and readiness/liveness checks.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection failed: verify PostgreSQL is running, credentials, and DATABASE_URL format; check current migration version and retry upgrades.
- Migration failed: downgrade and retry or reset schema safely; re-run migrations after fixing errors.
- API key authentication failed: verify key format and presence in database; regenerate keys if needed.
- Service startup issues: confirm environment variables, database availability, and zero-knowledge compliance checks.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L510-L552)
- [database.py](file://app/core/database.py#L181-L198)

## Conclusion
The DRAFT Service is architected for zero-knowledge compliance, centralized rule management, and secure multi-tenant operations. The deployment guide, configuration management, database setup, and security middleware collectively enable robust production deployments with clear integration points for SaaS Admin and Tenant Applications. Adhering to the outlined practices ensures secure, scalable, and maintainable operations.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Production Deployment Guidelines
- Provision a PostgreSQL 14+ instance and configure credentials.
- Set environment variables for database URL, secret keys, encryption keys, CORS, logging, and analytics.
- Run Alembic migrations to initialize the schema.
- Generate admin and tenant API keys and distribute securely.
- Start the service with production-grade ASGI workers.
- Configure load balancers with health checks and SSL termination.
- Set up monitoring, alerting, and backup schedules.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L21-L329)
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L316-L356)

### Monitoring, Metrics, and Alerting
- Use /health endpoint for basic health checks.
- Collect application logs and database metrics (connections, sizes).
- Implement audit logging and security headers for compliance visibility.
- Configure rate limiting headers and enforce request size limits.

**Section sources**
- [main.py](file://app/main.py#L221-L235)
- [security_middleware.py](file://app/core/security_middleware.py#L255-L294)
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L460-L491)

### Security Hardening and Compliance
- Enforce HTTPS-only communication, proper CORS configuration, and firewall rules.
- Rotate API keys regularly and restrict access scopes.
- Enable rate limiting and monitor anomalies.
- Validate zero-knowledge compliance at runtime and in schema.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L555-L568)
- [config.py](file://app/core/config.py#L331-L362)
- [database.py](file://app/core/database.py#L204-L247)

### Capacity Planning and Scaling
- Scale horizontally by adding instances behind a load balancer.
- Use connection pooling tuned to workload characteristics.
- Monitor database performance and scale compute/storage accordingly.

[No sources needed since this section provides general guidance]

### Backup and Disaster Recovery
- Back up tenant databases before applying migrations or schema changes.
- Maintain rollback procedures and test restoration in staging.
- Track migration status and failures post-deployment.

**Section sources**
- [README_PHASE1_COMPLETE.md](file://database/README_PHASE1_COMPLETE.md#L316-L356)

### CI/CD and Blue-Green Deployments
- Automate environment setup, dependency installation, migrations, and service startup.
- Use blue-green deployments to minimize downtime and risk.
- Validate with health checks and smoke tests before switching traffic.

**Section sources**
- [DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L571-L589)