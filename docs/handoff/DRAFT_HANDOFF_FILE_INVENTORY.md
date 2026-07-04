# DRAFT Service - File Inventory for Tenant App Agent

**Date:** December 8, 2025  
**Purpose:** Complete list of files available for Tenant App integration

---

## 📦 **FILES TO COPY FROM DRAFT SERVICE**

### **1. Client-Side Validation Engine**

**Source:** `2025-TrueVow-Draft-Service/client/browser_extension/validation_engine.js`

**Destination (Tenant App):** `web/draft/js/validation_engine.js`

**Purpose:** Core validation logic that runs entirely client-side (zero-knowledge)

**Size:** ~500 lines

**Dependencies:** None (standalone JavaScript)

**Copy Command:**
```bash
cp "C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service\client\browser_extension\validation_engine.js" "C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Tenant-Application\web\draft\js\validation_engine.js"
```

---

## 🔄 **FILES TO ADAPT FROM SAAS ADMIN**

### **2. Email Attachment Validator Component**

**Source:** `2025-TrueVow-SaaS-Administration/components/draft/EmailAttachmentValidator.tsx`

**Destination (Tenant App):** `web/draft/email-validator.html` + `web/draft/js/email-validator.js`

**Status:** Needs conversion from React to Vanilla JS/HTML

**What to Convert:**
- React component → HTML template
- JSX → Plain JavaScript
- Tailwind classes → Standard CSS
- React hooks (useState) → Vanilla JS state management

**Estimated Conversion Time:** 2-3 hours

---

### **3. Email Validation History Page**

**Source:** `2025-TrueVow-SaaS-Administration/app/(dashboard)/draft/email-validations/page.tsx`

**Destination (Tenant App):** `web/draft/validation-history.html` + `web/draft/js/validation-history.js`

**Status:** Needs conversion from Next.js to Vanilla JS/HTML

**What to Convert:**
- Next.js page → HTML template
- Server-side data fetching → Client-side API calls
- React components → Vanilla JS
- Tailwind → Standard CSS

**Estimated Conversion Time:** 2-3 hours

---

## 🆕 **FILES TO CREATE (NEW)**

### **4. Python DRAFT API Client**

**Location:** `app/services/draft/client.py`

**Purpose:** Python client for calling DRAFT API from Tenant App backend

**Reference:** See `TENANT_APP_DRAFT_INTEGRATION_GUIDE.md` for complete code

**Estimated Time:** 30 minutes

---

### **5. DRAFT Module Dashboard**

**Location:** `web/draft/index.html`

**Purpose:** Landing page for DRAFT module in Customer Portal

**Reference:** See `TENANT_APP_DRAFT_INTEGRATION_GUIDE.md` for template

**Estimated Time:** 1 hour

---

### **6. Download Tools Page**

**Location:** `web/draft/download-tools.html`

**Purpose:** Download links for browser extension, desktop app, Word add-in

**Estimated Time:** 1 hour

**Content:**
```html
<h2>Download Client-Side Validation Tools</h2>

<div class="tool-card">
    <h3>Browser Extension</h3>
    <p>Validate documents in Google Docs, Office 365</p>
    <a href="/downloads/truevow-draft-extension.zip">Download for Chrome/Edge/Firefox</a>
</div>

<div class="tool-card">
    <h3>Desktop App</h3>
    <p>Validate local files (.docx, .pdf)</p>
    <a href="/downloads/truevow-draft-desktop.exe">Download for Windows</a>
    <a href="/downloads/truevow-draft-desktop.dmg">Download for macOS</a>
</div>

<div class="tool-card">
    <h3>Word Add-In</h3>
    <p>Validate directly in Microsoft Word</p>
    <a href="/downloads/truevow-draft-word-addin.zip">Download Word Add-In</a>
</div>
```

---

### **7. Validation Rules Viewer**

**Location:** `web/draft/rules-viewer.html`

**Purpose:** Display active validation rules (read-only)

**Estimated Time:** 2 hours

