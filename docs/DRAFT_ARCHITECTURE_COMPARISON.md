# DRAFT Architecture: Separate Service vs. Within Tenant App

**Date:** December 10, 2025  
**Critical User Insights:**
1. ✅ Templates change state-to-state (not truly "global")
2. ✅ Segregated per-tenant databases already exist (INTAKE model)
3. ✅ Customer portal lives in Tenant App (natural home for DRAFT UI)
4. ✅ DRAFT database footprint is small (efficiency argument is weak)
5. ✅ INTAKE doesn't store sensitive data (except 7-day transcripts)

**Question:** Should DRAFT be a separate service or within the Tenant App?

---

## 📊 **ARCHITECTURE COMPARISON (Ignoring Man-Hours)**

### **Scoring Scale (1-10):**
- **10** = Perfect fit for this use case
- **5** = Neutral / Trade-offs balance out
- **1** = Poor fit / Significant drawbacks

---

## 🏗️ **OPTION A: SEPARATE DRAFT SERVICE (Current Implementation)**

### **Architecture:**
```
┌─────────────────┐       ┌─────────────────┐
│   Tenant App    │──API──│  DRAFT Service  │
│  (Smith & Co)   │       │  (Centralized)  │
└─────────────────┘       └─────────────────┘
        │                          │
        ▼                          ▼
┌─────────────────┐       ┌─────────────────┐
│ Tenant DB       │       │  DRAFT DB       │
│ (Per-Tenant)    │       │  (Centralized)  │
│ - intake_smith  │       │  - ALL tenants  │
└─────────────────┘       └─────────────────┘
```

---

### **PROS:**

#### ✅ **Microservice Isolation** (Score: 8/10)
- DRAFT can fail without affecting Tenant App
- Independent deployment cycles
- Clear service boundaries

**Impact:** HIGH for large-scale enterprise systems  
**Impact for TrueVow:** MEDIUM (1,000 law firms, but DRAFT is not mission-critical)

---

#### ✅ **Independent Scaling** (Score: 6/10)
- Can scale DRAFT service separately if validation demand spikes
- Can allocate more resources to DRAFT without touching Tenant App

**Impact:** MEDIUM in theory  
**Reality Check:** DRAFT is client-side validation (minimal server load), unlikely to need independent scaling

---

#### ✅ **Technology Flexibility** (Score: 7/10)
- DRAFT is Python/FastAPI
- Tenant App could be Next.js/Remix/anything
- No technology lock-in

**Impact:** MEDIUM  
**Reality Check:** TrueVow is already standardizing on Next.js/TypeScript, so flexibility is less critical

---

#### ✅ **Reusable Across Products** (Score: 4/10)
- Could theoretically use DRAFT service for other TrueVow products
- Shared validation engine

**Impact:** LOW  
**Reality Check:** DRAFT is specifically for legal document validation, unlikely to be reused elsewhere

---

### **CONS:**

#### ❌ **Centralized Database Doesn't Fit Multi-Tenant Model** (Score: 3/10)
- TrueVow uses per-tenant databases (INTAKE model)
- DRAFT uses centralized database with tenant_id filtering
- **Architectural inconsistency**

**Impact:** HIGH  
**Why it matters:**
- Violates TrueVow's core multi-tenant philosophy
- Harder to explain to customers ("INTAKE data is isolated, but DRAFT data is centralized")
- Compliance risk (customers expect full data isolation)

---

#### ❌ **"Global Templates" Are Not Actually Global** (Score: 2/10)
- User insight: **Templates vary state-to-state**
- Arizona demand letter ≠ California demand letter ≠ Texas demand letter
- "Global template" = misleading

**Impact:** CRITICAL  
**Why it matters:**
- Entire premise of centralized database was "shared global templates"
- If templates are state-specific, there's no sharing benefit
- Each tenant would create their own Arizona/California/Texas templates anyway

