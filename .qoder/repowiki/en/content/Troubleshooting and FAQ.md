# Troubleshooting and FAQ

<cite>
**Referenced Files in This Document**
- [app/main.py](file://app/main.py)
- [app/core/config.py](file://app/core/config.py)
- [app/core/database.py](file://app/core/database.py)
- [app/core/auth.py](file://app/core/auth.py)
- [app/services/validation_engine.py](file://app/services/validation_engine.py)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js)
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1)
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
This document provides comprehensive troubleshooting and FAQ guidance for the TrueVow DRAFT™ Service. It covers installation, configuration, and operational issues; database connectivity diagnostics; client-side validation failures; API authentication problems; performance bottlenecks; memory leak detection; validation engine issues; error interpretation; log analysis; debugging strategies; zero-knowledge architecture FAQs; client integration challenges; deployment resolution steps; optimization tips; capacity planning; support escalation; and security/compliance troubleshooting.

## Project Structure
The service is a FastAPI application with modular components:
- Core: configuration, database, authentication, security middleware
- Services: validation engine, rules synchronization, email validation, analytics
- API: v1 endpoints for validation, rules, and email validation
- Clients: browser extension, desktop app, Word add-in
- Scripts: runtime verification and setup helpers
- Requirements: pinned dependencies for stability

```mermaid
graph TB
subgraph "Server"
MAIN["app/main.py"]
CFG["app/core/config.py"]
DB["app/core/database.py"]
AUTH["app/core/auth.py"]
VENG["app/services/validation_engine.py"]
VRS["app/services/validation_rules_sync.py"]
APIV["app/api/v1/endpoints/validation.py"]
APIE["app/api/v1/endpoints/email_validation.py"]
MODELS["app/models/validation_rule_v2.py"]
end
subgraph "Clients"
BEXT["client/browser_extension/validation_engine.js"]
DAPP["client/desktop_app/validation_engine.js"]
end
MAIN --> CFG
MAIN --> DB
MAIN --> AUTH
MAIN --> APIV
MAIN --> APIE
APIV --> VENG
APIV --> VRS
APIE --> VRS
VRS --> MODELS
BEXT --> VENG
DAPP --> VENG
```

**Diagram sources**
- [app/main.py](file://app/main.py#L1-L252)
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L1-L327)
- [app/models/validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)

**Section sources**
- [app/main.py](file://app/main.py#L1-L252)
- [requirements.txt](file://requirements.txt#L1-L88)

## Core Components
- Configuration management validates environment variables and computes derived settings, including database URLs, encryption keys, and CORS policies.
- Database layer handles lazy engine creation, connection pooling, session management, and zero-knowledge schema checks.
- Authentication enforces API key validation, encryption/decryption, and access levels.
- Validation engine performs rule-based checks client-side and server-side.
- Rules sync service aggregates tenant-specific and global rules, encrypts them, and tracks sync metadata.
- API endpoints expose validation, rules retrieval, and email validation features with robust error handling.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L1-L367)
- [app/core/database.py](file://app/core/database.py#L1-L284)
- [app/core/auth.py](file://app/core/auth.py#L1-L317)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L1-L327)

## Architecture Overview
The system follows a zero-knowledge architecture:
- Client-side validation engines run in browser/desktop apps.
- Rules are synced securely and decrypted locally.
- Server-side endpoints validate files/documents and return results; analytics are metadata-only.

```mermaid
sequenceDiagram
participant Client as "Client App"
participant Ext as "Browser Extension"
participant App as "DRAFT Service"
participant DB as "PostgreSQL"
Client->>Ext : "Provide document + context"
Ext->>App : "GET /api/v1/validation/rules?tenant_id=..."
App->>DB : "Query ValidationRules (encrypted)"
DB-->>App : "Rules rows"
App-->>Ext : "Encrypted rules"
Ext->>Ext : "Decrypt rules locally"
Ext->>Ext : "Run validation engine"
Ext-->>Client : "Validation results"
Client->>App : "POST /api/v1/email/validation-log (optional)"
App->>DB : "Insert metadata-only log"
DB-->>App : "OK"
```

**Diagram sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L212)
- [app/core/database.py](file://app/core/database.py#L181-L198)

## Detailed Component Analysis

### Database Connectivity Troubleshooting
Common symptoms:
- Health endpoint reports unhealthy
- Exceptions on DB-dependent endpoints
- Startup warnings about DB connection

Diagnostic steps:
- Confirm environment variables are loaded and DATABASE_URL is set (including fallbacks).
- Verify network connectivity to the database host/port.
- Test connection with a simple SELECT query via the health endpoint.
- Check timezone and schema search_path configuration applied at connection.

Resolution checklist:
- Ensure DATABASE_URL or compatible alternatives are defined.
- Validate PostgreSQL server is reachable and accepts connections.
- Review pool size and overflow settings for workload.
- Confirm schema “draft” exists and contains expected tables.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [app/main.py](file://app/main.py#L221-L234)

### API Authentication Issues
Symptoms:
- 401/403 responses when calling protected endpoints
- Errors indicating invalid/expired API key
- Rate limiting placeholders

Diagnostic steps:
- Verify Authorization header format: Bearer {api_key}.
- Confirm API key exists, is active, and not expired.
- Check access level requirements for endpoints.
- Inspect rate limiting configuration and usage.

Resolution checklist:
- Regenerate or activate API keys in the admin interface.
- Ensure correct access level for the requested endpoint.
- Align client-side sync with server-side encryption keys.

**Section sources**
- [app/core/auth.py](file://app/core/auth.py#L140-L198)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L157)

### Client-Side Validation Failures
Symptoms:
- Validation returns unexpected results
- Rules not applied or mismatched context
- Performance regressions in validation engine

Diagnostic steps:
- Confirm encrypted rules are being decrypted and applied.
- Verify context parameters (practice_area, document_type, jurisdiction).
- Compare rule versions and inheritance chain.
- Measure execution time and inspect rule filtering.

Resolution checklist:
- Ensure clients use correct encryption keys and decrypt logic.
- Validate rule selection filters align with document context.
- Optimize regex patterns and reduce unnecessary rule checks.

**Section sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L90)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)

### Validation Engine Problems
Symptoms:
- Unexpected errors during rule evaluation
- Missing or incorrect rule violations
- Slow validation times

Diagnostic steps:
- Capture validation_duration_ms and inspect rule counts.
- Review rule configurations and severity mappings.
- Validate rule types and their handlers.

Resolution checklist:
- Fix rule configurations (patterns, thresholds).
- Simplify complex regex patterns.
- Add logging around failing rules.

**Section sources**
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L345)

### Email Attachment Validation
Symptoms:
- Metadata-only logs not appearing
- Context retrieval returning empty rules
- Health checks failing

Diagnostic steps:
- Confirm tenant access and context parameters.
- Validate encryption keys for rules sync.
- Check analytics logging pipeline.

Resolution checklist:
- Ensure correct practice_area/document_type/jurisdiction.
- Verify encryption keys and rule sync flow.
- Confirm analytics are enabled and privacy-preserving.

**Section sources**
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L327)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)

### Zero-Knowledge Architecture FAQs
- How are documents handled? They are never uploaded to the server; validation runs client-side.
- Are rules stored on the server? No; rules are encrypted and synced to clients.
- What analytics are collected? Only metadata; content is never logged.

**Section sources**
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L72-L78)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L124-L137)
- [app/core/config.py](file://app/core/config.py#L331-L362)

### Client Integration Challenges
- Browser extension vs desktop app differences: Both use local decryption and validation.
- Word add-in integration: Similar pattern—rules sync, local decryption, client-side validation.
- Cross-origin issues: Ensure CORS settings allow client origins.

**Section sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [app/core/config.py](file://app/core/config.py#L71-L74)

## Dependency Analysis
The system relies on pinned dependencies for stability and compatibility with Python 3.13 wheels. Critical dependencies include FastAPI, Uvicorn, SQLAlchemy, Pydantic, cryptography, and psycopg3.

```mermaid
graph LR
REQ["requirements.txt"]
FA["fastapi"]
UV["uvicorn"]
SA["sqlalchemy"]
PY["pydantic"]
JOSE["python-jose"]
CR["cryptography"]
PSYC["psycopg[binary]"]
REQ --> FA
REQ --> UV
REQ --> SA
REQ --> PY
REQ --> JOSE
REQ --> CR
REQ --> PSYC
```

**Diagram sources**
- [requirements.txt](file://requirements.txt#L1-L88)

**Section sources**
- [requirements.txt](file://requirements.txt#L1-L88)

## Performance Considerations
- Database tuning: Adjust pool_size and max_overflow based on concurrent load.
- Rule filtering: Minimize rule sets per validation by narrowing context filters.
- Regex optimization: Prefer efficient patterns; cache compiled regex where feasible.
- Logging overhead: Disable verbose request logging in production.
- Client-side caching: Reuse decrypted rules and avoid redundant syncs.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### Installation and Setup
- Ensure Python 3.13-compatible dependencies are installed.
- Set environment variables for DATABASE_URL and API keys.
- Run the runtime verification script to confirm health endpoints.

**Section sources**
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L1-L49)
- [requirements.txt](file://requirements.txt#L1-L88)

### Configuration Errors
- Missing DATABASE_URL: The service may start without DB config in development, but DB-dependent operations will fail.
- Invalid encryption keys: Production requires API_KEY_ENCRYPTION_KEY and RULES_ENCRYPTION_KEY.
- CORS misconfiguration: Allow-listed origins must include client origins.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L150-L200)
- [app/core/config.py](file://app/core/config.py#L220-L259)
- [app/main.py](file://app/main.py#L140-L147)

### Database Connection Problems
- Symptoms: Health check fails, DB-dependent endpoints error.
- Actions: Check DATABASE_URL, network connectivity, and pool settings; verify schema and timezone.

**Section sources**
- [app/core/database.py](file://app/core/database.py#L181-L198)
- [app/core/database.py](file://app/core/database.py#L87-L101)

### API Authentication Issues
- Symptoms: 401/403 responses, invalid/expired API key.
- Actions: Validate Authorization header, key status, and access level.

**Section sources**
- [app/core/auth.py](file://app/core/auth.py#L140-L198)

### Client-Side Validation Failures
- Symptoms: Incorrect rule application, slow validation.
- Actions: Verify decryption, context filters, and rule selection.

**Section sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L202)

### Validation Engine Problems
- Symptoms: Errors in rule evaluation, missing violations.
- Actions: Inspect rule configurations, optimize regex, and add targeted logging.

**Section sources**
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L345)

### Email Validation Pipeline
- Symptoms: Logs not recorded, context retrieval empty.
- Actions: Confirm tenant access, encryption keys, and analytics enablement.

**Section sources**
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L113-L327)

### Error Message Interpretation
- Value errors: Typically indicate request validation failures; check input schemas.
- General exceptions: Sanitized responses prevent information leakage; inspect logs for stack traces.

**Section sources**
- [app/main.py](file://app/main.py#L165-L196)

### Log Analysis Procedures
- Enable request logging via configuration for development.
- Use structured logs to correlate request_id with downstream errors.
- Monitor database connection logs and pool usage.

**Section sources**
- [app/main.py](file://app/main.py#L150-L159)
- [app/core/database.py](file://app/core/database.py#L87-L101)

### Debugging Strategies
- Use health endpoints to validate service readiness.
- Temporarily disable DB checks in development to isolate issues.
- Instrument rule evaluation to capture timing and failures.

**Section sources**
- [app/main.py](file://app/main.py#L221-L234)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L74-L76)

### Deployment Resolution Guides
- Step 1: Set DATABASE_URL and API keys.
- Step 2: Run runtime verification script to confirm health endpoints.
- Step 3: Validate CORS and authentication.
- Step 4: Test client-side decryption and validation.

**Section sources**
- [scripts/verify_runtime.ps1](file://scripts/verify_runtime.ps1#L1-L49)

### Performance Optimization Tips
- Tune database pool settings.
- Reduce rule sets per validation.
- Optimize regex patterns and avoid excessive rule checks.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L41-L48)
- [app/services/validation_engine.py](file://app/services/validation_engine.py#L14-L345)

### Capacity Planning Recommendations
- Estimate peak concurrent validations and adjust pool_size accordingly.
- Monitor rule sync sizes and consider incremental sync strategies.
- Track analytics volume and retention policies.

**Section sources**
- [app/core/config.py](file://app/core/config.py#L97-L105)
- [app/services/validation_rules_sync.py](file://app/services/validation_rules_sync.py#L235-L294)

### Support Procedures, Escalation Paths, and Community Resources
- Internal escalation: Use request_id correlation and logs to triage issues.
- Community resources: Refer to API documentation and deployment guide.
- Security: Zero-knowledge architecture prevents data exposure; maintain encryption keys and audit logs.

**Section sources**
- [app/main.py](file://app/main.py#L165-L196)
- [app/core/config.py](file://app/core/config.py#L331-L362)

### Security-Related Troubleshooting and Compliance
- Zero-knowledge checks: Ensure no document content columns in schema.
- Encryption keys: Validate production keys and fallbacks.
- Compliance monitoring: Enable compliance alerts and analytics.

**Section sources**
- [app/core/database.py](file://app/core/database.py#L204-L247)
- [app/core/config.py](file://app/core/config.py#L220-L259)
- [app/core/config.py](file://app/core/config.py#L102-L106)

## Conclusion
This guide consolidates practical troubleshooting steps, diagnostic techniques, and resolution strategies for the TrueVow DRAFT™ Service. By following the structured procedures, teams can quickly identify and resolve installation, configuration, database, authentication, validation, and performance issues while maintaining strict adherence to the zero-knowledge architecture and compliance requirements.

## Appendices

### Quick Reference: Common Commands and Checks
- Health check: GET /health and GET /api/v1/health
- Rules sync: GET /api/v1/validation/rules
- Validation: POST /api/v1/validation/validate
- Email validation log: POST /api/v1/email/validation-log

**Section sources**
- [app/main.py](file://app/main.py#L221-L234)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)
- [app/api/v1/endpoints/validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [app/api/v1/endpoints/email_validation.py](file://app/api/v1/endpoints/email_validation.py#L160-L212)