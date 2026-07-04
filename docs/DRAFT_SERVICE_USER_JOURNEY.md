# DRAFT Service - Law Firm Customer Journey (Simple Explanation)

**Date:** December 10, 2025  
**Audience:** Non-Technical Stakeholders  
**Purpose:** Explain how DRAFT works for law firm customers

---

## 🎯 **THE SIMPLE ANSWER**

Law firms access DRAFT through **two ways**:

1. **Customer Portal** (inside Tenant App) - Web-based UI
2. **Client-Side Tools** (browser extension, desktop app, Word add-in) - Local validation

**All of this is powered by the separate DRAFT Service in the background.**

---

## 👥 **REAL-WORLD SCENARIO**

### **Meet Smith & Associates Law Firm**

They're a TrueVow customer. Here's how they use DRAFT:

---

## 📋 **SCENARIO 1: Setting Up DRAFT (First Time)**

### **What Happens:**

**1. Law Firm Signs Up for TrueVow**
```
Smith & Associates → Signs up → Gets Tenant App access
```

**2. TrueVow Admin Creates API Key (Behind the Scenes)**
```
SaaS Admin Staff:
- Creates tenant: "Smith & Associates" (tenant_id: abc-123)
- Generates DRAFT API key for them (draft_live_xyz789)
- System automatically stores this in configuration
```

**3. Law Firm Accesses Customer Portal**
```
Attorney logs in → Goes to Customer Portal → Sees "DRAFT" menu item
```

**Portal URL:** `https://smith-associates.truevow.law/draft`

---

## 📝 **SCENARIO 2: Browsing Global Templates**

### **What Attorney Sees:**

Attorney Jane logs into the Customer Portal and goes to DRAFT section:

```
Customer Portal > DRAFT > Templates
```

**Screen Shows:**
```
┌─────────────────────────────────────────────────────┐
│         TrueVow DRAFT™ - Template Library            │
├─────────────────────────────────────────────────────┤
│                                                      │
│  [Search: Arizona Personal Injury]                  │
│                                                      │
│  📋 Available Global Templates:                      │
│                                                      │
│  ✅ Arizona Demand Letter Format                     │
│     └─ Practice Area: Personal Injury               │
│     └─ Created by: TrueVow Admin                    │
│     └─ Used by: 127 law firms                       │
│     [Inherit Template] [Preview]                    │
│                                                      │
│  ✅ Statute of Limitations Check (Universal)         │
│     └─ Applies to: All Documents                    │
│     └─ Created by: TrueVow Admin                    │
│     └─ Used by: 453 law firms                       │
│     [Inherit Template] [Preview]                    │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## 🔄 **SCENARIO 3: Inheriting a Template**

### **What Happens When Jane Clicks "Inherit Template":**

**Step 1: Attorney's Action (Customer Portal)**
```
Jane clicks: [Inherit Template] on "Arizona Demand Letter Format"
```

**Step 2: Behind the Scenes**
```
Customer Portal (Frontend)
    ↓ Makes API call
DRAFT Service API
    ↓ Authenticates with tenant API key
DRAFT Database
    ↓ Creates tenant-specific rule
    
CREATE RECORD:
- tenant_id: abc-123 (Smith & Associates)
- rule_name: "Arizona Demand Letter Format"
- inherited_from_template_id: [global template ID]
- is_customized: false
```

**Step 3: Attorney Sees Confirmation**
```
┌─────────────────────────────────────────────────────┐
│  ✅ Template Inherited Successfully!                 │
│                                                      │
│  "Arizona Demand Letter Format" is now available    │
│  for your law firm.                                 │
│                                                      │
│  [View My Rules] [Customize Template]               │
└─────────────────────────────────────────────────────┘
```

**Step 4: Template is Now in Their Rules List**
```
Customer Portal > DRAFT > My Rules

📋 Smith & Associates' Validation Rules:
  
  ✅ Arizona Demand Letter Format
     └─ Inherited from: Global Template
     └─ Status: Active
     [Edit] [Disable] [Customize]
```

---

## ⚙️ **SCENARIO 4: Customizing a Rule**

### **Jane Wants to Add Firm-Specific Requirements:**

**Step 1: Attorney Customizes**
```
Customer Portal > DRAFT > My Rules > Arizona Demand Letter Format

[Edit Rule]

┌─────────────────────────────────────────────────────┐
│  Edit Rule: Arizona Demand Letter Format            │
├─────────────────────────────────────────────────────┤
│                                                      │
│  Rule Name: Arizona Demand Letter Format            │
│                                                      │
│  ✅ Inherited Template Settings:                     │
│     - Required sections: header, facts, liability   │
│     - Font size: 11-14pt                            │
│     - Margins: 1 inch                               │
│                                                      │
│  ➕ Add Firm-Specific Requirements:                  │
│     [✓] Require case number in header               │
│     [✓] Require attorney signature block            │
│     [✓] Require firm logo at top                    │
│                                                      │
│  [Save Changes] [Cancel]                            │
└─────────────────────────────────────────────────────┘
```

**Step 2: Behind the Scenes**
```
Customer Portal
    ↓ API call: PUT /api/v1/tenant/rules/{rule_id}