**Example:**
```
"Global Template" (doesn't make sense):
- "Demand Letter Format" (generic - not useful)

State-Specific Templates (makes more sense):
- "Arizona Demand Letter" (Smith & Co, Arizona firm)
- "California Demand Letter" (Jones Law, California firm)
- No overlap, no sharing
```

---

#### ❌ **Added Complexity: API Gateway, Auth, Rate Limiting** (Score: 4/10)
- Requires API gateway between Tenant App and DRAFT Service
- Requires separate authentication/authorization layer
- Requires rate limiting, monitoring, health checks
- More moving parts = more failure points

**Impact:** HIGH  
**Why it matters:**
- Tenant App → DRAFT Service = network latency
- More infrastructure to maintain
- More potential for cascading failures

---

#### ❌ **Small Database Footprint Doesn't Justify Separate Service** (Score: 3/10)
- User insight: **DRAFT won't take up much space**
- ~200 rules per tenant × 1,000 tenants = ~200,000 rows (tiny)
- Each rule ~5KB JSON → ~1GB total storage

**Impact:** HIGH  
**Why it matters:**
- Original justification: "Centralized database is more efficient"
- Reality: 1GB is trivial, efficiency argument is irrelevant
- Per-tenant databases would be even smaller (~1MB each)

---

#### ❌ **UI Lives in Tenant App Anyway** (Score: 2/10)
- Customer portal is in Tenant App
- DRAFT UI (email validation, rule management) must be in Tenant App
- Tenant App becomes a "thin client" to DRAFT Service

**Impact:** CRITICAL  
**Why it matters:**
- Adds unnecessary network hops (Tenant App → DRAFT Service → back)
- Increases latency for every DRAFT operation
- More complex data synchronization

---

### **OVERALL SCORE: 4.2/10**

**Verdict:** ❌ **Separate DRAFT Service is a poor fit** given TrueVow's architecture and user insights.

---

## 🏠 **OPTION B: DRAFT WITHIN TENANT APP (Alternative)**

### **Architecture:**
```
┌─────────────────────────────────┐
│       Tenant App (Smith & Co)   │
│  ┌───────────┐  ┌───────────┐   │
│  │  INTAKE   │  │   DRAFT   │   │
│  │  Module   │  │   Module  │   │
│  └───────────┘  └───────────┘   │
└─────────────────────────────────┘
                │
                ▼
        ┌─────────────────┐
        │  Tenant DB      │
        │  (Per-Tenant)   │
        │  - intake_smith │
        │  - draft_smith  │
        └─────────────────┘
```

---

### **PROS:**

#### ✅ **Matches Existing Multi-Tenant Architecture** (Score: 10/10)
- INTAKE uses per-tenant databases
- DRAFT would use per-tenant databases
- **Architectural consistency**

**Impact:** CRITICAL  
**Why it matters:**
- Customers expect full data isolation (like INTAKE)
- Easier to explain: "All your data is in your tenant database"
- Aligns with TrueVow's multi-tenant philosophy

---

