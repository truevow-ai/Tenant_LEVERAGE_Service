# Client Implementations

<cite>
**Referenced Files in This Document**
- [client/browser_extension/README.md](file://client/browser_extension/README.md)
- [client/browser_extension/background.js](file://client/browser_extension/background.js)
- [client/browser_extension/content_script.js](file://client/browser_extension/content_script.js)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js)
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js)
- [client/browser_extension/options.js](file://client/browser_extension/options.js)
- [client/browser_extension/manifest.json](file://client/browser_extension/manifest.json)
- [client/desktop_app/README.md](file://client/desktop_app/README.md)
- [client/desktop_app/main.js](file://client/desktop_app/main.js)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js)
- [client/desktop_app/package.json](file://client/desktop_app/package.json)
- [client/word_addin/README.md](file://client/word_addin/README.md)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js)
- [client/word_addin/package.json](file://client/word_addin/package.json)
- [client/README.md](file://client/README.md)
- [docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md)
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
This document provides comprehensive documentation for all TrueVow DRAFT™ client implementations: the browser extension, the desktop application built with Electron, and the Microsoft Word add-in powered by Office.js. It explains the zero-knowledge architecture, client-server synchronization, validation engine implementation, installation and configuration steps, usage patterns, troubleshooting, performance optimization, and cross-platform considerations. The goal is to help developers and administrators deploy, operate, and troubleshoot these clients effectively while maintaining strict privacy and compliance guarantees.

## Project Structure
The client implementations are organized by platform and technology:
- Browser Extension: Manifest V3, service worker, content script, popup, options, and shared validation engine.
- Desktop Application: Electron main process, renderer UI, file reading utilities, and shared validation engine.
- Word Add-In: Office.js task pane, settings persistence, and shared validation engine.

```mermaid
graph TB
subgraph "Browser Extension"
BG["background.js"]
CS["content_script.js"]
POP["popup.js"]
OPT["options.js"]
MAN["manifest.json"]
VE1["validation_engine.js"]
end
subgraph "Desktop App"
MAIN["main.js"]
RND["renderer.js"]
PKG1["package.json"]
VE2["validation_engine.js"]
end
subgraph "Word Add-In"
TP["taskpane.js"]
PKG2["package.json"]
VE3["validation_engine.js"]
end
subgraph "Shared"
DOC["DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md"]
end
BG --- VE1
CS --- VE1
POP --- VE1
RND --- VE2
TP --- VE3
MAN --> BG
MAN --> CS
MAIN --> RND
DOC -. reference .-> BG
DOC -. reference .-> MAIN
DOC -. reference .-> TP
```

**Diagram sources**
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/browser_extension/content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js#L1-L429)
- [client/browser_extension/options.js](file://client/browser_extension/options.js#L1-L182)
- [client/browser_extension/manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js#L1-L503)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/desktop_app/package.json](file://client/desktop_app/package.json#L1-L74)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [client/word_addin/package.json](file://client/word_addin/package.json#L1-L31)
- [docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L1-L437)

**Section sources**
- [client/README.md](file://client/README.md#L1-L78)
- [docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L1-L437)

## Core Components
- Shared Validation Engine: Implements hierarchical rule filtering and validator routing, with local decryption and rule evaluation. It supports multiple validator types and produces structured results with timing metrics.
- Browser Extension: Provides a service worker for background tasks and analytics, a content script for extracting document content from supported web pages, a popup UI for configuration and validation, and options/settings management.
- Desktop Application: Uses Electron to present a native UI, manage file I/O, and orchestrate validation via the shared engine. It persists settings and cached rules locally.
- Word Add-In: Integrates with Office.js to extract document content, manage settings, and render validation results in a task pane.

Key responsibilities:
- Zero-knowledge enforcement: All clients keep document content local and only transmit optional analytics metadata.
- Encrypted rule synchronization: Clients fetch encrypted rule sets and decrypt them locally.
- Hierarchical validation: Rules are filtered by practice area, specialization, document type, and jurisdiction before evaluation.

**Section sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L1-L437)

## Architecture Overview
The clients implement a zero-knowledge architecture where:
- Document content remains on the user’s device.
- Validation rules are fetched from the server, encrypted, and cached locally.
- Validation runs entirely in the client (browser extension, Electron renderer, or Word task pane).
- Optional analytics are sent as metadata-only events.

```mermaid
graph TB
subgraph "Client Devices"
BE["Browser Extension<br/>Service Worker + Content Script + Popup"]
DA["Desktop App<br/>Electron Main + Renderer"]
WA["Word Add-In<br/>Office.js Task Pane"]
end
subgraph "TrueVow Server"
API["/api/v1/draft/sync/rules<br/>and /health"]
end
subgraph "Local Storage"
BR["Browser Storage"]
DR["Desktop Store"]
WR["Word localStorage"]
end
BE --> BR
DA --> DR
WA --> WR
BR --> API
DR --> API
WR --> API
BE --> VE["Shared Validation Engine"]
DA --> VE
WA --> VE
```

**Diagram sources**
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/browser_extension/content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js#L1-L429)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js#L1-L503)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L1-L437)

## Detailed Component Analysis

### Browser Extension
- Manifest defines permissions, host permissions, background service worker, action popup, content script injection, and options page.
- Background script handles analytics logging, periodic sync checks, notifications, and rule synchronization.
- Content script extracts document content from supported pages (Google Docs, Office 365, SharePoint).
- Popup orchestrates settings, sync, and validation, invoking the shared validation engine.
- Options page manages API settings and tests connectivity.

```mermaid
sequenceDiagram
participant U as "User"
participant P as "Popup (popup.js)"
participant CS as "Content Script"
participant BG as "Background (background.js)"
participant VE as "Validation Engine"
participant S as "Server"
U->>P : "Click Validate"
P->>CS : "extractDocument"
CS-->>P : "documentContent"
P->>VE : "validateDocument(content, rules, context)"
VE-->>P : "results"
P-->>U : "Display results"
Note over BG,S : "BG can optionally log analytics via fetch"
```

**Diagram sources**
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js#L323-L371)
- [client/browser_extension/content_script.js](file://client/browser_extension/content_script.js#L10-L23)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L120-L157)

**Section sources**
- [client/browser_extension/manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/browser_extension/content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js#L1-L429)
- [client/browser_extension/options.js](file://client/browser_extension/options.js#L1-L182)
- [client/browser_extension/README.md](file://client/browser_extension/README.md#L1-L265)

### Desktop Application (Electron)
- Main process creates the window, registers menus, system tray, and IPC handlers for file dialogs, reading files, settings, and cached rules.
- Renderer manages UI, drag-and-drop, file selection, validation triggers, and displays results.
- Uses external libraries for file parsing (mammoth for Word, pdf-parse for PDF) and HTTP requests (axios).
- Stores settings and cached rules via electron-store.

```mermaid
sequenceDiagram
participant U as "User"
participant R as "Renderer (renderer.js)"
participant M as "Main (main.js)"
participant FS as "File System"
participant VE as "Validation Engine"
participant S as "Server"
U->>R : "Select File"
R->>M : "open-file-dialog"
M-->>R : "filePaths"
R->>M : "read-file(path)"
M->>FS : "read file"
FS-->>M : "content"
M-->>R : "content"
R->>VE : "validateDocument(content, rules, context)"
VE-->>R : "results"
R-->>U : "Display results"
Note over R,M : "Cached rules persisted via electron-store"
```

**Diagram sources**
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L284-L327)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js#L108-L151)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L43-L84)

**Section sources**
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js#L1-L503)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/desktop_app/package.json](file://client/desktop_app/package.json#L1-L74)
- [client/desktop_app/README.md](file://client/desktop_app/README.md#L1-L314)

### Word Add-In (Office.js)
- Initializes on Word readiness, loads settings and cached rules from localStorage, and exposes UI for sync and validation.
- Extracts document content via Office.js context and delegates validation to the shared engine.
- Presents results in the task pane with summary cards and detailed lists.

```mermaid
sequenceDiagram
participant U as "User"
participant TP as "Task Pane (taskpane.js)"
participant OJ as "Office.js"
participant VE as "Validation Engine"
participant LS as "localStorage"
participant S as "Server"
U->>TP : "Click Validate"
TP->>OJ : "Word.run(context)"
OJ-->>TP : "documentContent"
TP->>LS : "load cached rules"
LS-->>TP : "rules"
TP->>VE : "validateDocument(content, rules, context)"
VE-->>TP : "results"
TP-->>U : "Render results"
```

**Diagram sources**
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L269-L305)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L39-L80)

**Section sources**
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)
- [client/word_addin/package.json](file://client/word_addin/package.json#L1-L31)
- [client/word_addin/README.md](file://client/word_addin/README.md#L1-L318)

### Shared Validation Engine
The validation engine is shared across clients and implements:
- Decryption of encrypted rule sets (conceptual; actual crypto library usage is noted).
- Hierarchical rule filtering by level 1–5 contexts.
- Validator routing for specialized checks (e.g., statute of limitations, required fields, signatures).
- Utility helpers for text extraction and statistics.
- Optional analytics logging (metadata-only) for usage insights.

```mermaid
flowchart TD
Start(["validateDocument"]) --> Decrypt["Decrypt rules (locally)"]
Decrypt --> Filter["Filter by context (level 1..5)"]
Filter --> Loop{"For each applicable rule"}
Loop --> |Yes| Eval["validateRule(document, rule)"]
Eval --> Pass{"passed?"}
Pass --> |Yes| AddPass["Add to passed"]
Pass --> |No| Severity{"severity == error?"}
Severity --> |Yes| AddFail["Add to failed"]
Severity --> |No| AddWarn["Add to warnings"]
AddPass --> Next["Next rule"]
AddFail --> Next
AddWarn --> Next
Next --> Loop
Loop --> |No| Stats["Compute execution_time_ms"]
Stats --> End(["Return results"])
```

**Diagram sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L89-L129)
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L134-L166)

**Section sources**
- [client/browser_extension/validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [client/desktop_app/validation_engine.js](file://client/desktop_app/validation_engine.js#L1-L408)
- [client/word_addin/validation_engine.js](file://client/word_addin/validation_engine.js#L1-L301)

## Dependency Analysis
- Browser Extension depends on:
  - Manifest permissions for storage, activeTab, notifications, and host permissions for target domains.
  - Service worker for background tasks and alarms.
  - Content script for page-specific extraction.
  - Shared validation engine for rule evaluation.
- Desktop Application depends on:
  - Electron main process for window and IPC.
  - Renderer for UI and orchestration.
  - External libraries for file parsing and HTTP.
  - electron-store for persistence.
- Word Add-In depends on:
  - Office.js for content extraction.
  - localStorage for settings and cached rules.
  - Shared validation engine for evaluation.

```mermaid
graph LR
MAN["manifest.json"] --> BG["background.js"]
MAN --> CS["content_script.js"]
BG --> API["/api/v1/draft/sync/rules"]
CS --> VE1["validation_engine.js"]
POP["popup.js"] --> VE1
OPT["options.js"] --> API
MAIN["main.js"] --> RND["renderer.js"]
MAIN --> API
RND --> VE2["validation_engine.js"]
TP["taskpane.js"] --> VE3["validation_engine.js"]
TP --> API
```

**Diagram sources**
- [client/browser_extension/manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L1-L236)
- [client/browser_extension/content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js#L1-L429)
- [client/browser_extension/options.js](file://client/browser_extension/options.js#L1-L182)
- [client/desktop_app/main.js](file://client/desktop_app/main.js#L1-L397)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js#L1-L503)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L1-L440)

**Section sources**
- [client/browser_extension/manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [client/desktop_app/package.json](file://client/desktop_app/package.json#L1-L74)
- [client/word_addin/package.json](file://client/word_addin/package.json#L1-L31)

## Performance Considerations
- Minimize DOM traversal and regex scans by limiting content extraction to essential regions.
- Cache decrypted rules locally to avoid repeated decryption overhead.
- Use streaming or chunked processing for large documents where feasible.
- Debounce UI interactions (e.g., frequent keystrokes) to reduce redundant validations.
- Prefer native regex engines and precompiled patterns for repeated checks.
- Offload heavy operations to background workers or separate threads where supported.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Browser Extension
  - Rules not syncing: verify API URL and key in settings; check background script console; ensure server is reachable.
  - Document extraction fails: confirm supported site (Google Docs, Office 365); check permissions and refresh page.
  - Offline validation not working: ensure rules were synced while online; verify chrome.storage cache.
- Desktop App
  - App won’t start: check system requirements; run from terminal to inspect logs.
  - File opening errors: verify file format support (.docx, .pdf, .txt); check file permissions.
  - Validation rules not syncing: confirm API URL/key; ensure server is running and network connectivity.
  - PDF reading issues: scanned PDFs may require OCR; prefer .docx for best accuracy.
- Word Add-In
  - Add-in not appearing: validate manifest; restart Word; clear Office cache.
  - “Office is not defined” error: ensure Office.js is loaded and wait for Office.onReady.
  - CORS errors: use HTTPS for dev server; add manifest URLs to allowed origins.
  - Rules not syncing: verify API URL/key; check browser console; ensure localStorage is enabled.

**Section sources**
- [client/browser_extension/README.md](file://client/browser_extension/README.md#L189-L214)
- [client/desktop_app/README.md](file://client/desktop_app/README.md#L221-L251)
- [client/word_addin/README.md](file://client/word_addin/README.md#L180-L214)

## Conclusion
The TrueVow DRAFT™ client implementations deliver a robust, zero-knowledge validation solution across browsers, desktop environments, and Microsoft Word. By keeping document content local, synchronizing encrypted rules, and evaluating validations in-context, the clients uphold privacy and compliance while offering flexible usage patterns. The shared validation engine ensures consistent behavior across platforms, and the documented installation, configuration, and troubleshooting procedures facilitate reliable deployment and operation.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Installation and Configuration

- Browser Extension
  - Load unpacked extension in Chrome/Edge/Firefox developer mode.
  - Configure API base URL and API key in the settings page.
  - Sync validation rules and validate documents in supported web pages.

- Desktop Application
  - Install dependencies and run in development mode; build per-platform installers.
  - Configure API settings in the app; sync rules; validate local files via drag-and-drop or menu.

- Word Add-In
  - Install dependencies and start dev server; sideload manifest in Word desktop or deploy via Office 365 Admin.
  - Configure API settings in the task pane; sync rules; validate current document.

**Section sources**
- [client/browser_extension/README.md](file://client/browser_extension/README.md#L22-L66)
- [client/desktop_app/README.md](file://client/desktop_app/README.md#L22-L73)
- [client/word_addin/README.md](file://client/word_addin/README.md#L21-L86)

### Usage Patterns
- Browser Extension: Validate documents in Google Docs or Office 365 by selecting practice area, specialization, document type, and jurisdiction, then clicking validate.
- Desktop App: Drag-and-drop or browse to select a file; choose validation settings; validate and review results.
- Word Add-In: Open a document in Word; configure validation settings in the task pane; click validate and review results.

**Section sources**
- [client/browser_extension/README.md](file://client/browser_extension/README.md#L69-L88)
- [client/desktop_app/README.md](file://client/desktop_app/README.md#L76-L98)
- [client/word_addin/README.md](file://client/word_addin/README.md#L89-L110)

### Client-Server Communication Examples
- Browser Extension: GET /api/v1/draft/sync/rules with Authorization header and X-Client-Version; POST /api/v1/draft/validation/log for analytics.
- Desktop App: GET /api/v1/draft/sync/rules with Authorization header and X-Client-Version; optional analytics logging via console.
- Word Add-In: GET /api/v1/draft/sync/rules with Authorization header and X-Client-Version; results displayed in task pane.

**Section sources**
- [client/browser_extension/background.js](file://client/browser_extension/background.js#L137-L157)
- [client/browser_extension/popup.js](file://client/browser_extension/popup.js#L269-L284)
- [client/desktop_app/renderer.js](file://client/desktop_app/renderer.js#L369-L394)
- [client/word_addin/taskpane.js](file://client/word_addin/taskpane.js#L233-L264)

### Zero-Knowledge and Privacy
- All clients enforce zero-knowledge by keeping document content local and only transmitting optional analytics metadata.
- Validation rules are synced encrypted and decrypted locally.
- Compliance highlights include ABA Model Rules and HIPAA considerations.

**Section sources**
- [docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md](file://docs/DRAFT_CLIENT_SIDE_VALIDATION_ARCHITECTURE.md#L307-L337)
- [client/browser_extension/README.md](file://client/browser_extension/README.md#L225-L240)
- [client/desktop_app/README.md](file://client/desktop_app/README.md#L266-L279)
- [client/word_addin/README.md](file://client/word_addin/README.md#L290-L303)