**Features:**
- Fetch rules from DRAFT API
- Display by hierarchy level (1-5)
- Filter by practice area, document type, jurisdiction
- Read-only (customers can't edit global rules)

---

## 🔧 **INTEGRATION POINTS**

### **Tenant App Email Integration**

**Current Email System:**
- Gmail integration: `app/services/integrations/calendar/google/google_calendar.py`
- Outlook integration: `app/services/integrations/calendar/outlook/outlook_calendar.py`

**Enhancement Needed:**
The Gmail/Outlook integrations in Tenant App are currently for **calendar only**. You need to add **email attachment methods** (same as we did in SaaS Admin).

**Files to Enhance:**
1. Check if email integrations exist in Tenant App
2. If not, copy from SaaS Admin: `lib/integrations/email/gmail.ts` and `outlook.ts`
3. Convert TypeScript → Python (or create Python wrappers)

---

## 📊 **API ENDPOINT SUMMARY**

**DRAFT Service API (Available Now):**

| Endpoint | Method | Purpose | Auth |
|----------|--------|---------|------|
| `/api/v1/email/validation-context` | POST | Get validation rules | Tenant API Key |
| `/api/v1/email/validation-log` | POST | Log validation metadata | Tenant API Key |
| `/api/v1/email/validation-history` | GET | Get validation history | Tenant API Key |
| `/api/v1/email/validation-stats` | GET | Get statistics | Tenant API Key |
| `/api/v1/email/health` | GET | Health check | None |

**Authentication:**
```
Header: Authorization: Bearer {tenant_api_key}
```

---

## 🎯 **IMPLEMENTATION PRIORITY**

**Phase 1 (Must Have):**
1. Python DRAFT client (`app/services/draft/client.py`)
2. Email validator page (`web/draft/email-validator.html`)
3. Validation engine JS (`web/draft/js/validation_engine.js`)

**Phase 2 (Should Have):**
4. Validation history page (`web/draft/validation-history.html`)
5. DRAFT dashboard (`web/draft/index.html`)

**Phase 3 (Nice to Have):**
6. Download tools page
7. Rules viewer page

---

## 🚨 **CRITICAL NOTES**

### **1. Zero-Knowledge Architecture**
- NEVER send document content to server
- Validation runs entirely in browser JavaScript
- Only log metadata (practice area, result, error counts)

### **2. Email Subject Hashing**
- NEVER log raw email subjects
- Always hash with SHA-256
- Client sends raw subject → backend hashes it

### **3. Tenant Isolation**
- Always include `tenant_id` in API calls
- Backend filters data by tenant
- Customers only see their own validation history

### **4. API Key Security**
- API key stored in environment variable
- NEVER expose in frontend JavaScript
- Backend makes API calls (proxies requests)

---

## 📝 **DOCUMENTATION TO SHARE**

**Give Tenant App Agent These Files:**

1. ✅ `TENANT_APP_DRAFT_INTEGRATION_GUIDE.md` - Implementation guide
2. ✅ `DRAFT_HANDOFF_FILE_INVENTORY.md` - This file
3. ✅ `DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md` - Architecture overview
4. ✅ `EMAIL_ATTACHMENT_VALIDATION_IMPLEMENTATION_SUMMARY.md` - What was built
5. ✅ `2025-TrueVow-Draft-Service/client/browser_extension/validation_engine.js` - Validation engine
6. ⏳ Backend API documentation (from DRAFT service)

---

## ✅ **SUCCESS CRITERIA**

**Tenant App Agent is done when:**

- [ ] DRAFT module accessible at `/draft` in Tenant App
- [ ] Attorneys can validate email attachments
- [ ] Validation history displays (tenant-specific only)
- [ ] Client tools download page exists
- [ ] Python DRAFT client works
- [ ] Zero-knowledge verified (no content sent to server)
- [ ] Tests created and passing
- [ ] Documentation updated

---

**Total Files to Create:** ~10 files  
**Estimated Implementation Time:** 3-4 days  
**Dependencies:** DRAFT Service API (ready), Email integrations (may need enhancement)  

**Ready to hand off!** 🚀

---

**Last Updated:** December 8, 2025  
**Prepared By:** DRAFT Service Development Agent  
**For:** Tenant App Development Agent

