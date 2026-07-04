# Word Add-In

<cite>
**Referenced Files in This Document**
- [manifest.xml](file://client/word_addin/manifest.xml)
- [taskpane.html](file://client/word_addin/taskpane.html)
- [taskpane.js](file://client/word_addin/taskpane.js)
- [validation_engine.js](file://client/word_addin/validation_engine.js)
- [taskpane.css](file://client/word_addin/taskpane.css)
- [package.json](file://client/word_addin/package.json)
- [README.md](file://client/word_addin/README.md)
- [validation.py](file://app/api/v1/endpoints/validation.py)
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py)
- [QUICKSTART.md](file://docs/QUICKSTART.md)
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
This document describes the TrueVow DRAFT™ Word Add-In client implementation using Office.js. It covers the add-in architecture, manifest configuration, task pane interface design, Office.js integration patterns, document content extraction, validation engine implementation, task pane controls and results visualization, installation and sideloading procedures, Office.js context and ribbon integration, troubleshooting guidance, and security considerations aligned with Microsoft’s add-in guidelines.

## Project Structure
The Word Add-In client consists of:
- Manifest configuration for Office add-in registration and ribbon integration
- Task pane HTML, CSS, and JavaScript for UI and Office.js integration
- Client-side validation engine for rule-based document compliance checks
- Development scripts and local server configuration for sideloading

```mermaid
graph TB
subgraph "Word Add-In Client"
M["manifest.xml"]
H["taskpane.html"]
J["taskpane.js"]
V["validation_engine.js"]
C["taskpane.css"]
P["package.json"]
end
subgraph "Backend Service"
API["/api/v1/validation endpoints"]
SYNC["/api/v1/validation-rules/sync"]
RULES["ValidationRulesSyncService"]
MODEL["ValidationRule model"]
end
M --> H
H --> J
J --> V
J --> API
API --> SYNC
SYNC --> RULES
RULES --> MODEL
```

**Diagram sources**
- [manifest.xml](file://client/word_addin/manifest.xml#L1-L146)
- [taskpane.html](file://client/word_addin/taskpane.html#L1-L156)
- [taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)

**Section sources**
- [manifest.xml](file://client/word_addin/manifest.xml#L1-L146)
- [taskpane.html](file://client/word_addin/taskpane.html#L1-L156)
- [taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [taskpane.css](file://client/word_addin/taskpane.css#L1-L390)
- [package.json](file://client/word_addin/package.json#L1-L31)

## Core Components
- Manifest configuration defines permissions, hosts, runtime, ribbon integration, and resource URLs.
- Task pane UI provides controls for practice area, specialization, document type, jurisdiction, rule synchronization, validation initiation, and results display.
- Office.js integration extracts document content and manages the add-in lifecycle.
- Client-side validation engine filters and evaluates rules against document content.
- Backend endpoints supply encrypted validation rules and perform server-side validation when needed.

**Section sources**
- [manifest.xml](file://client/word_addin/manifest.xml#L34-L144)
- [taskpane.html](file://client/word_addin/taskpane.html#L1-L156)
- [taskpane.js](file://client/word_addin/taskpane.js#L11-L440)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)

## Architecture Overview
The Word Add-In follows a zero-knowledge architecture:
- Document content is extracted locally via Office.js and never leaves Word.
- Validation rules are fetched from the backend, encrypted, and cached locally.
- Validation executes client-side using the validation engine.
- Results are rendered in the task pane UI.

```mermaid
sequenceDiagram
participant User as "User"
participant Word as "Word"
participant TaskPane as "Task Pane UI"
participant OfficeJS as "Office.js"
participant Engine as "Validation Engine"
participant Backend as "Backend API"
User->>Word : "Open document"
Word->>TaskPane : "Load task pane"
TaskPane->>TaskPane : "Initialize UI and settings"
TaskPane->>Backend : "GET /api/v1/validation-rules/sync"
Backend-->>TaskPane : "Encrypted rules + metadata"
TaskPane->>TaskPane : "Cache rules in localStorage"
User->>TaskPane : "Click Validate"
TaskPane->>OfficeJS : "Extract document text"
OfficeJS-->>TaskPane : "Document text"
TaskPane->>Engine : "validateDocument(text, cachedRules, context)"
Engine-->>TaskPane : "Validation results"
TaskPane-->>User : "Display results"
```

**Diagram sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L221-L305)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)
- [validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)

## Detailed Component Analysis

### Manifest Configuration (Office Add-In Registration)
- Defines add-in identity, provider, icons, support URL, app domains, host, permissions, default settings, version overrides, ribbon integration, resources, and localization.
- Permissions include read/write document access.
- Ribbon integration adds a button to the Home tab that opens the task pane.

Key elements:
- Id, Version, ProviderName, DefaultLocale
- DisplayName, Description, IconUrl, HighResolutionIconUrl
- AppDomains for HTTPS origins
- Hosts: Document
- Permissions: ReadWriteDocument
- DefaultSettings.SourceLocation
- VersionOverrides: Runtime, DesktopFormFactor, ExtensionPoint (PrimaryCommandSurface), Resources

**Section sources**
- [manifest.xml](file://client/word_addin/manifest.xml#L1-L146)

### Task Pane Interface Design
- Uses Office UI Fabric for styling and responsive layout.
- Sections:
  - Sync status with indicator and action
  - Document info display
  - Validation options (practice area, specialization, document type, jurisdiction)
  - Validate button
  - Results section (summary cards and details)
  - Settings section (API URL, API key)
  - Zero-knowledge notice
  - Footer with settings link and version

Controls and behaviors:
- Dynamic specialization dropdown based on practice area selection
- Validation readiness check based on selections
- Settings persistence in localStorage
- Loading overlay during async operations

**Section sources**
- [taskpane.html](file://client/word_addin/taskpane.html#L1-L156)
- [taskpane.css](file://client/word_addin/taskpane.css#L1-L390)
- [taskpane.js](file://client/word_addin/taskpane.js#L48-L216)

### Office.js Integration Patterns
- Initialization waits for Office.onReady and verifies host is Word.
- Document content extraction uses Word.run with context.sync to load body text.
- Event-driven UI interactions trigger validation and results rendering.
- Local caching of rules and settings enables offline validation.

```mermaid
flowchart TD
Start(["Add-in Loaded"]) --> Ready["Office.onReady()"]
Ready --> Init["initializeAddIn()"]
Init --> LoadSettings["loadSettings()"]
Init --> SetupEvents["setupEventListeners()"]
Init --> UpdateDocInfo["updateDocumentInfo()"]
Init --> UpdateSync["updateSyncStatus()"]
SetupEvents --> Sync["syncRules()"]
SetupEvents --> Validate["validateDocument()"]
Validate --> Extract["extractDocumentContent()"]
Extract --> RunValidation["validateDocument(content, cachedRules, context)"]
RunValidation --> Render["displayResults()"]
```

**Diagram sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L11-L440)

**Section sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L11-L440)

### Document Content Extraction and State Management
- Extracts active document text via Office.js Word.run and context.sync.
- Computes word and character counts for display.
- Manages sync status and last sync timestamp for rule freshness.
- Persists settings and cached rules in localStorage.

Operational flow:
- On initialization, fetch document text and counts.
- On rule sync, cache rules and timestamp.
- On validation, ensure rules are present before proceeding.

**Section sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L117-L136)
- [taskpane.js](file://client/word_addin/taskpane.js#L221-L265)
- [taskpane.js](file://client/word_addin/taskpane.js#L270-L305)

### Validation Engine Implementation
- Client-side validation engine exposes validateDocument(window.validateDocument) for use by taskpane.js.
- Filters applicable rules by context (level 1–5 hierarchy).
- Evaluates each rule and categorizes outcomes as passed, failed, or warning.
- Tracks execution time and aggregates results.

Rule filtering logic:
- Level 1: Universal rules
- Level 2: Practice area
- Level 3: Specialization
- Level 4: Document type
- Level 5: Jurisdiction

Validator implementations include checks for statute of limitations, required fields, signature blocks, jurisdiction, date formats, party names, and court information.

```mermaid
flowchart TD
A["validateDocument(documentContent, encryptedRules, context)"] --> B["decryptRules()"]
B --> C["filterRulesByContext(rules, context)"]
C --> D["Loop applicableRules"]
D --> E["validateRule(documentContent, rule)"]
E --> F{"passed?"}
F --> |Yes| G["Add to passed"]
F --> |No & severity=error| H["Add to failed"]
F --> |No & severity=warning| I["Add to warnings"]
G --> J["Aggregate results"]
H --> J
I --> J
J --> K["Return {passed, failed, warnings, totals, timing}"]
```

**Diagram sources**
- [validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L85-L125)

**Section sources**
- [validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)

### Task Pane Controls, Progress, and Results Visualization
- Controls:
  - Practice area, specialization, document type, jurisdiction selectors
  - Sync Rules button with status indicators
  - Validate Document button (enabled when required selections are made)
  - Settings panel for API URL and API key
- Progress:
  - Loading overlay with dynamic messages during sync and validation
- Results:
  - Summary cards for passed, failed, and warning counts
  - Detailed lists for failed and warning rules with rule names and messages
  - Success message when no failures or warnings

**Section sources**
- [taskpane.html](file://client/word_addin/taskpane.html#L46-L125)
- [taskpane.js](file://client/word_addin/taskpane.js#L330-L393)
- [taskpane.js](file://client/word_addin/taskpane.js#L398-L424)

### Installation and Sideloading Instructions
- Development environment:
  - Install dependencies, start dev server, sideload add-in, and launch Word.
- Production deployment:
  - Host taskpane assets on HTTPS, update manifest URLs, and deploy via Office 365 Admin Center.

Manifest and server configuration:
- Local dev server: port 3000
- Task pane URL in manifest points to HTTPS origin
- Scripts for validation, sideload, and unload

**Section sources**
- [README.md](file://client/word_addin/README.md#L21-L86)
- [package.json](file://client/word_addin/package.json#L6-L12)
- [manifest.xml](file://client/word_addin/manifest.xml#L43-L45)
- [manifest.xml](file://client/word_addin/manifest.xml#L124-L128)

### Office.js Context, Document Object Model, and Ribbon Interactions
- Office.js context:
  - Office.onReady for initialization
  - Word.run for document operations
  - context.document.body for text extraction
- Ribbon customization:
  - PrimaryCommandSurface on Home tab
  - Button labeled “Validate Document” opens task pane
- Command surface interactions:
  - ShowTaskpane action with TaskpaneId and SourceLocation

**Section sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L11-L16)
- [taskpane.js](file://client/word_addin/taskpane.js#L310-L325)
- [manifest.xml](file://client/word_addin/manifest.xml#L72-L107)

### Secure Rule Synchronization Within Word
- Backend endpoint returns encrypted validation rules and metadata.
- Client caches encrypted rules and last sync timestamp.
- Subsequent validations use cached rules without network requests.

```mermaid
sequenceDiagram
participant TP as "Task Pane"
participant API as "Backend API"
TP->>API : "GET /api/v1/validation-rules/sync?document_type=demand_letter"
API-->>TP : "{rules : [...], total_rules : N, version : ...}"
TP->>TP : "cache rules + timestamp"
TP-->>TP : "update status UI"
```

**Diagram sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L221-L265)
- [validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)

**Section sources**
- [taskpane.js](file://client/word_addin/taskpane.js#L221-L265)
- [validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)

## Dependency Analysis
- Frontend dependencies:
  - Office.js loaded from CDN
  - Office UI Fabric CSS for styling
  - Local scripts: taskpane.js, validation_engine.js
- Backend dependencies:
  - FastAPI application exposing validation endpoints
  - SQLAlchemy ORM for rule models and sync service
  - Encryption utilities for secure rule transport

```mermaid
graph LR
TPJS["taskpane.js"] --> OE["validation_engine.js"]
TPHTML["taskpane.html"] --> TPJS
TPHTML --> OFCSS["Office UI Fabric CSS"]
TPHTML --> TPCSS["taskpane.css"]
TPJS --> API["/api/v1/validation endpoints"]
API --> SYNC["ValidationRulesSyncService"]
SYNC --> MODEL["ValidationRule model"]
```

**Diagram sources**
- [taskpane.html](file://client/word_addin/taskpane.html#L8-L14)
- [taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)

**Section sources**
- [taskpane.html](file://client/word_addin/taskpane.html#L8-L14)
- [taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [validation.py](file://app/api/v1/endpoints/validation.py#L1-L595)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)

## Performance Considerations
- Client-side validation avoids network latency and reduces server load.
- Use localStorage caching to minimize repeated rule downloads.
- Keep rule sets scoped by context to reduce evaluation time.
- For large documents, consider chunked processing and progressive UI updates.
- Monitor execution time via validation results timing metrics.

## Troubleshooting Guide
Common issues and resolutions:
- Add-in not appearing in ribbon:
  - Validate manifest, restart Word, clear Office cache
- “Office is not defined” error:
  - Ensure Office.js is loaded and wait for Office.onReady
- CORS errors:
  - Use HTTPS for dev server, configure allowed origins
- Rules not syncing:
  - Verify API URL and key, check browser console, confirm localStorage enabled

**Section sources**
- [README.md](file://client/word_addin/README.md#L180-L214)

## Conclusion
The TrueVow DRAFT™ Word Add-In integrates seamlessly with Microsoft Word using Office.js to provide zero-knowledge, client-side document validation. Its architecture emphasizes privacy, modularity, and usability, with a robust task pane interface, efficient rule synchronization, and scalable backend support.

## Appendices

### API Definitions and Endpoints
- GET /api/v1/validation/rules
  - Purpose: Retrieve validation rules for a tenant
  - Query parameters: tenant_id, document_type, jurisdiction, practice_area
  - Response: rules array, total count, encrypted flag, metadata

- GET /api/v1/validation-rules/sync
  - Purpose: Sync encrypted validation rules to client
  - Query parameters: tenant_id, document_type, jurisdiction, practice_area
  - Response: encrypted_rules, rules_count, rules_version, sync_metadata

- POST /api/v1/validation/validate
  - Purpose: Server-side validation (for comparison/testing)
  - Request body: tenant_id, document_type, jurisdiction, practice_area, document_text
  - Response: validation results with counts and messages

- POST /api/v1/validation/validate-file
  - Purpose: Server-side validation of uploaded files
  - Form-data: file, tenant_id, document_type, jurisdiction, practice_area
  - Response: validation results with metadata

**Section sources**
- [validation.py](file://app/api/v1/endpoints/validation.py#L321-L376)
- [validation.py](file://app/api/v1/endpoints/validation.py#L66-L174)
- [validation.py](file://app/api/v1/endpoints/validation.py#L176-L318)

### Development and Deployment References
- Local development quick start and environment setup
- Database schema creation and migration
- API documentation and health checks
- Testing and troubleshooting guidance

**Section sources**
- [QUICKSTART.md](file://docs/QUICKSTART.md#L1-L444)