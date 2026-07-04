# Maintenance and Operations

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [alembic.ini](file://alembic.ini)
- [database/migrations/env.py](file://database/migrations/env.py)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md)
- [scripts/run_tests.ps1](file://scripts/run_tests.ps1)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1)
- [tests/conftest.py](file://tests/conftest.py)
- [pytest.ini](file://pytest.ini)
- [requirements.txt](file://requirements.txt)
- [ANSWERS_TO_YOUR_3_QUESTIONS.md](file://ANSWERS_TO_YOUR_3_QUESTIONS.md)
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
This document provides comprehensive maintenance and operations guidance for the TrueVow DRAFT™ Service. It covers routine maintenance (database, logs, cleanup), testing and QA, runtime verification (health checks, monitoring, diagnostics), backup and restore, system optimization, incident response, updates and upgrades, monitoring/alerting, and security and compliance. The content is grounded in the repository’s code and documentation to ensure accuracy and practicality.

## Project Structure
The DRAFT Service is a FastAPI application with a modular design:
- Application entry and lifecycle: [app/main.py](file://app/main.py)
- Configuration management: [app/core/config.py](file://app/core/config.py)
- Database connectivity and migrations: [app/core/database.py](file://app/core/database.py), [database/migrations/env.py](file://database/migrations/env.py), [alembic.ini](file://alembic.ini)
- Security middleware and audit/logging: [app/core/security_middleware.py](file://app/core/security_middleware.py)
- Testing and coverage: [tests/conftest.py](file://tests/conftest.py), [pytest.ini](file://pytest.ini), [scripts/run_tests.ps1](file://scripts/run_tests.ps1), [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1)
- Operational verification: [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1)
- Deployment and operational runbooks: [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md)
- Dependencies: [requirements.txt](file://requirements.txt)

```mermaid
graph TB
A["app/main.py<br/>Application entry, lifespan, routes, health"] --> B["app/core/config.py<br/>Settings, computed URLs, validation"]
A --> C["app/core/database.py<br/>Engine, sessions, connection checks"]
A --> D["app/core/security_middleware.py<br/>Audit, rate-limit headers, sanitization"]
E["database/migrations/env.py<br/>Alembic env"] --> B
E --> C
F["alembic.ini<br/>Alembic config"] --> E
G["tests/conftest.py<br/>Test DB setup"] --> C
H["pytest.ini<br/>Coverage and markers"] --> G
I["scripts/run_tests.ps1<br/>Test runner"] --> G
J["scripts/setup_test_db.ps1<br/>Test DB setup"] --> C
K["scripts/verify_runtime.ps1<br/>Runtime verification"] --> A
L["docs/deployment/DEPLOYMENT_GUIDE.md<br/>Deployment steps"] --> A
M["requirements.txt<br/>Dependencies"] --> A
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)
- [alembic.ini](file://alembic.ini#L1-L79)
- [tests/conftest.py](file://tests/conftest.py#L1-L49)
- [pytest.ini](file://pytest.ini#L1-L49)
- [scripts/run_tests.ps1](file://scripts/run_tests.ps1#L1-L41)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L1-L49)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)
- [requirements.txt](file://requirements.txt#L1-L88)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)
- [alembic.ini](file://alembic.ini#L1-L79)
- [tests/conftest.py](file://tests/conftest.py#L1-L49)
- [pytest.ini](file://pytest.ini#L1-L49)
- [scripts/run_tests.ps1](file://scripts/run_tests.ps1#L1-L41)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L1-L49)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L1-L596)
- [requirements.txt](file://requirements.txt#L1-L88)

## Core Components
- Application lifecycle and health: startup/shutdown logging, health endpoint, CORS and security middleware, exception handlers.
- Configuration: environment-driven settings, computed database URL, encryption keys, logging and monitoring toggles, feature flags.
- Database: lazy engine initialization, session factory, connection checks, schema inspection for zero-knowledge compliance, raw SQL utilities.
- Security middleware: request size limits, timeouts, audit logging, error sanitization, URL whitelist, rate limit headers, UUID validation helpers.
- Testing: test DB setup, pytest configuration, coverage, and test runner script.
- Migrations: Alembic configuration and environment integration with computed database URL.

**Section sources**
- [app/main.py](file://app/main.py#L31-L84)
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/database.py](file://app/core/database.py#L23-L81)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [pytest.ini](file://pytest.ini#L16-L24)
- [scripts/run_tests.ps1](file://scripts/run_tests.ps1#L31-L40)
- [database/migrations/env.py](file://database/migrations/env.py#L30-L36)

## Architecture Overview
The service follows a layered architecture:
- Entry point initializes FastAPI app, sets middleware, routes, and exception handlers.
- Configuration loads environment variables and computes derived values.
- Database layer abstracts engine/session management and connection checks.
- Security middleware enforces request policies and audit logging.
- Migrations are managed via Alembic with environment integration.

```mermaid
graph TB
subgraph "Runtime"
M["FastAPI App<br/>app/main.py"]
SM["Security Middleware<br/>app/core/security_middleware.py"]
CFG["Settings<br/>app/core/config.py"]
DB["Database Layer<br/>app/core/database.py"]
ALEMBIC["Alembic Env<br/>database/migrations/env.py"]
end
M --> SM
M --> CFG
M --> DB
ALEMBIC --> DB
ALEMBIC --> CFG
```

**Diagram sources**
- [app/main.py](file://app/main.py#L90-L130)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L308)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)

## Detailed Component Analysis

### Database Lifecycle and Maintenance
- Lazy engine initialization prevents import-time failures and supports testing without DB configuration.
- Connection checks and session factory ensure robust DB access with UTC timezone and schema search path.
- Zero-knowledge compliance checks validate that forbidden columns are not present in the schema.
- Alembic integration uses computed database URL and writes version tables under the draft schema.

Operational tasks:
- Verify connectivity before maintenance windows.
- Use raw SQL utilities for controlled maintenance (with caution).
- Apply migrations with Alembic using the computed URL.

**Section sources**
- [app/core/database.py](file://app/core/database.py#L23-L81)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [app/core/database.py](file://app/core/database.py#L204-L247)
- [database/migrations/env.py](file://database/migrations/env.py#L30-L36)
- [alembic.ini](file://alembic.ini#L33-L34)

### Configuration Management
- Centralized settings via environment variables with computed properties for database URL, encryption keys, and lists.
- Zero-knowledge compliance validation prevents forbidden configuration keys.
- Logging and monitoring toggles enable production-safe defaults.

Operational tasks:
- Set environment variables for production (DATABASE_URL, SECRET_KEY, API_KEY_ENCRYPTION_KEY, RULES_ENCRYPTION_KEY).
- Validate environment and log level constraints.
- Use computed keys for encryption to maintain security posture.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/config.py](file://app/core/config.py#L202-L260)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/config.py](file://app/core/config.py#L285-L302)

### Security Middleware and Audit Logging
- Converts X-API-Key to Authorization for unified auth handling.
- Enforces request size limits and endpoint-specific timeouts.
- Sanitizes errors and logs audit entries with request metadata.
- Provides URL whitelist for SSRF prevention and rate limit headers.

Operational tasks:
- Monitor audit logs for anomalies.
- Tune size limits and timeouts per endpoint.
- Review sanitized error responses for debugging without leaking internals.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L390)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L428-L472)

### Runtime Verification and Health Checks
- Health endpoint validates database connectivity and returns service status.
- Lifespan logs startup/shutdown and performs zero-knowledge compliance checks.
- Runtime verification script starts the server and probes health endpoints.

Operational tasks:
- Use health endpoint for automated monitoring.
- Validate startup logs for compliance and DB connectivity.
- Use verification script for smoke tests in CI or local environments.

**Section sources**
- [app/main.py](file://app/main.py#L221-L234)
- [app/main.py](file://app/main.py#L31-L84)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L28-L48)

### Testing Framework and Quality Assurance
- Test DB setup via environment variables and Alembic migrations.
- Pytest configuration with coverage and markers for unit/integration/compliance.
- Test runner script loads .env.local and activates virtual environment.

Operational tasks:
- Run tests with the provided script to ensure environment parity.
- Use conftest to initialize test DB before app imports.
- Review coverage reports and enforce markers for test categorization.

**Section sources**
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [pytest.ini](file://pytest.ini#L16-L24)
- [scripts/run_tests.ps1](file://scripts/run_tests.ps1#L31-L40)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L24-L37)

### Backup and Restore Procedures
- Database is hosted in tenant application databases (per-tenant isolation).
- Alembic manages schema; use standard database backup tools for data protection.
- After restoring, re-run migrations to align schema with code.

Operational tasks:
- Back up tenant databases regularly using vendor-native tools.
- Store backups securely and test restoration procedures.
- Recreate schema after restore using Alembic upgrade head.

**Section sources**
- [ANSWERS_TO_YOUR_3_QUESTIONS.md](file://ANSWERS_TO_YOUR_3_QUESTIONS.md#L137-L221)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L100-L113)
- [alembic.ini](file://alembic.ini#L33-L34)

### System Optimization Activities
- Connection pooling: tune pool size and overflow based on workload.
- Timezone and search path: UTC and draft/public schema ensure predictable behavior.
- Request limits and timeouts: adjust per endpoint to balance throughput and safety.

Operational tasks:
- Monitor connection counts and latency; adjust pool settings accordingly.
- Validate schema search path and timezone in staging.
- Profile endpoints and adjust timeouts and size limits.

**Section sources**
- [app/core/database.py](file://app/core/database.py#L52-L61)
- [app/core/database.py](file://app/core/database.py#L87-L100)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L194-L248)

### Monitoring and Alerting
- Health endpoint for basic availability checks.
- Audit logging captures request metrics and errors.
- Consider integrating structured logging and external monitoring systems.

Operational tasks:
- Scrape health endpoint from monitoring systems.
- Aggregate audit logs for trends and anomalies.
- Define thresholds for error rates and latency.

**Section sources**
- [app/main.py](file://app/main.py#L221-L234)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L271-L294)

### Incident Response Procedures
- Use sanitized error responses to avoid exposing internals.
- Audit logs provide traceability for incidents.
- Validate zero-knowledge compliance and DB schema to rule out violations.

Operational tasks:
- On error, collect request_id and audit log entry.
- Review sanitized error_code and environment logs.
- Validate DB schema compliance and connection health.

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L123-L184)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L395-L424)
- [app/core/database.py](file://app/core/database.py#L204-L247)

### Updates, Patch Management, and Upgrades
- Dependencies pinned in requirements; update carefully and test.
- Alembic migrations manage schema changes; always run upgrade head after deployment.
- For production, rotate secrets and keys, and verify encryption keys.

Operational tasks:
- Review requirements before updating; test in staging.
- Run migrations post-deploy; verify schema.
- Rotate API keys and encryption keys periodically.

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L100-L113)
- [app/core/config.py](file://app/core/config.py#L220-L259)

### Security Maintenance and Compliance
- Zero-knowledge compliance checks in configuration and DB schema.
- Encryption keys for API keys and rules; generate and rotate securely.
- Audit logging and error sanitization protect sensitive data.

Operational tasks:
- Prevent forbidden configuration keys.
- Validate DB schema for prohibited columns.
- Use strong keys and secure storage; monitor access.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/database.py](file://app/core/database.py#L204-L247)
- [app/core/config.py](file://app/core/config.py#L220-L259)

## Dependency Analysis
The application’s runtime depends on configuration-derived database URL, Alembic for migrations, and environment variables for secrets and logging.

```mermaid
graph TB
CFG["app/core/config.py<br/>computed URLs, keys"] --> ENG["app/core/database.py<br/>engine, sessions"]
ENG --> ALEMBIC_ENV["database/migrations/env.py<br/>Alembic config"]
ALEMBIC_ENV --> ALEMBIC_INI["alembic.ini<br/>Alembic settings"]
REQ["requirements.txt<br/>dependencies"] --> APP["app/main.py"]
APP --> ENG
APP --> CFG
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/database.py](file://app/core/database.py#L23-L81)
- [database/migrations/env.py](file://database/migrations/env.py#L30-L36)
- [alembic.ini](file://alembic.ini#L33-L34)
- [requirements.txt](file://requirements.txt#L1-L88)
- [app/main.py](file://app/main.py#L1-L252)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/database.py](file://app/core/database.py#L23-L81)
- [database/migrations/env.py](file://database/migrations/env.py#L30-L36)
- [alembic.ini](file://alembic.ini#L33-L34)
- [requirements.txt](file://requirements.txt#L1-L88)
- [app/main.py](file://app/main.py#L1-L252)

## Performance Considerations
- Connection pooling: adjust pool_size and max_overflow to match expected concurrency.
- Timezone and search path: ensure consistent behavior across deployments.
- Request limits and timeouts: tune per endpoint to balance throughput and safety.
- Logging overhead: disable verbose logging in production; use structured logging.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection failed: verify DATABASE_URL, credentials, and network; check PostgreSQL status.
- Migration failure: downgrade one step, fix issues, then upgrade head; reset schema if necessary.
- API key authentication failed: confirm key format and presence in DB; regenerate if needed.
- Runtime verification failed: ensure DATABASE_URL is set; use verification script to probe health endpoints.

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L510-L551)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L17-L26)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L24-L37)

## Conclusion
This guide consolidates operational practices for the TrueVow DRAFT™ Service, covering maintenance, testing, runtime verification, backup/restore, optimization, incident response, updates, monitoring, and security/compliance. Adhering to these procedures ensures reliable, secure, and observable operation aligned with the zero-knowledge architecture and per-tenant database design.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Routine Maintenance Checklist
- Verify database connectivity and schema compliance.
- Run migrations post-deploy; confirm tables exist.
- Rotate secrets and encryption keys.
- Review audit logs and error rates.
- Back up tenant databases and test restoration.

**Section sources**
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L100-L113)
- [ANSWERS_TO_YOUR_3_QUESTIONS.md](file://ANSWERS_TO_YOUR_3_QUESTIONS.md#L137-L221)

### Appendix B: Automated Testing Procedures
- Use the test runner script to load environment and run pytest with coverage.
- Initialize test DB via conftest and Alembic.
- Categorize tests with markers and review coverage reports.

**Section sources**
- [scripts/run_tests.ps1](file://scripts/run_tests.ps1#L31-L40)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [pytest.ini](file://pytest.ini#L25-L31)

### Appendix C: Capacity Management Strategies
- Monitor active connections and table sizes; scale workers and pools as needed.
- Use endpoint-specific timeouts and size limits to protect resources.
- Plan backups and retention aligned with data growth.

**Section sources**
- [docs/deployment/DEPLOYMENT_GUIDE.md](file://docs/deployment/DEPLOYMENT_GUIDE.md#L475-L491)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L194-L248)