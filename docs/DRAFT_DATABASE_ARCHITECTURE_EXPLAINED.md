# DRAFT Database Architecture - Centralized for ALL Law Firms

**Date:** December 10, 2025  
**Question:** Is the DRAFT database centralized for one law firm or ALL law firms?  
**Answer:** ✅ **ONE database contains data for ALL law firms** (with tenant isolation)

---

## 🎯 **THE ANSWER**

The DRAFT Service has **ONE centralized database** that contains data for **ALL law firms**.

**Tenant isolation** is achieved through the `tenant_id` column (NOT separate databases).

---

## 📊 **VISUAL EXPLANATION**

### **DRAFT Database (ONE Database for Everyone):**

```sql
-- ONE table for validation rules
draft.validation_rules
├── Row 1: id=001, tenant_id=NULL,     is_template=TRUE,  template_name="Arizona Demand Letter"  ← GLOBAL TEMPLATE
├── Row 2: id=002, tenant_id=NULL,     is_template=TRUE,  template_name="Statute of Limitations"  ← GLOBAL TEMPLATE
├── Row 3: id=003, tenant_id=abc-123,  is_template=FALSE, rule_name="AZ Demand (Smith Custom)"   ← SMITH & ASSOCIATES
├── Row 4: id=004, tenant_id=abc-123,  is_template=FALSE, rule_name="Required Fields"            ← SMITH & ASSOCIATES
├── Row 5: id=005, tenant_id=xyz-789,  is_template=FALSE, rule_name="AZ Demand (Jones Custom)"   ← JONES LAW FIRM
├── Row 6: id=006, tenant_id=xyz-789,  is_template=FALSE, rule_name="Citation Checker"           ← JONES LAW FIRM
└── Row 7: id=007, tenant_id=def-456,  is_template=FALSE, rule_name="Local Rule Validator"       ← BROWN ATTORNEYS
```

**One table, multiple tenants, isolated by `tenant_id`** ✅

---

## 🔒 **HOW TENANT ISOLATION WORKS**

### **Scenario: Smith & Associates Queries Their Rules**

**Request:**
```http
GET /api/v1/tenant/rules
Authorization: Bearer draft_live_smith_associates_key
```

**What DRAFT Service Does:**

```python
# 1. Authenticate API key
api_key_data = authenticate(api_key)
# Returns: {"tenant_id": "abc-123", "access_level": "tenant"}

# 2. Query database with tenant filter
rules = db.query(ValidationRule).filter(
    ValidationRule.tenant_id == "abc-123",  # ← AUTOMATIC FILTER
    ValidationRule.is_template == False
).all()

# 3. Return ONLY Smith & Associates' rules
return [
    {"id": "003", "rule_name": "AZ Demand (Smith Custom)"},
    {"id": "004", "rule_name": "Required Fields"}
]
```

**Smith & Associates CANNOT see:**
- ❌ Jones Law Firm's rules (tenant_id = xyz-789)
- ❌ Brown Attorneys' rules (tenant_id = def-456)

**Smith & Associates CAN see:**
- ✅ Their own rules (tenant_id = abc-123)
- ✅ Global templates (tenant_id = NULL)

---

## 📋 **WHAT'S IN THE DATABASE**

### **Global Templates (Shared by Everyone):**

```sql
-- Row 1
id: 001
tenant_id: NULL  ← No owner (global)
is_template: TRUE
template_name: "Arizona Bar Demand Letter Format"
created_by: SaaS Admin
used_by: 127 law firms  ← Tracked in materialized view
```

**Visible to:** ALL law firms ✅  
**Can modify:** ONLY SaaS Admin ✅

---

### **Smith & Associates' Rules (Private):**

```sql
-- Row 3
id: 003
tenant_id: abc-123  ← Smith & Associates
is_template: FALSE
rule_name: "AZ Demand Letter (Smith Custom)"
inherited_from_template_id: 001  ← Inherited from global template
is_customized: TRUE  ← Customized for Smith's firm
customizations: {"require_firm_logo": true, "require_case_number": true}
```

