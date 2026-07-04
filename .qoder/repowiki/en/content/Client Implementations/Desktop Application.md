# Desktop Application

<cite>
**Referenced Files in This Document**
- [package.json](file://client/desktop_app/package.json)
- [main.js](file://client/desktop_app/main.js)
- [renderer.js](file://client/desktop_app/renderer.js)
- [index.html](file://client/desktop_app/index.html)
- [validation_engine.js](file://client/desktop_app/validation_engine.js)
- [styles.css](file://client/desktop_app/styles.css)
- [README.md](file://client/desktop_app/README.md)
- [validation_engine.py](file://app/services/validation_engine.py)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py)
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
10. [Appendices](#appendices)

## Introduction
This document describes the TrueVow DRAFT™ Desktop Application client built with Electron. The application enables zero-knowledge legal document validation: documents are processed locally on the user’s device, and validation rules are synchronized securely and cached for offline use. The desktop client supports drag-and-drop file selection, multi-format document parsing (Word, PDF, Text), hierarchical rule filtering, and a modern UI with progress and result presentation. The backend services manage rule templates, tenant-specific rules, and encrypted rule synchronization.

## Project Structure
The desktop application is organized into a small, focused set of files under client/desktop_app:
- Electron main process entry and configuration
- Renderer process UI logic and interactions
- Validation engine for client-side rule evaluation
- Static assets and build configuration

```mermaid
graph TB
subgraph "Desktop App (Electron)"
A["main.js<br/>Main process"]
B["renderer.js<br/>Renderer/UI logic"]
C["index.html<br/>UI markup"]
D["validation_engine.js<br/>Client-side validation"]
E["styles.css<br/>Styling"]
F["package.json<br/>Dependencies & build"]
end
subgraph "Backend Services"
G["validation_engine.py<br/>Server-side validation helpers"]
H["validation_rules_sync.py<br/>Rule sync service"]
I["validation_rule_v2.py<br/>Rule model"]
end
A --> B
B --> C
B --> D
B --> E
A --> F
B --> G
D --> H
H --> I
```

**Diagram sources**
- [main.js](file://client/desktop_app/main.js#L1-L397)
- [renderer.js](file://client/desktop_app/renderer.js#L1-L503)
- [index.html](file://client/desktop_app/index.html#L1-L223)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [styles.css](file://client/desktop_app/styles.css#L1-L569)
- [package.json](file://client/desktop_app/package.json#L1-L74)
- [validation_engine.py](file://app/services/validation_engine.py#L1-L345)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L1-L295)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L1-L520)

**Section sources**
- [package.json](file://client/desktop_app/package.json#L1-L74)
- [README.md](file://client/desktop_app/README.md#L1-L314)

## Core Components
- Electron Main Process: Creates the BrowserWindow, sets up menus and system tray, and exposes IPC handlers for file dialogs, reading files, settings, and rule caching.
- Renderer Process: Implements UI logic, file selection (drag-and-drop and open dialog), validation orchestration, and result rendering.
- Validation Engine: Filters applicable rules by context (practice area, specialization, document type, jurisdiction) and executes validators locally.
- UI Shell: Provides views for validation, history, and settings, with status indicators and notifications.

**Section sources**
- [main.js](file://client/desktop_app/main.js#L36-L78)
- [renderer.js](file://client/desktop_app/renderer.js#L16-L40)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [index.html](file://client/desktop_app/index.html#L48-L152)

## Architecture Overview
The desktop app follows a zero-knowledge architecture:
- Documents are read from disk and parsed locally.
- Validation rules are fetched from the backend, encrypted, and cached locally.
- Validation runs entirely in the renderer process using the client-side validation engine.
- Only metadata is logged for analytics; document content is not transmitted.

```mermaid
sequenceDiagram
participant User as "User"
participant Renderer as "Renderer (renderer.js)"
participant Main as "Main (main.js)"
participant FS as "File System"
participant API as "Backend API"
participant Store as "Local Storage"
User->>Renderer : "Select file / Drag & drop"
Renderer->>Main : "ipcRenderer.invoke('open-file-dialog')"
Main-->>Renderer : "Selected file paths"
Renderer->>Main : "ipcRenderer.invoke('read-file', path)"
Main->>FS : "Read file content"
FS-->>Main : "Content"
Main-->>Renderer : "{success, content, type}"
User->>Renderer : "Click Validate"
Renderer->>Store : "Load cached rules"
Store-->>Renderer : "cachedRules"
Renderer->>Renderer : "validateDocument(content, cachedRules, context)"
Renderer-->>User : "Display results"
User->>Renderer : "Sync Rules"
Renderer->>API : "GET /draft/sync/rules?document_type=..."
API-->>Renderer : "Encrypted rules payload"
Renderer->>Store : "save-cached-rules"
Store-->>Renderer : "OK"
Renderer-->>User : "Sync complete"
```

**Diagram sources**
- [renderer.js](file://client/desktop_app/renderer.js#L108-L151)
- [renderer.js](file://client/desktop_app/renderer.js#L246-L291)
- [renderer.js](file://client/desktop_app/renderer.js#L353-L395)
- [main.js](file://client/desktop_app/main.js#L284-L327)
- [main.js](file://client/desktop_app/main.js#L362-L384)

## Detailed Component Analysis

### Electron Main Process
Responsibilities:
- Create and manage the main BrowserWindow.
- Define application menu and system tray with quick actions.
- Handle IPC requests for file dialogs, reading files, settings persistence, and rule caching.
- Manage app lifecycle events (ready, window-all-closed, activate).

Security and configuration highlights:
- Web preferences enable Node.js integration and remote module for legacy compatibility; consider enabling context isolation and preload scripts for enhanced security.
- Menu accelerators and tray actions trigger renderer events for consistent UX.

```mermaid
flowchart TD
Start(["App start"]) --> CreateWindow["Create BrowserWindow"]
CreateWindow --> Menu["Create Application Menu"]
CreateWindow --> Tray["Create System Tray"]
Menu --> IPC["Expose IPC Handlers"]
Tray --> IPC
IPC --> FileDialog["Open File Dialog"]
IPC --> ReadFile["Read File Content"]
IPC --> SettingsIO["Get/Save Settings"]
IPC --> RulesIO["Get/Save Cached Rules"]
IPC --> LastSync["Get Last Sync"]
IPC --> Notify["Show Notification"]
```

**Diagram sources**
- [main.js](file://client/desktop_app/main.js#L36-L78)
- [main.js](file://client/desktop_app/main.js#L83-L201)
- [main.js](file://client/desktop_app/main.js#L206-L252)
- [main.js](file://client/desktop_app/main.js#L284-L393)

**Section sources**
- [main.js](file://client/desktop_app/main.js#L36-L78)
- [main.js](file://client/desktop_app/main.js#L83-L201)
- [main.js](file://client/desktop_app/main.js#L206-L252)
- [main.js](file://client/desktop_app/main.js#L284-L393)

### Renderer Process and UI
Responsibilities:
- Initialize app state, load settings and cached rules, and update sync status.
- Handle navigation, file selection, drag-and-drop, validation, and settings.
- Invoke main process IPC for file operations and persist settings.
- Render validation results and show toast notifications.

User experience highlights:
- Views for validation, history, and settings.
- Real-time sync status indicator with last-sync display.
- Zero-knowledge notice emphasizing local processing.

```mermaid
sequenceDiagram
participant UI as "UI (index.html)"
participant R as "Renderer (renderer.js)"
participant M as "Main (main.js)"
participant V as "Validation Engine (validation_engine.js)"
UI->>R : "User clicks Validate"
R->>M : "ipcRenderer.invoke('get-cached-rules')"
M-->>R : "cachedRules"
R->>V : "validateDocument(content, cachedRules, context)"
V-->>R : "results"
R->>UI : "Render results summary and details"
```

**Diagram sources**
- [renderer.js](file://client/desktop_app/renderer.js#L246-L291)
- [renderer.js](file://client/desktop_app/renderer.js#L296-L348)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)

**Section sources**
- [renderer.js](file://client/desktop_app/renderer.js#L16-L40)
- [renderer.js](file://client/desktop_app/renderer.js#L45-L74)
- [renderer.js](file://client/desktop_app/renderer.js#L108-L151)
- [renderer.js](file://client/desktop_app/renderer.js#L246-L291)
- [renderer.js](file://client/desktop_app/renderer.js#L353-L395)
- [renderer.js](file://client/desktop_app/renderer.js#L421-L428)
- [index.html](file://client/desktop_app/index.html#L48-L152)
- [styles.css](file://client/desktop_app/styles.css#L460-L490)

### Validation Engine (Client-Side)
Responsibilities:
- Decrypt rules (locally) and filter by context (levels 1–5).
- Execute validators for required fields, signatures, jurisdiction, dates, party names, court info, and generic patterns.
- Compute execution time and return structured results (passed, failed, warnings).

```mermaid
flowchart TD
Start(["validateDocument"]) --> Decrypt["Decrypt rules (local)"]
Decrypt --> Filter["Filter by context (level 1..5)"]
Filter --> Loop{"For each applicable rule"}
Loop --> |Run| Validate["validateRule(content, rule)"]
Validate --> Outcome{"passed?"}
Outcome --> |Yes| Passed["Add to passed"]
Outcome --> |No & error| Failed["Add to failed"]
Outcome --> |No & warning/info| Warn["Add to warnings"]
Passed --> Next["Next rule"]
Failed --> Next
Warn --> Next
Next --> Loop
Loop --> |Done| Stats["Compute execution_time_ms"]
Stats --> End(["Return results"])
```

**Diagram sources**
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L89-L129)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L134-L166)

**Section sources**
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L89-L129)
- [validation_engine.js](file://client/desktop_app/validation_engine.js#L175-L340)

### Document Parsing and File Handling
Capabilities:
- Text files: read via filesystem.
- Word (.docx): parsed using the mammoth library.
- PDF (.pdf): parsed using pdf-parse.

```mermaid
flowchart TD
A["User selects file"] --> B{"File type?"}
B --> |txt| T["Read text via fs"]
B --> |docx| D["Extract raw text via mammoth"]
B --> |pdf| P["Parse PDF via pdf-parse"]
T --> C["Return {success, content, type}"]
D --> C
P --> C
```

**Diagram sources**
- [main.js](file://client/desktop_app/main.js#L302-L327)

**Section sources**
- [main.js](file://client/desktop_app/main.js#L284-L327)

### Electron Configuration and Packaging
- Electron version and dev/build dependencies are declared.
- electron-builder targets Windows (NSIS/portable), macOS (DMG/ZIP), and Linux (AppImage/DEB).
- App ID, product name, and icons configured per platform.

```mermaid
graph LR
Pkg["package.json<br/>scripts & build config"] --> EB["electron-builder"]
EB --> Win["Windows: nsis, portable"]
EB --> Mac["macOS: dmg, zip"]
EB --> Lin["Linux: AppImage, deb"]
```

**Diagram sources**
- [package.json](file://client/desktop_app/package.json#L8-L27)
- [package.json](file://client/desktop_app/package.json#L28-L71)

**Section sources**
- [package.json](file://client/desktop_app/package.json#L1-L74)

### Backend Integration for Rules Sync
- The desktop renderer fetches encrypted rules from the backend using an HTTP GET endpoint and stores them locally.
- The backend service filters rules by context, encrypts them, and logs sync metadata.

```mermaid
sequenceDiagram
participant R as "Renderer"
participant API as "Backend API"
participant S as "Sync Service"
participant M as "Model"
R->>API : "GET /draft/sync/rules?document_type=..."
API->>S : "get_validation_rules(...)"
S->>M : "Query ValidationRule (filtered)"
M-->>S : "Rules data"
S->>S : "Encrypt rules"
S-->>API : "Encrypted payload"
API-->>R : "Encrypted rules"
R->>R : "Decrypt locally (client-side)"
R->>R : "cache rules"
```

**Diagram sources**
- [renderer.js](file://client/desktop_app/renderer.js#L369-L381)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)

**Section sources**
- [renderer.js](file://client/desktop_app/renderer.js#L353-L395)
- [validation_rules_sync.py](file://app/services/validation_rules_sync.py#L37-L201)
- [validation_rule_v2.py](file://app/models/validation_rule_v2.py#L32-L97)

## Dependency Analysis
- Runtime dependencies include axios (HTTP), electron-store (persistent settings), mammoth (DOCX), and pdf-parse (PDF).
- Build tooling uses electron-builder for cross-platform packaging.

```mermaid
graph TB
App["Desktop App"] --> Axios["axios"]
App --> Store["electron-store"]
App --> Mammoth["mammoth"]
App --> Pdf["pdf-parse"]
Build["electron-builder"] --> Targets["Windows/macOS/Linux targets"]
```

**Diagram sources**
- [package.json](file://client/desktop_app/package.json#L18-L27)
- [package.json](file://client/desktop_app/package.json#L28-L71)

**Section sources**
- [package.json](file://client/desktop_app/package.json#L1-L74)

## Performance Considerations
- Large document processing: The validation engine measures execution time; avoid synchronous heavy operations in the renderer. Consider chunking or worker threads for very large files.
- Memory management: Keep references to large strings minimal; clear results and intermediate data after rendering.
- Network sync: Debounce sync requests and cache rules locally to reduce repeated network calls.
- UI responsiveness: Disable the validate button during processing and show loading states.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- App won’t start: Verify system requirements and run from the command line to inspect console errors.
- Cannot open files: Confirm supported formats (.docx, .pdf, .txt) and file permissions.
- Rules not syncing: Check API URL and key in settings, ensure server is reachable, and verify internet connectivity.
- PDF parsing issues: Some PDFs may require OCR or conversion to text; prefer .docx for best results.

**Section sources**
- [README.md](file://client/desktop_app/README.md#L221-L251)

## Conclusion
The TrueVow DRAFT™ Desktop Application delivers a zero-knowledge, cross-platform solution for legal document validation. It reads and parses documents locally, synchronizes encrypted rules securely, and evaluates compliance using a hierarchical client-side engine. The UI is intuitive, with clear status indicators and result presentation. Packaging and distribution are streamlined via electron-builder for Windows, macOS, and Linux.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Installation and Setup
- Windows/macOS/Linux: Download installers from releases or build from source using npm scripts.
- First launch: Configure API URL and key in Settings, then sync rules.
- Usage: Drag-and-drop or select a file, choose validation settings, and validate.

**Section sources**
- [README.md](file://client/desktop_app/README.md#L22-L99)

### Security and Privacy
- Zero-knowledge architecture: Documents and content are not uploaded; validation runs locally.
- Encrypted rule synchronization: Rules are encrypted on the server and decrypted locally.
- Analytics: Only metadata is logged; document content is not collected.

**Section sources**
- [README.md](file://client/desktop_app/README.md#L113-L137)
- [README.md](file://client/desktop_app/README.md#L266-L279)

### UI Components and Interactions
- Views: Validate, History, Settings.
- Controls: File selection, drag-and-drop, validation options, sync button, toast notifications.
- Status indicators: Sync status with visual cues and last-sync time.

**Section sources**
- [index.html](file://client/desktop_app/index.html#L48-L212)
- [styles.css](file://client/desktop_app/styles.css#L87-L157)
- [styles.css](file://client/desktop_app/styles.css#L518-L549)