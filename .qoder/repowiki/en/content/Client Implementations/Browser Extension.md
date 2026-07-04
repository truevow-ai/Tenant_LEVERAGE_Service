# Browser Extension

<cite>
**Referenced Files in This Document**
- [manifest.json](file://client/browser_extension/manifest.json)
- [background.js](file://client/browser_extension/background.js)
- [content_script.js](file://client/browser_extension/content_script.js)
- [popup.html](file://client/browser_extension/popup.html)
- [popup.js](file://client/browser_extension/popup.js)
- [options.html](file://client/browser_extension/options.html)
- [options.js](file://client/browser_extension/options.js)
- [validation_engine.js](file://client/browser_extension/validation_engine.js)
- [content_styles.css](file://client/browser_extension/content_styles.css)
- [styles.css](file://client/browser_extension/styles.css)
- [README.md](file://client/browser_extension/README.md)
- [MIGRATION_UPDATE.md](file://client/browser_extension/MIGRATION_UPDATE.md)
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
This document describes the TrueVow DRAFT™ Browser Extension client implementation. It covers the extension architecture, including the background service worker, content script injection, and popup interface design. It explains manifest configuration for Chrome, Firefox, and Edge compatibility, details the validation engine that handles document parsing, rule synchronization, and local validation execution, and documents the popup interface for user interaction, options management, and extension configuration. It also includes installation instructions, cross-browser compatibility considerations, content script integration with web-based editors like Google Docs and Office 365, troubleshooting guidance, security considerations, performance optimization tips, and examples of extension-background communication and DOM manipulation for document analysis.

## Project Structure
The browser extension is organized as a pure-JavaScript extension with a manifest, background service worker, content script, popup UI, options UI, shared styles, and a client-side validation engine.

```mermaid
graph TB
subgraph "Extension Root"
M["manifest.json"]
BG["background.js"]
CS["content_script.js"]
POP["popup.html + popup.js"]
OPT["options.html + options.js"]
VE["validation_engine.js"]
STY["styles.css"]
CSTY["content_styles.css"]
end
M --> BG
M --> CS
M --> POP
M --> OPT
POP --> VE
POP --> BG
CS --> BG
POP --> STY
CS --> CSTY
```

**Diagram sources**
- [manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [background.js](file://client/browser_extension/background.js#L1-L236)
- [content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [popup.html](file://client/browser_extension/popup.html#L1-L109)
- [popup.js](file://client/browser_extension/popup.js#L1-L429)
- [options.html](file://client/browser_extension/options.html#L1-L232)
- [options.js](file://client/browser_extension/options.js#L1-L182)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)
- [styles.css](file://client/browser_extension/styles.css#L1-L386)
- [content_styles.css](file://client/browser_extension/content_styles.css#L1-L110)

**Section sources**
- [README.md](file://client/browser_extension/README.md#L117-L136)

## Core Components
- Manifest configuration defines permissions, host permissions, background service worker, action popup, content scripts, icons, options page, and web-accessible resources.
- Background service worker manages extension lifecycle, periodic sync checks, notifications, analytics logging, and rule synchronization.
- Content script extracts document content from supported web editors and can optionally inject a lightweight validation panel.
- Popup UI allows users to configure validation context, synchronize rules, and run validations locally.
- Options UI manages API configuration, sync settings, privacy settings, and default validation preferences.
- Validation engine performs zero-knowledge, client-side validation using hierarchical rule sets and logs metadata-only analytics.

**Section sources**
- [manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [background.js](file://client/browser_extension/background.js#L1-L236)
- [content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [popup.html](file://client/browser_extension/popup.html#L1-L109)
- [popup.js](file://client/browser_extension/popup.js#L1-L429)
- [options.html](file://client/browser_extension/options.html#L1-L232)
- [options.js](file://client/browser_extension/options.js#L1-L182)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L1-L403)

## Architecture Overview
The extension follows a zero-knowledge model: rules are fetched encrypted from the server, decrypted locally, cached, and used to validate documents entirely within the browser. Communication between the popup and background worker is handled via messaging.

```mermaid
sequenceDiagram
participant User as "User"
participant Popup as "Popup UI"
participant BG as "Background Worker"
participant CS as "Content Script"
participant Server as "Tenant App API"
User->>Popup : "Open extension popup"
Popup->>BG : "chrome.runtime.sendMessage({action : 'checkSync'})"
BG-->>Popup : "{last_sync, has_cached_rules, needs_sync}"
User->>Popup : "Click Sync Rules"
Popup->>BG : "chrome.runtime.sendMessage({action : 'logAnalytics', data})"
BG->>Server : "POST /draft/validation/log"
Server-->>BG : "200 OK"
Popup->>Server : "GET /draft/sync/rules?document_type=..."
Server-->>Popup : "{rules,total_rules,version}"
Popup->>BG : "chrome.runtime.sendMessage({action : 'logAnalytics', data})"
BG->>Server : "POST /draft/validation/log"
Popup->>BG : "chrome.storage.local.set({cached_rules,last_sync})"
User->>Popup : "Click Validate Document"
Popup->>CS : "chrome.tabs.sendMessage({action : 'extractDocument'})"
CS-->>Popup : "{success,content}"
Popup->>Popup : "import validation_engine.js"
Popup->>Popup : "validateDocument(content, cached_rules, context)"
Popup-->>User : "Display results"
```

**Diagram sources**
- [background.js](file://client/browser_extension/background.js#L36-L53)
- [popup.js](file://client/browser_extension/popup.js#L244-L318)
- [popup.js](file://client/browser_extension/popup.js#L323-L371)
- [content_script.js](file://client/browser_extension/content_script.js#L10-L23)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)

## Detailed Component Analysis

### Manifest Configuration (Chrome, Firefox, Edge)
- Manifest version 3 with module-type background service worker.
- Permissions include storage, activeTab, and notifications.
- Host permissions include localhost development and production domains.
- Action popup configured with default icon sizes.
- Content script registered for Google Docs, Office 365, and SharePoint with document_idle timing.
- Options page configured.
- Web-accessible resources expose validation assets for broad compatibility.

Cross-browser compatibility:
- Chrome and Edge use manifest v3 service workers and content scripts.
- Firefox supports manifest v3; temporary add-on loading is documented for development.

**Section sources**
- [manifest.json](file://client/browser_extension/manifest.json#L1-L63)
- [README.md](file://client/browser_extension/README.md#L22-L38)

### Background Service Worker
Responsibilities:
- Initializes defaults on install, opens options page, and sets default settings.
- Listens for messages from popup and content scripts for analytics logging and sync status checks.
- Periodic alarm triggers hourly sync checks.
- Auto-sync notification prompts user to sync when needed.
- Synchronizes rules from Tenant App via GET endpoint with client version header.
- Logs analytics metadata to Tenant App when enabled.

Security and privacy:
- Analytics logging sends only metadata; document content is never transmitted.
- Notifications include a “Sync Now” button to open the popup.

**Section sources**
- [background.js](file://client/browser_extension/background.js#L16-L34)
- [background.js](file://client/browser_extension/background.js#L36-L53)
- [background.js](file://client/browser_extension/background.js#L55-L62)
- [background.js](file://client/browser_extension/background.js#L67-L99)
- [background.js](file://client/browser_extension/background.js#L104-L115)
- [background.js](file://client/browser_extension/background.js#L120-L157)
- [background.js](file://client/browser_extension/background.js#L162-L181)
- [background.js](file://client/browser_extension/background.js#L192-L229)
- [background.js](file://client/browser_extension/background.js#L232-L236)

### Content Script Integration
- Listens for messages to extract document content from the current page.
- Supports Google Docs, Office 365, and SharePoint.
- Implements DOM traversal to collect text content from editor containers.
- Provides optional validation panel injection and close behavior.

Integration with editors:
- Google Docs: targets paginated document container and walks text nodes.
- Office 365: targets textbox or editor content areas.
- SharePoint: targets known editor panels.

**Section sources**
- [content_script.js](file://client/browser_extension/content_script.js#L10-L23)
- [content_script.js](file://client/browser_extension/content_script.js#L28-L43)
- [content_script.js](file://client/browser_extension/content_script.js#L48-L72)
- [content_script.js](file://client/browser_extension/content_script.js#L77-L88)
- [content_script.js](file://client/browser_extension/content_script.js#L93-L112)
- [content_script.js](file://client/browser_extension/content_script.js#L115-L138)

### Popup Interface
- UI elements include sync status indicator, sync button, validation form controls, and results display.
- Loads and saves settings to chrome.storage.local.
- Updates specialization dropdown based on selected practice area.
- Checks sync status and displays relative time.
- Handles sync by calling Tenant App GET endpoint and caching rules.
- Validates by extracting content from active tab, importing validation engine, and displaying results.

User experience:
- Disabled validate button until required fields are selected.
- Results grouped by passed, failed, and warnings.
- Smooth scrolling to results display.

**Section sources**
- [popup.html](file://client/browser_extension/popup.html#L17-L81)
- [popup.js](file://client/browser_extension/popup.js#L25-L31)
- [popup.js](file://client/browser_extension/popup.js#L55-L85)
- [popup.js](file://client/browser_extension/popup.js#L90-L118)
- [popup.js](file://client/browser_extension/popup.js#L123-L134)
- [popup.js](file://client/browser_extension/popup.js#L139-L176)
- [popup.js](file://client/browser_extension/popup.js#L189-L216)
- [popup.js](file://client/browser_extension/popup.js#L221-L225)
- [popup.js](file://client/browser_extension/popup.js#L244-L318)
- [popup.js](file://client/browser_extension/popup.js#L323-L371)
- [popup.js](file://client/browser_extension/popup.js#L376-L427)

### Options Management
- API configuration: base URL and API key.
- Sync settings: auto-sync toggle and interval.
- Privacy settings: analytics toggle with zero-knowledge note.
- Validation defaults: default practice area and jurisdiction.
- Saves settings to chrome.storage.local and validates inputs.
- Tests connectivity using general health endpoint.

**Section sources**
- [options.html](file://client/browser_extension/options.html#L136-L226)
- [options.js](file://client/browser_extension/options.js#L38-L74)
- [options.js](file://client/browser_extension/options.js#L79-L92)
- [options.js](file://client/browser_extension/options.js#L97-L134)
- [options.js](file://client/browser_extension/options.js#L140-L155)

### Validation Engine
- Zero-knowledge architecture: rules are decrypted locally and validation runs entirely in the browser.
- Hierarchical validator system: universal, practice area, specialization, document type, jurisdiction.
- Rule filtering by context and execution of specific validator implementations.
- Built-in validators include statute of limitations, required fields, signature block, attorney review, jurisdiction, date format, party names, and court information.
- Utility functions for text extraction from HTML and document statistics.
- Analytics logging function sends metadata-only events to background worker.

**Section sources**
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L43-L84)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L89-L129)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L134-L166)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L175-L187)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L192-L211)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L216-L228)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L233-L240)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L245-L265)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L270-L285)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L289-L303)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L308-L321)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L349-L353)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L358-L368)
- [validation_engine.js](file://client/browser_extension/validation_engine.js#L373-L401)

### UI Styling
- Popup styles define layout, status indicators, form controls, and results presentation.
- Content script styles define a floating panel and highlight overlays for validation feedback.

**Section sources**
- [styles.css](file://client/browser_extension/styles.css#L46-L123)
- [styles.css](file://client/browser_extension/styles.css#L124-L188)
- [styles.css](file://client/browser_extension/styles.css#L190-L272)
- [styles.css](file://client/browser_extension/styles.css#L273-L300)
- [content_styles.css](file://client/browser_extension/content_styles.css#L6-L110)

## Dependency Analysis
- popup.js depends on validation_engine.js for validation and on background.js for analytics logging and sync status.
- content_script.js communicates with popup via chrome.tabs.sendMessage to extract document content.
- background.js coordinates sync, notifications, and analytics logging.
- manifest.json declares permissions, host permissions, content scripts, and web-accessible resources.

```mermaid
graph LR
POP["popup.js"] --> VE["validation_engine.js"]
POP --> BG["background.js"]
CS["content_script.js"] --> POP
BG --> POP
M["manifest.json"] --> BG
M --> CS
M --> POP
M --> OPT["options.js"]
```

**Diagram sources**
- [popup.js](file://client/browser_extension/popup.js#L349-L359)
- [content_script.js](file://client/browser_extension/content_script.js#L332-L334)
- [manifest.json](file://client/browser_extension/manifest.json#L18-L44)

**Section sources**
- [popup.js](file://client/browser_extension/popup.js#L1-L429)
- [content_script.js](file://client/browser_extension/content_script.js#L1-L147)
- [background.js](file://client/browser_extension/background.js#L1-L236)
- [manifest.json](file://client/browser_extension/manifest.json#L1-L63)

## Performance Considerations
- Client-side validation executes in the browser; keep rule sets reasonably sized to minimize runtime.
- Use hierarchical filtering to limit the number of rules evaluated per validation.
- Avoid heavy synchronous DOM operations; leverage existing DOM walking patterns in content scripts.
- Cache rules locally to reduce repeated network requests and enable offline validation.
- Monitor execution time via validation results and optimize regex patterns and validators as needed.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Rules not syncing: verify API URL and API key in settings, check browser console for errors, ensure the Tenant App is running.
- Cannot extract document: confirm the current site is supported (Google Docs or Office 365), refresh the page, and check content script console logs.
- Validation not working offline: ensure rules were synced while online, verify cached rules exist in storage, and clear/re-sync if necessary.

**Section sources**
- [README.md](file://client/browser_extension/README.md#L189-L214)

## Conclusion
The TrueVow DRAFT™ Browser Extension implements a robust, zero-knowledge validation pipeline. It synchronizes encrypted rules from the Tenant App, decrypts them locally, and validates documents entirely within the browser. The architecture supports Chrome, Firefox, and Edge, integrates with Google Docs and Office 365, and provides a secure, privacy-preserving user experience with optional analytics.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Installation Instructions
- Chrome/Edge (development): enable developer mode, load unpacked extension from the extension folder.
- Firefox (development): go to about:debugging, load temporary add-on from manifest.json.

**Section sources**
- [README.md](file://client/browser_extension/README.md#L22-L38)

### Cross-Browser Compatibility Notes
- Manifest v3 is used across Chrome, Edge, and Firefox.
- Temporary add-on loading is supported for Firefox during development.
- Content script matches are aligned with Google Docs, Office 365, and SharePoint URLs.

**Section sources**
- [manifest.json](file://client/browser_extension/manifest.json#L33-L44)
- [README.md](file://client/browser_extension/README.md#L22-L38)

### Content Script Integration Details
- Supported sites: Google Docs, Office 365, SharePoint Online.
- Extraction logic targets editor containers and collects text content.
- Optional panel injection is available for supported sites.

**Section sources**
- [content_script.js](file://client/browser_extension/content_script.js#L28-L43)
- [content_script.js](file://client/browser_extension/content_script.js#L48-L88)
- [content_script.js](file://client/browser_extension/content_script.js#L115-L138)

### Extension-Background Communication Examples
- Popup to background: analytics logging and sync status checks.
- Background to server: rule sync and analytics logging.
- Content script to popup: document content extraction.

**Section sources**
- [background.js](file://client/browser_extension/background.js#L36-L53)
- [background.js](file://client/browser_extension/background.js#L120-L157)
- [background.js](file://client/browser_extension/background.js#L192-L229)
- [content_script.js](file://client/browser_extension/content_script.js#L10-L23)
- [popup.js](file://client/browser_extension/popup.js#L323-L371)

### DOM Manipulation for Document Analysis
- Tree walker used to traverse text nodes in Google Docs.
- Text content extraction from editor containers in Office 365 and SharePoint.
- Optional floating panel and highlight overlays for validation feedback.

**Section sources**
- [content_script.js](file://client/browser_extension/content_script.js#L57-L69)
- [content_script.js](file://client/browser_extension/content_script.js#L77-L88)
- [content_styles.css](file://client/browser_extension/content_styles.css#L6-L110)

### Encrypted Rule Synchronization with Tenant App
- Sync endpoint: GET /draft/sync/rules?document_type=...
- Headers include X-Client-Version.
- Response includes rules array, total_rules, and version.
- Rules cached locally for offline use.

**Section sources**
- [MIGRATION_UPDATE.md](file://client/browser_extension/MIGRATION_UPDATE.md#L17-L35)
- [MIGRATION_UPDATE.md](file://client/browser_extension/MIGRATION_UPDATE.md#L79-L105)
- [popup.js](file://client/browser_extension/popup.js#L269-L291)
- [background.js](file://client/browser_extension/background.js#L202-L224)