**Visible to:** ONLY Smith & Associates ✅  
**Can modify:** ONLY Smith & Associates ✅

---

### **Jones Law Firm's Rules (Private):**

```sql
-- Row 5
id: 005
tenant_id: xyz-789  ← Jones Law Firm
is_template: FALSE
rule_name: "AZ Demand Letter (Jones Custom)"
inherited_from_template_id: 001  ← Same global template
is_customized: TRUE  ← Different customizations
customizations: {"require_attorney_photo": true, "font_size_max": 12}
```

**Visible to:** ONLY Jones Law Firm ✅  
**Can modify:** ONLY Jones Law Firm ✅

---

## 🔄 **HOW QUERIES WORK**

### **Example 1: Smith & Associates Lists Their Rules**

**API Call:**
```http
GET /api/v1/tenant/rules
Authorization: Bearer draft_live_smith_key
```

**SQL Query (Automatic Tenant Filter):**
```sql
SELECT * FROM draft.validation_rules
WHERE tenant_id = 'abc-123'  -- ← Automatically added based on API key
  AND is_template = FALSE
  AND is_active = TRUE;
```

**Results:**
```
Row 3: AZ Demand Letter (Smith Custom)
Row 4: Required Fields
```

**CANNOT see:**
- ❌ Row 5 (Jones Law Firm - different tenant_id)
- ❌ Row 6 (Jones Law Firm - different tenant_id)
- ❌ Row 7 (Brown Attorneys - different tenant_id)

---

### **Example 2: Smith & Associates Browses Global Templates**

**API Call:**
```http
GET /api/v1/tenant/rule-templates
Authorization: Bearer draft_live_smith_key
```

**SQL Query:**
```sql
SELECT * FROM draft.validation_rules
WHERE tenant_id IS NULL  -- ← Global templates only
  AND is_template = TRUE
  AND is_active = TRUE;
```

**Results:**
```
Row 1: Arizona Bar Demand Letter Format
Row 2: Statute of Limitations Check
```

**CAN see:**
- ✅ All global templates (available to everyone)

---

### **Example 3: SaaS Admin Creates Global Template**

**API Call:**
```http
POST /api/v1/admin/rule-templates
Authorization: Bearer draft_live_admin_key
```

**SQL Insert:**
```sql
INSERT INTO draft.validation_rules (
    tenant_id,      -- NULL (global)
    is_template,    -- TRUE
    template_name,  -- "New Global Template"
    ...
) VALUES (
    NULL,
    TRUE,
    'New Global Template',
    ...
);
```

**Result:**
- ✅ New global template available to ALL law firms
- ✅ All law firms can inherit it

---

## 💾 **DATABASE SIZE COMPARISON**

### **With Separate Databases (Per-Tenant):**

```
Intake Service:
├── intake_smith_associates (Database 1)
│   └── 10,000 case records
├── intake_jones_law (Database 2)
│   └── 5,000 case records
├── intake_brown_attorneys (Database 3)
│   └── 8,000 case records
└── ... (1,000 law firms = 1,000 databases)
```

**Why separate:** Case data is highly sensitive, never shared

---

### **With Centralized Database (DRAFT):**

```
DRAFT Service:
└── draft database (ONE database)
    └── draft.validation_rules
        ├── 50 global templates (tenant_id=NULL)
        ├── 200 Smith & Associates rules (tenant_id=abc-123)
        ├── 150 Jones Law Firm rules (tenant_id=xyz-789)
        ├── 175 Brown Attorneys rules (tenant_id=def-456)
        └── ... (1,000 law firms = ~200,000 total rules in ONE table)
```

**Why centralized:** 
- ✅ Rules are not sensitive (no client data)
- ✅ Global templates need to be shared
- ✅ Template updates happen once (not 1,000 times)
- ✅ Easier to maintain

---

## 🔐 **SECURITY & ISOLATION**

### **How is Data Isolated if in One Database?**