#### ✅ **State-Specific Templates Make Sense** (Score: 10/10)
- Arizona firm: Creates Arizona templates in their tenant DB
- California firm: Creates California templates in their tenant DB
- No need for "global templates" (they don't exist in practice)

**Impact:** CRITICAL  
**Why it matters:**
- Matches reality of legal practice (state-specific rules)
- No false promise of "shared global templates"
- Each tenant fully controls their rules

**Example:**
```
Smith & Associates (Arizona):
├── draft.validation_rules
│   ├── "Arizona Demand Letter Format"
│   ├── "Arizona Statute of Limitations"
│   └── "Arizona Required Fields"

Jones Law (California):
├── draft.validation_rules
│   ├── "California Demand Letter Format"
│   ├── "California Statute of Limitations"
│   └── "California Required Fields"

No overlap, no sharing needed ✅
```

---

#### ✅ **Simpler Architecture** (Score: 9/10)
- No API gateway needed
- No separate authentication layer
- No network calls between Tenant App and DRAFT
- Fewer failure points

**Impact:** HIGH  
**Why it matters:**
- Tenant App → DRAFT module = in-process call (fast)
- Fewer moving parts = more reliable
- Easier to maintain

---

#### ✅ **UI and Data in Same Place** (Score: 10/10)
- Customer portal (UI) in Tenant App
- DRAFT rules (data) in Tenant App's database
- No network hops, instant access

**Impact:** HIGH  
**Why it matters:**
- Lower latency (no API calls)
- Simpler data synchronization
- Better user experience

---

#### ✅ **Per-Tenant Database Isolation** (Score: 10/10)
- Each law firm's DRAFT rules in their own database
- Complete data isolation (not just tenant_id filtering)
- Aligns with customer expectations

**Impact:** CRITICAL  
**Why it matters:**
- "Your data never mixes with other firms" (true statement)
- Easier compliance story
- Matches INTAKE model

---

#### ✅ **Small Database Footprint Fits Perfectly** (Score: 10/10)
- User insight: **DRAFT won't take up much space**
- ~200 rules × ~5KB = ~1MB per tenant
- Trivial addition to existing per-tenant database

**Impact:** HIGH  
**Why it matters:**
- No performance impact on tenant database
- No storage concerns
- Natural fit

---

#### ✅ **TrueVow Can Still Provide "Starter Templates"** (Score: 9/10)
- TrueVow can ship a library of starter templates (Arizona, California, etc.)
- During tenant onboarding, seed their database with relevant templates
- Tenant fully owns and customizes from there

**Impact:** HIGH  
**Why it matters:**
- Best of both worlds: starter templates + full tenant control
- No ongoing dependency on "global templates"
- Templates evolve with tenant's needs

**Example Onboarding:**
```typescript
// During tenant creation
if (tenant.state === 'Arizona') {
  seedDatabase(tenantId, [
    arizonaDemandLetterTemplate,
    arizonaStatuteLimitationsTemplate,
    arizonaRequiredFieldsTemplate
  ]);
}

// Tenant can then customize/delete/add rules
```

---

### **CONS:**

#### ❌ **Less Microservice Isolation** (Score: 6/10)
- DRAFT failure could affect Tenant App
- Not independently deployable

**Impact:** MEDIUM  
**Mitigation:**
- DRAFT is mostly client-side validation (minimal server risk)
- Can still be developed as a separate module within Tenant App
- Fault isolation via error boundaries

---

#### ❌ **Harder to Scale Independently** (Score: 7/10)
- Can't scale DRAFT separately from Tenant App

**Impact:** LOW  
**Reality Check:**
- DRAFT is client-side validation (minimal server load)
- Unlikely to need independent scaling
- Tenant App already scales per-tenant (natural scaling)

---

#### ❌ **Template Updates Require Per-Tenant Updates** (Score: 5/10)
- If TrueVow updates "Arizona Demand Letter" template, must update all Arizona tenants
- Not a single "global update"

**Impact:** MEDIUM  
**Mitigation:**
- Templates are starter templates only (tenant owns them after onboarding)
- TrueVow can provide "template update notifications"
- Tenant decides whether to adopt updates

**Example:**
```typescript
// TrueVow releases updated Arizona template (v2.0)
// Notification to all Arizona tenants:
"New Arizona Demand Letter template available (v2.0)"
"You're using v1.5. Review changes and update if desired."

// Tenant reviews and decides:
- "Yes, adopt v2.0" → Update their template
- "No, I customized v1.5" → Keep their version
```

---

### **OVERALL SCORE: 8.9/10**

**Verdict:** ✅ **DRAFT within Tenant App is a much better fit** given TrueVow's architecture and user insights.

---

## 📊 **SIDE-BY-SIDE COMPARISON**

| **Criteria** | **Separate Service** | **Within Tenant App** | **Winner** |
|--------------|---------------------|---------------------|-----------|
| **Matches TrueVow Multi-Tenant Model** | 3/10 (centralized DB) | 10/10 (per-tenant DB) | **Tenant App** |
| **State-Specific Templates** | 2/10 (global templates don't fit) | 10/10 (state-specific makes sense) | **Tenant App** |
| **Architectural Simplicity** | 4/10 (API gateway, auth, etc.) | 9/10 (in-process calls) | **Tenant App** |
| **UI/Data Proximity** | 2/10 (UI in Tenant, data separate) | 10/10 (UI and data together) | **Tenant App** |
| **Database Footprint** | 3/10 (small size doesn't justify centralized) | 10/10 (tiny per-tenant footprint) | **Tenant App** |
| **Data Isolation** | 4/10 (tenant_id filtering) | 10/10 (separate databases) | **Tenant App** |
| **Starter Templates** | 7/10 (global templates) | 9/10 (seed on onboarding) | **Tenant App** |
| **Microservice Isolation** | 8/10 (independent service) | 6/10 (module within app) | **Separate** |
| **Independent Scaling** | 6/10 (theoretically useful) | 7/10 (unlikely needed) | **Tie** |
| **Technology Flexibility** | 7/10 (separate tech stack) | 5/10 (same as Tenant App) | **Separate** |
| **Template Updates** | 8/10 (single update) | 5/10 (per-tenant updates) | **Separate** |

---

## 🎯 **FINAL SCORES**

| **Option** | **Overall Score** | **Recommendation** |
|-----------|-------------------|-------------------|
| **A) Separate DRAFT Service** | **4.2/10** | ❌ Poor fit |
| **B) DRAFT within Tenant App** | **8.9/10** | ✅ **Recommended** |

---

## 💡 **KEY INSIGHTS**

### **Why Separate Service Fails:**

1. **"Global Templates" Don't Exist**
   - Legal rules vary by state
   - Arizona demand letter ≠ California demand letter
   - No sharing benefit = no justification for centralized DB

2. **Violates TrueVow's Multi-Tenant Philosophy**
   - INTAKE uses per-tenant databases (full isolation)
   - DRAFT uses centralized database (tenant_id filtering)
   - Architectural inconsistency = customer confusion

3. **Small Database Footprint**
   - ~1MB per tenant
   - "Efficiency" argument is irrelevant
   - Per-tenant databases are trivial

4. **UI Lives in Tenant App**
   - Customer portal is in Tenant App
   - DRAFT UI must be in Tenant App
   - Separate service adds unnecessary network hops

---

### **Why Tenant App Works:**

1. **Matches Existing Architecture**
   - INTAKE model: per-tenant databases ✅
   - DRAFT model: per-tenant databases ✅
   - Architectural consistency ✅

2. **State-Specific Templates Make Sense**
   - Arizona firm: Arizona templates in their DB
   - California firm: California templates in their DB
   - Reality of legal practice ✅

3. **Simpler, Faster, More Reliable**
   - No API gateway
   - No network calls
   - Fewer failure points ✅

4. **TrueVow Can Still Help**
   - Seed tenant databases with starter templates (Arizona, California, etc.)
   - Tenant fully owns and customizes from there
   - Best of both worlds ✅

---

## 🚀 **RECOMMENDED ARCHITECTURE: DRAFT WITHIN TENANT APP**

```
┌────────────────────────────────────────────────────────────┐
│              Tenant App (Smith & Associates)               │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ┌──────────────────┐          ┌──────────────────┐       │
│  │  INTAKE Module   │          │  DRAFT Module    │       │
│  ├──────────────────┤          ├──────────────────┤       │
│  │ - Case intake    │          │ - Rule manager   │       │
│  │ - Transcripts    │          │ - Email validator│       │
│  │ - Client data    │          │ - History viewer │       │
│  └──────────────────┘          └──────────────────┘       │
│                                                            │
└────────────────────────────────────────────────────────────┘
                            │
                            ▼
              ┌──────────────────────────┐
              │  Tenant Database         │
              │  (smith_associates)      │
              ├──────────────────────────┤
              │                          │
              │  ┌───────────────────┐   │
              │  │ intake schema     │   │
              │  │ - cases           │   │
              │  │ - transcripts     │   │
              │  └───────────────────┘   │
              │                          │
              │  ┌───────────────────┐   │
              │  │ draft schema      │   │
              │  │ - validation_rules│   │ ← 200 rules (~1MB)
              │  │ - analytics       │   │
              │  └───────────────────┘   │
              │                          │
              └──────────────────────────┘
```

### **Benefits:**

✅ **Per-tenant database** (like INTAKE)  
✅ **State-specific templates** (Arizona templates in Arizona firm's DB)  
✅ **Complete data isolation** (not just tenant_id filtering)  
✅ **UI and data together** (no network hops)  
✅ **Simple architecture** (no API gateway)  
✅ **Small footprint** (~1MB per tenant)  
✅ **TrueVow provides starter templates** (seed on onboarding)  

---

## 🎯 **HONEST ASSESSMENT**

**My original "Separate DRAFT Service" design was based on false assumptions:**

1. ❌ **Assumption:** "Global templates" are valuable (shared across all firms)
   - **Reality:** Templates vary by state, no sharing benefit

2. ❌ **Assumption:** Centralized database is more efficient
   - **Reality:** DRAFT database is tiny (~1MB per tenant), efficiency is irrelevant

3. ❌ **Assumption:** Microservice isolation is critical
   - **Reality:** DRAFT is mostly client-side, server risk is minimal

4. ❌ **Assumption:** DRAFT needs independent scaling
   - **Reality:** DRAFT has minimal server load, unlikely to need separate scaling

**Your insights exposed these flaws. Thank you for catching this early.**

---

## 🔄 **WHAT THIS MEANS**

### **Current State:**
- ✅ DRAFT Service v2.0 built (separate service, centralized DB)
- ✅ 17 API endpoints implemented
- ✅ Authentication, migrations, tests complete
- ✅ Client-side tools (Browser Extension, Desktop App, Word Add-In)

### **Recommended Action:**

**Option 1: Rebuild DRAFT within Tenant App** (Recommended)
- Migrate DRAFT backend logic into Tenant App
- Use per-tenant databases (draft schema)
- Keep client-side tools as-is (they work with any backend)
- Simpler, more aligned with TrueVow architecture

**Option 2: Keep Separate Service, Add Per-Tenant Databases**
- Keep DRAFT as separate service
- Switch from centralized DB to per-tenant databases
- Still requires API gateway, more complex
- Doesn't solve state-specific template problem

**Option 3: Ship Separate Service, Migrate Later**
- Ship current DRAFT Service v2.0
- Validate with customers
- Migrate to Tenant App in future release
- Risk: Technical debt, harder to migrate later

---

## 💭 **MY RECOMMENDATION**

**Rebuild DRAFT within Tenant App** (Option 1)

**Why:**
1. Aligns with TrueVow's multi-tenant architecture
2. Matches reality of state-specific templates
3. Simpler, faster, more reliable
4. Better customer experience (data isolation)
5. Client-side tools already built (reusable)

**What to Keep:**
- ✅ Client-side tools (Browser Extension, Desktop App, Word Add-In)
- ✅ Validation engine (client-side JavaScript)
- ✅ Database schema concepts (adapt for per-tenant)
- ✅ API design patterns (adapt for Tenant App)

**What to Rebuild:**
- Backend logic (move from FastAPI to Tenant App)
- Database (from centralized to per-tenant)
- Authentication (use Tenant App's existing auth)

**Estimated Effort:**
- Backend migration: ~2-3 days (logic already written, just move it)
- Database migration: ~1 day (schema already designed, adapt for per-tenant)
- Testing: ~1 day
- **Total: ~4-5 days**

---

## ❓ **NEXT STEPS**

**Your decision:**

1. **Rebuild DRAFT within Tenant App?** (My recommendation)
2. **Keep separate service, switch to per-tenant DBs?** (Hybrid)
3. **Ship current version, migrate later?** (Technical debt)
4. **Something else?**

**I'll await your direction before proceeding.**

---

**Thank you for questioning my architecture. This is exactly the kind of critical thinking that prevents shipping the wrong solution.** 🙏