DRAFT Service
    ↓ Updates rule
DRAFT Database
    ↓ UPDATE:
      - is_customized: true
      - validator_config: {firm-specific settings}
```

**Step 3: Rule is Now Customized**
```
✅ Arizona Demand Letter Format (Customized)
   └─ Based on: Global Template
   └─ Customizations: 3 firm-specific requirements
   └─ Status: Active
```

---

## 📄 **SCENARIO 5: Validating a Document**

### **Attorney Prepares a Demand Letter:**

**Option A: Using Browser Extension**

```
Attorney writes demand letter in Google Docs
    ↓
Clicks DRAFT browser extension icon
    ↓
Extension syncs rules from DRAFT Service
    ↓
Validates document LOCALLY (zero-knowledge)
    ↓
Shows results:
    
┌─────────────────────────────────────────┐
│  DRAFT Validation Results                │
├─────────────────────────────────────────┤
│  Document: Demand Letter - John Doe      │
│                                          │
│  🔴 1 Error:                             │
│     Missing firm logo                    │
│                                          │
│  🟡 2 Warnings:                          │
│     Font size 10pt (minimum is 11pt)    │
│     Missing attorney signature block     │
│                                          │
│  ✅ 15 Checks Passed                     │
│                                          │
│  [Fix Issues] [View Details]            │
└─────────────────────────────────────────┘
```

**Option B: Using Customer Portal**

```
Customer Portal > DRAFT > Validate Document

[Upload Document] or [Paste Text]

↓ Document validated locally in browser (zero-knowledge)

Results shown (same as above)
```

---

## 🔒 **WHERE DOES DATA LIVE?**

### **In DRAFT Service (Centralized Database):**

```
DRAFT Service Database:
├── Global Templates
│   └─ "Arizona Demand Letter Format"
│       Created by: SaaS Admin
│       Available to: ALL law firms
│       tenant_id: NULL
│
└── Tenant-Specific Rules
    └─ Smith & Associates (tenant_id: abc-123)
        └─ "Arizona Demand Letter Format (Customized)"
            Inherited from: Global Template
            Customizations: Firm-specific requirements
            is_customized: true
```

**What's Stored:**
- ✅ Validation rules (what to check)
- ✅ Template configurations
- ✅ Metadata (which rules are active)

**What's NOT Stored:**
- ❌ Document content
- ❌ Client names
- ❌ Case details
- ❌ Any actual legal documents

---

## 🔄 **DAILY WORKFLOW**

### **Morning: Attorney Opens Portal**

```
1. Attorney logs in to Customer Portal
2. Goes to DRAFT section
3. Sees list of their firm's rules
4. Can:
   - Browse new global templates
   - Inherit new templates
   - Customize existing rules
   - View validation history
```

### **During Work: Attorney Writes Document**

```
1. Attorney writes demand letter in Word/Google Docs
2. Clicks DRAFT browser extension
3. Extension:
   - Syncs latest rules from DRAFT Service
   - Validates document LOCALLY
   - Shows results immediately
4. Attorney fixes issues
5. Attorney files document
```

### **No Internet? No Problem:**

```
Browser extension stores rules locally (encrypted)
↓
Can validate documents OFFLINE
↓
Sync updates when back online
```

---

## 🏢 **HOW SEPARATE SERVICE WORKS**

### **Architecture (Simple View):**

```
┌─────────────────────────────────────────────────────┐
│                  Law Firm Attorney                   │
│                 (Smith & Associates)                 │
└─────────────────────┬───────────────────────────────┘
                      │
                      ├─────────────────────────────┐
                      │                             │
                      ▼                             ▼
        ┌─────────────────────┐      ┌─────────────────────┐
        │   Customer Portal    │      │  Browser Extension  │
        │   (Tenant App)       │      │   (Local Device)    │
        │                      │      │                     │
        │ - Browse templates   │      │ - Sync rules        │
        │ - Inherit templates  │      │ - Validate locally  │
        │ - Manage rules       │      │ - Show results      │
        │ - View history       │      │                     │
        └──────────┬───────────┘      └──────────┬──────────┘
                   │                             │
                   │ API calls                   │ API calls
                   │ (tenant key)                │ (tenant key)
                   │                             │
                   └─────────────┬───────────────┘
                                 ▼
                    ┌────────────────────────┐
                    │   DRAFT Service        │
                    │   (Separate Service)   │
                    │                        │
                    │ - Stores rules         │
                    │ - Authenticates users  │
                    │ - Tenant isolation     │
                    │ - Template library     │
                    └────────────┬───────────┘
                                 ▼
                    ┌────────────────────────┐
                    │   DRAFT Database       │
                    │   (Centralized)        │
                    │                        │
                    │ - Global templates     │
                    │ - Tenant rules         │
                    │ - No document content  │
                    └────────────────────────┘