**1. API Key Contains Tenant ID:**
```
Smith & Associates' API Key (draft_live_abc123xyz):
- tenant_id: abc-123
- access_level: tenant

Jones Law Firm's API Key (draft_live_def456abc):
- tenant_id: xyz-789
- access_level: tenant
```

**2. All Queries Automatically Filtered:**
```python
# Automatic tenant filter applied to every query
def list_rules(api_key):
    tenant_id = get_tenant_from_api_key(api_key)  # abc-123
    
    # Query ONLY this tenant's rules
    rules = db.query(ValidationRule).filter(
        ValidationRule.tenant_id == tenant_id  # ← AUTOMATIC
    ).all()
    
    return rules
```

**3. Database-Level Security:**
```sql
-- Row-level security (optional enhancement)
ALTER TABLE draft.validation_rules ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation ON draft.validation_rules
    USING (
        tenant_id = current_setting('app.tenant_id')::uuid
        OR tenant_id IS NULL  -- Global templates visible to all
    );
```

---

## 💡 **WHY THIS ARCHITECTURE?**

### **Comparison:**

| Question | INTAKE (Per-Tenant DB) | DRAFT (Centralized DB) |
|----------|----------------------|----------------------|
| **Contains sensitive data?** | YES (case details, client PII) | NO (just validation rules) |
| **Needs to share data?** | NEVER | YES (global templates) |
| **Updates needed globally?** | NO | YES (template updates) |
| **Subpoena risk?** | HIGH (client data) | LOW (no client data) |
| **Best architecture:** | Separate databases | Centralized with tenant_id |

---

## 📊 **WHAT'S IN THE CENTRALIZED DATABASE**

### **Data Breakdown:**

**Global Templates (50-100 templates):**
```
tenant_id: NULL
is_template: TRUE
Examples:
- "Arizona Demand Letter Format"
- "Statute of Limitations Check"
- "Required Fields Validator"
```

**Tenant-Specific Rules (~200 per firm × 1,000 firms = 200,000 rules):**
```
tenant_id: abc-123 (Smith & Associates)
is_template: FALSE
Examples:
- "AZ Demand Letter (Smith Custom)" - inherited, customized
- "Smith Firm Letterhead Check" - custom rule
- "Case Number Format Validator" - custom rule

tenant_id: xyz-789 (Jones Law Firm)
is_template: FALSE
Examples:
- "AZ Demand Letter (Jones Custom)" - inherited, customized
- "Jones Signature Requirement" - custom rule
```

**Validation Analytics (Metadata Only):**
```
tenant_id: abc-123
document_type: "demand_letter"
validation_passed: true
errors_count: 0
warnings_count: 2
# NO DOCUMENT CONTENT
```

---

## ✅ **BENEFITS OF CENTRALIZED DATABASE**

**1. Template Updates:**
```
TrueVow Admin updates global template:
- Updates 1 row in database
- ALL law firms get updated template
- Law firms can choose to re-inherit

vs. Per-Tenant:
- Update 1,000 databases
- Risk of inconsistency
- Maintenance nightmare
```

**2. Sharing Best Practices:**
```
Centralized:
- "127 firms use this template" (visible to all)
- Most popular templates shown first
- New firms benefit from established templates

Per-Tenant:
- Each firm starts from scratch
- No visibility into what works
- No network effects
```

**3. Operational Efficiency:**
```
Centralized:
- ONE database to backup
- ONE database to maintain
- ONE database to monitor

Per-Tenant:
- 1,000 databases to backup
- 1,000 databases to maintain
- 1,000 databases to monitor
```

---

## 🎯 **FINAL ANSWER TO YOUR QUESTION**

### **Q: Is the database for one law firm or all law firms?**

**A: ONE database contains data for ALL law firms** (with tenant isolation)

### **Data Breakdown:**

```
DRAFT Database (Centralized):
├── Global Templates: 50 templates
│   └─ tenant_id = NULL
│   └─ Visible to: ALL law firms
│
├── Smith & Associates Rules: 200 rules
│   └─ tenant_id = abc-123
│   └─ Visible to: ONLY Smith & Associates
│
├── Jones Law Firm Rules: 150 rules
│   └─ tenant_id = xyz-789
│   └─ Visible to: ONLY Jones Law Firm
│
├── Brown Attorneys Rules: 175 rules
│   └─ tenant_id = def-456
│   └─ Visible to: ONLY Brown Attorneys
│
└── ... (1,000 law firms)

Total: ~200,000 rows in ONE table
```

