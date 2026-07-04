# Environment Setup and Configuration

<cite>
**Referenced Files in This Document**
- [app/core/config.py](file://app/core/config.py)
- [app/main.py](file://app/main.py)
- [app/core/database.py](file://app/core/database.py)
- [app/core/security_middleware.py](file://app/core/security_middleware.py)
- [requirements.txt](file://requirements.txt)
- [alembic.ini](file://alembic.ini)
- [database/migrations/env.py](file://database/migrations/env.py)
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1)
- [tests/conftest.py](file://tests/conftest.py)
- [pytest.ini](file://pytest.ini)
- [tests/test_config.py](file://tests/test_config.py)
- [docs/QUICKSTART.md](file://docs/QUICKSTART.md)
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
This document explains how to set up and configure the TrueVow DRAFT™ Service environment. It covers application configuration via environment variables, database connectivity and migrations, security and encryption, FastAPI initialization, environment-specific behavior, dependency management, and operational best practices for development, staging, and production.

## Project Structure
The configuration system centers around a single settings class that reads from environment variables and supports both .env and .env.local files. Database configuration is computed dynamically with explicit precedence, and migrations are managed by Alembic. Scripts automate dependency installation and test database setup.

```mermaid
graph TB
subgraph "Application"
A["app/main.py"]
B["app/core/config.py"]
C["app/core/database.py"]
D["app/core/security_middleware.py"]
end
subgraph "Configuration"
E[".env / .env.local"]
F["requirements.txt"]
G["alembic.ini"]
H["database/migrations/env.py"]
end
subgraph "Automation"
I["scripts/install_requirements.ps1"]
J["scripts/setup_test_db.ps1"]
K["tests/conftest.py"]
L["pytest.ini"]
end
E --> B
B --> A
B --> C
B --> D
G --> H
H --> C
F --> I
J --> H
K --> A
L --> K
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L1-L544)
- [requirements.txt](file://requirements.txt#L1-L88)
- [alembic.ini](file://alembic.ini#L1-L79)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1#L1-L33)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [tests/conftest.py](file://tests/conftest.py#L1-L49)
- [pytest.ini](file://pytest.ini#L1-L49)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [requirements.txt](file://requirements.txt#L1-L88)
- [alembic.ini](file://alembic.ini#L1-L79)
- [database/migrations/env.py](file://database/migrations/env.py#L1-L91)
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1#L1-L33)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [tests/conftest.py](file://tests/conftest.py#L1-L49)
- [pytest.ini](file://pytest.ini#L1-L49)

## Core Components
- Settings management: Centralized configuration via a typed settings class with environment variable loading, computed properties, and validators.
- Database configuration: Dynamic URL computation with precedence, connection pooling, and session management.
- Security middleware: API key handling, request size limits, timeouts, audit logging, and error sanitization.
- FastAPI initialization: Lifespan events, middleware registration, exception handlers, and routes.
- Migration system: Alembic configuration and environment integration.
- Testing and automation: Pytest configuration, test database setup, and dependency installation scripts.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L11-L302)
- [app/core/database.py](file://app/core/database.py#L23-L161)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L300-L425)
- [app/main.py](file://app/main.py#L31-L84)
- [database/migrations/env.py](file://database/migrations/env.py#L27-L36)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)

## Architecture Overview
The application initializes settings from environment variables, validates zero-knowledge compliance, checks database connectivity, registers middleware, and exposes API routes. Database engine and sessions are lazily initialized to support testing and development scenarios.

```mermaid
sequenceDiagram
participant Proc as "Process"
participant Main as "app/main.py"
participant Cfg as "app/core/config.py"
participant DB as "app/core/database.py"
participant Sec as "app/core/security_middleware.py"
Proc->>Main : "Import app"
Main->>Cfg : "get_settings()"
Cfg-->>Main : "Settings instance"
Main->>Main : "lifespan startup"
Main->>Cfg : "validate_zero_knowledge_compliance()"
Cfg-->>Main : "OK or raises"
Main->>DB : "check_db_connection()"
DB-->>Main : "bool"
Main->>Sec : "register middleware"
Main-->>Proc : "FastAPI app ready"
```

**Diagram sources**
- [app/main.py](file://app/main.py#L24-L84)
- [app/core/config.py](file://app/core/config.py#L331-L362)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L137-L147)

## Detailed Component Analysis

### Settings Management and Environment Variables
- Configuration sources: Loads from .env and .env.local with UTF-8 encoding and case-sensitive keys. Extra keys are ignored.
- Environment-specific defaults: Development environment with debug enabled and hot reload enabled.
- Computed properties:
  - database_url_computed: Resolves URL with explicit precedence and normalizes to the psycopg3-compatible scheme.
  - secret_key_computed: Uses SECRET_KEY or falls back to DRAFT_SERVICE_API_KEY.
  - api_key_encryption_key_computed and rules_encryption_key_computed: Generate deterministic keys in development; mandatory in production.
- Validators:
  - LOG_LEVEL restricted to allowed levels.
  - APP_ENVIRONMENT restricted to development, staging, production.
- Zero-knowledge compliance: Validates that document content storage keys are absent.

```mermaid
flowchart TD
Start(["Load Settings"]) --> CheckEnv["Read .env/.env.local"]
CheckEnv --> ComputeDB["Compute database_url_computed"]
ComputeDB --> DBChoice{"URL Provided?"}
DBChoice --> |Yes| UseProvided["Use provided URL"]
DBChoice --> |No| TestPassword{"DATABASE_PASSWORD set?"}
TestPassword --> |Yes| BuildURL["Build URL from host/port/db/user/password"]
TestPassword --> |No| RaiseDBErr["Raise database config error"]
UseProvided --> Normalize["Normalize 'postgres://' -> 'postgresql://'"]
Normalize --> Psycopg["Switch to 'postgresql+psycopg://'"]
BuildURL --> Normalize
Psycopg --> Done(["Settings Ready"])
RaiseDBErr --> Done
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L139-L144)
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/config.py](file://app/core/config.py#L202-L218)
- [app/core/config.py](file://app/core/config.py#L219-L259)
- [app/core/config.py](file://app/core/config.py#L285-L301)
- [app/core/config.py](file://app/core/config.py#L331-L362)

### FastAPI Application Initialization
- Lifespan events: Startup validates zero-knowledge compliance and database connectivity; shutdown disposes database connections.
- Middleware:
  - SecurityMiddleware converts X-API-Key to Authorization for authentication compatibility.
  - CORSMiddleware configured from settings.
  - Optional request logging.
- Exception handlers: Sanitized responses for ValueError and general exceptions.
- Routes: Includes API v1 router and root/health endpoints.

```mermaid
sequenceDiagram
participant Uvicorn as "Uvicorn"
participant Lifespan as "lifespan()"
participant Cfg as "validate_zero_knowledge_compliance()"
participant DB as "check_db_connection()"
participant App as "FastAPI app"
Uvicorn->>Lifespan : "startup"
Lifespan->>Cfg : "validate"
Cfg-->>Lifespan : "OK"
Lifespan->>DB : "check"
DB-->>Lifespan : "bool"
Lifespan-->>Uvicorn : "ready"
Uvicorn-->>App : "serve"
```

**Diagram sources**
- [app/main.py](file://app/main.py#L31-L84)

**Section sources**
- [app/main.py](file://app/main.py#L31-L84)
- [app/main.py](file://app/main.py#L137-L159)
- [app/main.py](file://app/main.py#L165-L196)
- [app/main.py](file://app/main.py#L202-L235)

### Database Configuration and Connection Pooling
- Lazy engine initialization: Allows importing without DB configuration; raises on actual use if misconfigured unless explicitly permitted.
- Connection pooling: Configurable pool size and overflow; pre-ping enabled; UTC timezone enforced; search_path set to draft, public.
- Session management: Factory-based sessions with proper lifecycle.
- Migration integration: Alembic environment reads computed URL and registers models.

```mermaid
classDiagram
class Settings {
+database_url_computed
+secret_key_computed
+api_key_encryption_key_computed
+rules_encryption_key_computed
}
class Database {
+get_engine()
+get_session_local()
+get_db()
+init_db()
+check_db_connection()
}
class AlembicEnv {
+config.set_main_option("sqlalchemy.url")
+target_metadata
}
Settings --> Database : "provides URL/pool params"
AlembicEnv --> Settings : "reads computed URL"
Database --> AlembicEnv : "metadata"
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L150-L259)
- [app/core/database.py](file://app/core/database.py#L23-L161)
- [database/migrations/env.py](file://database/migrations/env.py#L27-L36)

**Section sources**
- [app/core/database.py](file://app/core/database.py#L23-L161)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [database/migrations/env.py](file://database/migrations/env.py#L27-L36)

### Security, Authentication, and API Key Handling
- API key extraction: Supports Authorization Bearer and X-API-Key headers; converts X-API-Key to Authorization for downstream auth.
- Request constraints: Enforces maximum request sizes per endpoint and default timeouts.
- Error sanitization: Maps internal errors to safe messages; preserves request ID for traceability.
- Audit logging: Captures request metadata and errors for compliance.

```mermaid
flowchart TD
Req["Incoming Request"] --> HeaderCheck{"Has Authorization or X-API-Key?"}
HeaderCheck --> |Yes| Convert["Convert X-API-Key -> Authorization"]
HeaderCheck --> |No| Continue["Proceed"]
Convert --> SizeCheck["Validate Content-Length vs limit"]
Continue --> SizeCheck
SizeCheck --> |Too Large| Reject["413 Request Too Large"]
SizeCheck --> |OK| Next["Call handler"]
Next --> Resp["Response"]
Resp --> Audit["Log audit entry"]
Audit --> Headers["Add security headers"]
Headers --> End["Return"]
```

**Diagram sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L425)

**Section sources**
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L84-L110)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L190-L249)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L320-L425)

### Dependency Management and Virtual Environment
- Python dependencies pinned for stability and Python 3.13 wheel compatibility.
- Scripts:
  - install_requirements.ps1: Installs dependencies into a virtual environment.
  - setup_test_db.ps1: Creates test database and runs migrations using Alembic.
- Test configuration:
  - tests/conftest.py: Sets DATABASE_URL/TESTING and ensures test DB is used.
  - pytest.ini: Test discovery, markers, coverage configuration.

```mermaid
flowchart TD
Venv[".venv"] --> Pip["pip install -r requirements.txt"]
Scripts["scripts/*.ps1"] --> Pip
Pip --> App["app/"]
Tests["tests/*"] --> App
Pip --> Tests
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L1-L88)
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1#L15-L31)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L24-L64)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [pytest.ini](file://pytest.ini#L16-L24)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)
- [scripts/install_requirements.ps1](file://scripts/install_requirements.ps1#L1-L33)
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L1-L65)
- [tests/conftest.py](file://tests/conftest.py#L1-L49)
- [pytest.ini](file://pytest.ini#L1-L49)

### Configuration Validation and Environment Precedence
- Environment variable precedence (database URL):
  1) TENANT_APPLICATION_DATABASE_POOLER_URL (preferred for external connections)
  2) DATABASE_URL
  3) TENANT_APPLICATION_DATABASE_URL
  4) Computed from host/port/db/user/password
- Environment validation:
  - LOG_LEVEL must be one of DEBUG, INFO, WARNING, ERROR, CRITICAL.
  - APP_ENVIRONMENT must be development, staging, or production.
- Zero-knowledge compliance:
  - Blocks forbidden keys that could store document content.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/config.py](file://app/core/config.py#L285-L301)
- [app/core/config.py](file://app/core/config.py#L331-L362)

### Database Migration Configuration
- Alembic configuration:
  - script_location points to database/migrations.
  - sqlalchemy.url overridden by computed settings.
  - version_table_schema set to draft.
- Environment integration:
  - database/migrations/env.py reads settings and applies URL and metadata.

**Section sources**
- [alembic.ini](file://alembic.ini#L1-L79)
- [database/migrations/env.py](file://database/migrations/env.py#L27-L36)

### Examples: Development, Staging, Production
- Development:
  - APP_ENVIRONMENT=development, DEBUG=true, RELOAD=true, host/port suitable for local dev.
  - Database URL can be provided via DATABASE_URL or computed from host/port/db/user/password.
  - Encryption keys auto-generated in development; production requires explicit keys.
- Staging:
  - APP_ENVIRONMENT=staging, moderate logging, stricter CORS, production-like pool settings.
  - Use TENANT_APPLICATION_DATABASE_POOLER_URL for external connections.
- Production:
  - APP_ENVIRONMENT=production, strict logging, minimal error details, encryption keys mandatory.
  - Use TENANT_APPLICATION_DATABASE_POOLER_URL and robust monitoring.

[No sources needed since this section provides general guidance]

### Secrets Management, API Keys, and Credentials
- Secrets:
  - SECRET_KEY or DRAFT_SERVICE_API_KEY for JWT signing.
  - API_KEY_ENCRYPTION_KEY and RULES_ENCRYPTION_KEY for Fernet-based encryption.
- Generation:
  - Use provided quickstart guidance to generate secure keys.
- Storage:
  - Keep secrets out of version control; rely on .env/.env.local and environment overrides.
- Credential handling:
  - API keys accepted via Authorization Bearer or X-API-Key; converted internally.
  - Encryption performed before storing sensitive data.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L54-L67)
- [app/core/config.py](file://app/core/config.py#L219-L259)
- [docs/QUICKSTART.md](file://docs/QUICKSTART.md#L139-L148)

## Dependency Analysis
The configuration layer depends on environment variables and computed properties. Database operations depend on settings for URL and pool parameters. Alembic depends on settings for the SQLAlchemy URL. Tests depend on environment variables to select the test database.

```mermaid
graph LR
Env[".env/.env.local"] --> Settings["Settings"]
Settings --> Config["app/core/config.py"]
Config --> Main["app/main.py"]
Config --> DB["app/core/database.py"]
Config --> Sec["app/core/security_middleware.py"]
Config --> Alembic["database/migrations/env.py"]
DB --> Alembic
Tests["tests/conftest.py"] --> Main
Pytest["pytest.ini"] --> Tests
```

**Diagram sources**
- [app/core/config.py](file://app/core/config.py#L139-L144)
- [app/main.py](file://app/main.py#L24-L24)
- [app/core/database.py](file://app/core/database.py#L14-L14)
- [app/core/security_middleware.py](file://app/core/security_middleware.py#L24-L27)
- [database/migrations/env.py](file://database/migrations/env.py#L14-L28)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [pytest.ini](file://pytest.ini#L16-L24)

**Section sources**
- [app/core/config.py](file://app/core/config.py#L139-L144)
- [app/core/database.py](file://app/core/database.py#L14-L14)
- [database/migrations/env.py](file://database/migrations/env.py#L14-L28)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [pytest.ini](file://pytest.ini#L16-L24)

## Performance Considerations
- Connection pooling: Tune DATABASE_POOL_SIZE and DATABASE_MAX_OVERFLOW based on workload.
- Pre-ping: Enabled to detect stale connections.
- Timezone and schema: UTC and draft/public search_path reduce per-query overhead.
- Logging: Adjust LOG_LEVEL and enable file rotation to avoid disk pressure.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database connection failures:
  - Verify PostgreSQL is running and reachable.
  - Confirm credentials and DATABASE_URL/individual host/port/db/user/password.
  - Use the test database setup script to initialize a clean test schema.
- Import errors:
  - Ensure virtual environment is activated and dependencies installed.
- Zero-knowledge compliance errors:
  - Remove any keys that imply document storage.
- Encryption key errors:
  - Regenerate keys using the documented generation steps and ensure correct format in .env.
- Test execution:
  - Ensure DATABASE_URL or TEST_DATABASE_URL is set before importing the app in tests.

**Section sources**
- [scripts/setup_test_db.ps1](file://scripts/setup_test_db.ps1#L24-L64)
- [tests/conftest.py](file://tests/conftest.py#L14-L25)
- [docs/QUICKSTART.md](file://docs/QUICKSTART.md#L328-L370)
- [tests/test_config.py](file://tests/test_config.py#L18-L30)

## Conclusion
The TrueVow DRAFT™ Service provides a robust, environment-driven configuration system with strong defaults for development and clear validation for production. Database connectivity is flexible and secure, with encryption and compliance safeguards baked in. The included scripts and tests streamline setup and verification across environments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Environment Variable Reference
- Application
  - APP_NAME, APP_VERSION, APP_ENVIRONMENT, DEBUG, LOG_LEVEL
- Server
  - HOST, PORT, RELOAD
- Database
  - DATABASE_HOST, DATABASE_PORT, DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD
  - DATABASE_URL, TENANT_APPLICATION_DATABASE_URL, TENANT_APPLICATION_DATABASE_POOLER_URL
  - DATABASE_POOL_SIZE, DATABASE_MAX_OVERFLOW, DATABASE_ECHO
- Security
  - SECRET_KEY, DRAFT_SERVICE_API_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
  - API_KEY_ENCRYPTION_KEY, RULES_ENCRYPTION_KEY
- CORS
  - ALLOWED_ORIGINS, ALLOW_CREDENTIALS, ALLOWED_METHODS, ALLOWED_HEADERS
- Integrations
  - TENANT_APP_API_URL, SAAS_ADMIN_API_URL
- Rate Limiting
  - RATE_LIMIT_PER_MINUTE, RATE_LIMIT_PER_HOUR
- File Storage
  - TEMPLATE_STORAGE_PATH, MAX_TEMPLATE_SIZE_MB
- Analytics and Compliance
  - ENABLE_ANALYTICS, ANALYTICS_BATCH_SIZE, ANALYTICS_FLUSH_INTERVAL_SECONDS
  - ENABLE_COMPLIANCE_MONITORING, COMPLIANCE_ALERT_EMAIL
- Client-Side Validation
  - DEFAULT_SYNC_INTERVAL_HOURS, MAX_RULES_PER_SYNC, ENABLE_OFFLINE_MODE
- Testing
  - TEST_DATABASE_URL, TEST_API_KEY
- Monitoring and Logging
  - ENABLE_REQUEST_LOGGING, LOG_FILE_PATH, LOG_ROTATION, LOG_RETENTION, SENTRY_DSN
- Feature Flags
  - FEATURE_TEMPLATE_ASSEMBLY, FEATURE_USAGE_ANALYTICS, FEATURE_ADMIN_DASHBOARD

**Section sources**
- [app/core/config.py](file://app/core/config.py#L19-L135)