```

---

## 💡 **WHY SEPARATE SERVICE?**

### **Simple Explanation:**

**1. Template Library Needs to be Shared**
```
❌ If each law firm had their own database:
   - TrueVow Admin creates template 1,000 times
   - Updates happen 1,000 times
   - Maintenance nightmare

✅ With centralized DRAFT Service:
   - TrueVow Admin creates template ONCE
   - All law firms can inherit it
   - Updates happen once
   - Easy maintenance
```

**2. Different Access Patterns**
```
Intake Service:
- Each law firm ONLY sees their own cases
- Never needs to see other firms' data
- Per-tenant database makes sense

DRAFT Service:
- Law firms CAN inherit global templates
- Law firms WANT to see what others use (template popularity)
- Centralized database makes sense
```

**3. Zero-Knowledge Still Works**
```
Centralized database stores:
✅ Rules: "Check if statute of limitations is present"
✅ Templates: "Arizona demand letter requires X, Y, Z"
✅ Metadata: "Smith & Associates inherited this template"

Centralized database NEVER stores:
❌ Document content
❌ Client names
❌ Case details
❌ Actual legal work product
```

---

## 🔐 **SECURITY & PRIVACY**

### **How Law Firm Data is Protected:**

**1. Tenant Isolation**
```
Smith & Associates (tenant_id: abc-123)
  ├─ Has their own API key
  ├─ Can only see their own rules
  ├─ Cannot see other firms' customizations
  └─ Cannot access other firms' data

Jones Law Firm (tenant_id: xyz-789)
  ├─ Has their own API key
  ├─ Can only see their own rules
  ├─ Cannot see Smith & Associates' customizations
  └─ Cannot access Smith & Associates' data
```

**2. What's Shared vs. Private**
```
SHARED (All law firms can see):
✅ Global templates created by TrueVow Admin
✅ Template descriptions
✅ Popularity statistics ("127 firms use this")

PRIVATE (Only your firm can see):
✅ Your firm's customizations
✅ Your firm's validation history
✅ Your firm's enabled/disabled rules
✅ Your firm's custom rules
```

**3. Document Content (Zero-Knowledge)**
```
Document Validation:
1. Attorney writes document in Word/Google Docs
2. Browser extension downloads rules from DRAFT Service
3. Validation happens LOCALLY on attorney's device
4. Document content NEVER sent to TrueVow servers
5. Only metadata sent back (e.g., "validation passed")
```

---

## 📊 **COMPARISON: INTAKE vs. DRAFT**

### **Why Different Architecture:**

| Aspect | INTAKE Service | DRAFT Service |
|--------|---------------|---------------|
| **Data Sensitivity** | HIGH (case details, client PII) | LOW (validation rules, no content) |
| **Sharing Needs** | NEVER share across firms | Global templates shared by all |
| **Database** | Per-tenant (intake_abc123) | Centralized (draft schema) |
| **Isolation** | Complete separation | Tenant-scoped in shared DB |
| **Access Pattern** | Only own firm's data | Own rules + global templates |
| **Example Data** | "John Doe's case details" | "Demand letters need X, Y, Z" |

---

## ✅ **BENEFITS FOR LAW FIRMS**

**1. Easy Setup**
```
✅ Log in to Customer Portal
✅ Browse pre-made templates
✅ Click "Inherit" - done!
✅ No manual configuration needed
```

**2. Continuous Improvement**
```
✅ TrueVow Admin updates global templates
✅ Law firms automatically get updates
✅ Can customize for firm-specific needs
✅ Best practices shared across all firms
```

**3. Flexibility**
```
✅ Use global templates as-is
✅ OR customize for your firm
✅ OR create completely custom rules
✅ Mix and match as needed
```

**4. Zero-Knowledge**
```
✅ Documents stay on attorney's device
✅ Validation happens locally
✅ No document content sent to servers
✅ Work product protection maintained
```

---

## 🎯 **SUMMARY**

**For Law Firm Customers:**

1. **Access DRAFT through Customer Portal** (web UI in Tenant App)
2. **Browse global templates** created by TrueVow Admin
3. **Inherit templates** with one click
4. **Customize as needed** for firm-specific requirements
5. **Validate documents** using browser extension or desktop app
6. **All powered by separate DRAFT Service** behind the scenes

**Key Point:**
- Law firms interact with **Customer Portal** (friendly UI)
- Customer Portal talks to **DRAFT Service** (technical backend)
- **DRAFT Service** handles all the technical stuff (rules storage, authentication, tenant isolation)
- Law firms never see the complexity - just a simple UI

**It's like using Gmail:**
- You use the Gmail website (friendly UI)
- Gmail website talks to Google's email servers (technical backend)
- You don't care about the servers - just that email works

**Same concept for DRAFT!**

---

**Last Updated:** December 10, 2025  
**Status:** Simple Explanation for Non-Technical Stakeholders