### **Security:**

- ✅ **Tenant ID in API key** - Smith's key has tenant_id=abc-123
- ✅ **Automatic filtering** - Queries auto-filter by tenant_id
- ✅ **Row-level security** - Database enforces tenant isolation
- ✅ **No cross-tenant access** - Smith CANNOT see Jones' data

### **Privacy:**

- ✅ Global templates visible to all (intentional - these are templates)
- ✅ Tenant-specific rules visible ONLY to that tenant
- ✅ Customizations private to each tenant
- ✅ No document content stored (zero-knowledge)

---

## 🔄 **COMPARISON WITH INTAKE**

### **INTAKE Service (Per-Tenant Databases):**

```
├── Database: intake_smith_associates
│   └── Contains: Smith & Associates' cases ONLY
│
├── Database: intake_jones_law
│   └── Contains: Jones Law Firm's cases ONLY
│
└── Database: intake_brown_attorneys
    └── Contains: Brown Attorneys' cases ONLY

Reason: Case data is HIGHLY sensitive (client PII, privileged info)
```

---

### **DRAFT Service (Centralized Database):**

```
└── Database: draft (ONE database)
    ├── Global templates (tenant_id = NULL)
    ├── Smith & Associates rules (tenant_id = abc-123)
    ├── Jones Law Firm rules (tenant_id = xyz-789)
    └── Brown Attorneys rules (tenant_id = def-456)

Reason: Rules are NOT sensitive (no client data, just validation logic)
```

---

## 💭 **WHY DIFFERENT ARCHITECTURES?**

### **INTAKE - Per-Tenant Databases:**

**Data Example:**
```
Case #12345 (Smith & Associates):
- Client: John Doe
- Injury: Car accident
- Medical bills: $45,000
- Attorney notes: "Client is very credible witness"
- Settlement goal: $100,000
```

**Sensitivity:** 🔴 **EXTREMELY HIGH**
- Contains client PII
- Contains privileged attorney-client communications
- Contains case strategy
- Subpoena risk is HIGH

**Architecture:** Separate databases ✅

---

### **DRAFT - Centralized Database:**

**Data Example:**
```
Rule #003 (Smith & Associates):
- Rule: "Arizona demand letters must include statute of limitations"
- Check: Validate that document contains SOL section
- Error message: "Missing statute of limitations section"
- Config: {"required_sections": ["header", "facts", "SOL", "damages"]}
```

**Sensitivity:** 🟢 **LOW**
- No client data
- No case details
- Just validation rules (generic)
- Subpoena risk is LOW

**Architecture:** Centralized database ✅

---

## 🎯 **ANALOGY**

Think of it like **Gmail vs. Google Docs Templates:**

### **Gmail (Like INTAKE):**
```
Your emails are in YOUR mailbox ONLY
- smith@lawfirm.com's emails ≠ jones@lawfirm2.com's emails
- Complete separation
- Highly sensitive data

Architecture: Separate mailboxes (per-user isolation)
```

### **Google Docs Templates (Like DRAFT):**
```
Templates are in ONE library:
- "Resume Template" - available to everyone
- "Invoice Template" - available to everyone
- "Your custom template" - visible only to you

All stored in ONE system with user_id isolation
```

**DRAFT works like Google Docs Templates:**
- Global templates visible to all
- Your customizations visible only to you
- All in ONE database with tenant_id isolation

---

## ✅ **BENEFITS OF CENTRALIZED APPROACH**

**1. Template Library:**
```
✅ TrueVow Admin creates "Arizona Demand Letter Format" ONCE
✅ All 1,000 law firms can inherit it
✅ Updates happen ONCE (not 1,000 times)
```

**2. Network Effects:**
```
✅ "127 firms use this template" - visible to all
✅ Most popular templates shown first
✅ New firms benefit from established best practices
```

**3. Operational Efficiency:**
```
✅ ONE database to backup (not 1,000)
✅ ONE database to maintain
✅ ONE database to monitor
✅ Lower costs
```

**4. Still Secure:**
```
✅ Tenant isolation enforced by API keys
✅ Automatic tenant_id filtering
✅ Row-level security (optional)
✅ No document content stored (zero-knowledge)
```

---

## 🚨 **IMPORTANT CLARIFICATIONS**

### **What Law Firms Share:**

✅ **Global templates** (intentional - these are best practice templates)
```
Example: "Arizona Demand Letter Format"
- Created by TrueVow Admin
- Based on Arizona Bar rules
- Generic validation logic
- No firm-specific data
```

### **What Law Firms DON'T Share:**

❌ **Customizations** (private to each firm)
```
Example: Smith's custom rule "Require firm logo"
- Only Smith & Associates can see this
- Other firms cannot access it
- Private to Smith's tenant_id
```

❌ **Validation History** (private to each firm)
```
Example: "Smith validated 50 demand letters this month"
- Only Smith can see their history
- Other firms cannot access it
- Tenant-scoped analytics
```

❌ **Document Content** (NEVER stored anywhere)
```
Zero-Knowledge:
- Document content NEVER leaves attorney's device
- Validation happens locally
- No content stored in DRAFT database
- No content stored in Intake database
- No content stored anywhere
```

---

## 📊 **COMPLETE PICTURE**

```
┌─────────────────────────────────────────────────────────────┐
│              DRAFT Service (ONE Database)                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────────────────────────────────────┐         │
│  │  Global Templates (tenant_id = NULL)           │         │
│  │  ✅ Created by: TrueVow Admin                  │         │
│  │  ✅ Visible to: ALL law firms                   │         │
│  │  ✅ Examples: 50 templates                      │         │
│  │  ✅ Used by: All 1,000 law firms                │         │
│  └────────────────────────────────────────────────┘         │
│                                                              │
│  ┌────────────────────────────────────────────────┐         │
│  │  Smith & Associates (tenant_id = abc-123)      │         │
│  │  ✅ 200 tenant-specific rules                   │         │
│  │  ✅ 50 inherited from global templates          │         │
│  │  ✅ 30 customized inherited rules               │         │
│  │  ✅ 120 completely custom rules                 │         │
│  │  ❌ CANNOT see other firms' rules               │         │
│  └────────────────────────────────────────────────┘         │
│                                                              │
│  ┌────────────────────────────────────────────────┐         │
│  │  Jones Law Firm (tenant_id = xyz-789)          │         │
│  │  ✅ 150 tenant-specific rules                   │         │
│  │  ✅ 40 inherited from global templates          │         │
│  │  ✅ 20 customized inherited rules               │         │
│  │  ✅ 90 completely custom rules                  │         │
│  │  ❌ CANNOT see Smith's rules                    │         │
│  └────────────────────────────────────────────────┘         │
│                                                              │
│  └── ... (998 more law firms)                               │
│                                                              │
└─────────────────────────────────────────────────────────────┘

Total: ~200,000 rules in ONE centralized database
Isolation: Via tenant_id column + API key authentication
Security: Row-level filtering + zero-knowledge architecture
```

---

## 🎯 **FINAL ANSWER**

**Q: Is the database centralized for all attorneys/staff using DRAFT for one law firm, or does it contain data for all law firms?**

**A: The database contains data for ALL law firms** (with tenant isolation)

**How it works:**
1. ✅ ONE database for the entire DRAFT Service
2. ✅ Contains global templates (shared by all)
3. ✅ Contains tenant-specific rules (isolated by tenant_id)
4. ✅ Each law firm sees ONLY their own rules + global templates
5. ✅ API keys enforce tenant isolation
6. ✅ No document content stored (zero-knowledge)

**It's secure, efficient, and maintains complete tenant isolation.**

---

**Is this clear now? Should I create a diagram to visualize this better?**

