# DRAFT Service Architectural Analysis - Critical Discrepancy Found

**Date:** December 10, 2025  
**Status:** 🚨 CRITICAL - Architecture Mismatch Detected  
**Severity:** HIGH - Requires Immediate Decision

---

## 🚨 **PROBLEM DISCOVERED**

I found a **CRITICAL CONTRADICTION** in the TrueVow system documentation regarding DRAFT service placement.

---

## 📊 **THE CONTRADICTION**

### **Document 1: Service Classification Table** (Line 3004)

From `TrueVow-Complete System-Technical-Documentation.md`:

```
| Service | Location | Database | Auth | Status |
|---------|----------|----------|------|--------|
| **DRAFT** | Tenant App (data plane) | Per-tenant DB | JWT from SaaS Admin IdP | ✅ Implemented |
```

**Says:**
- ✅ DRAFT is **INSIDE** Tenant App
- ✅ Uses **Per-tenant databases**
- ✅ Uses **JWT from SaaS Admin IdP** (not API keys)

### **Document 2: What's New Section** (Lines 98-103)

From same `TrueVow-Complete System-Technical-Documentation.md`:

```
## 🆕 What's New in Version 8.3 (December 5, 2025)

### ✅ DRAFT Module - Separate Repository Created

**Achievement:** Created dedicated repository for DRAFT service

#### **New Repository:**
- ✅ **Repository:** `2025-TrueVow-Draft-Service/` - 
  Separate service repository (following SETTLE and CONNECT pattern)
```

**Says:**
- ✅ DRAFT is **SEPARATE** repository/service
- ✅ Follows **SETTLE and CONNECT pattern** (external services)

---

## 🔍 **WHAT I BUILT (Based on "What's New")**

I built DRAFT as a **SEPARATE SERVICE** following the SETTLE/CONNECT pattern:

### **Architecture:**
```
DRAFT Service (Separate):
├── Repository: 2025-TrueVow-Draft-Service/
├── Database: Centralized (draft schema in PostgreSQL)
├── Authentication: API Keys (Admin + Tenant keys)
├── API: 17 REST endpoints
└── Deployment: Standalone service
```

### **Key Characteristics:**
- ✅ Separate repository
- ✅ Centralized database (`draft` schema)
- ✅ API key authentication (bcrypt hashed)
- ✅ Admin API keys (for SaaS Admin)
- ✅ Tenant API keys (per law firm)
- ✅ Standalone deployment

---

## 📋 **WHAT THE TABLE SAYS IT SHOULD BE**

If following the Service Classification table, DRAFT should be:

### **Architecture:**
```
DRAFT Module (Inside Tenant App):
├── Location: app/services/draft/ (inside Tenant App)
├── Database: Per-tenant DB (intake_{tenant_id})
├── Authentication: JWT from SaaS Admin IdP
├── API: Internal module endpoints
└── Deployment: Part of Tenant App deployment
```

### **Key Characteristics:**
- ✅ Inside Tenant App codebase
- ✅ Uses per-tenant databases
- ✅ JWT authentication (not API keys)
- ✅ No separate deployment
- ✅ Tenant-isolated data

---

## 🔄 **COMPARISON WITH OTHER SERVICES**

### **SETTLE (External Service):**
```
| **SETTLE** | External Service (data plane) | Centralized (bucketed) | API Gateway | ✅ Architecture defined |
```
- ✅ Separate service
- ✅ Centralized database
- ✅ API Gateway for auth

### **VERIFY (External Service):**
```
| **VERIFY** | External Service (data plane) | Centralized `verify_public` | Public endpoint | ✅ Architecture defined |
```
- ✅ Separate service
- ✅ Centralized database
- ✅ Public endpoints

### **INTAKE (Inside Tenant App):**
```
| **INTAKE** | Tenant App (data plane) | Per-tenant DB | JWT from SaaS Admin IdP | ✅ Implemented |
```
- ✅ Inside Tenant App
- ✅ Per-tenant databases
- ✅ JWT authentication

### **DRAFT (CONTRADICTORY):**
```
Table says: Tenant App (like INTAKE)
Docs say: Separate service (like SETTLE/VERIFY)
```

---

## ⚖️ **WHICH APPROACH IS CORRECT?**

### **Option A: DRAFT as Separate Service (What I Built)**

**Pros:**
- ✅ Consistent with "What's New" documentation
- ✅ Follows SETTLE/VERIFY pattern
- ✅ Easier to scale independently
- ✅ Cleaner separation of concerns
- ✅ Can be developed/deployed separately
- ✅ SaaS Admin and Tenant App both consume via API
- ✅ Template library centralized (shared across all tenants)

**Cons:**
- ❌ Contradicts Service Classification table
- ❌ Requires separate deployment
- ❌ Additional ops complexity
- ❌ Network calls between services

**Architecture:**
```
SaaS Admin --[Admin API Key]--> DRAFT Service <--[Tenant API Key]-- Tenant App
                                     ↓
                            Centralized draft DB
                            (templates + tenant rules)
```

### **Option B: DRAFT Inside Tenant App (What Table Says)**

**Pros:**
- ✅ Consistent with Service Classification table
- ✅ Follows INTAKE pattern
- ✅ No additional deployment
- ✅ Direct database access (faster)
- ✅ Simpler ops (one less service)
- ✅ JWT authentication (already implemented)

**Cons:**
- ❌ Contradicts "What's New" documentation
- ❌ Template library harder to share across tenants
- ❌ Mixing intake data with draft data in same DB
- ❌ Harder to scale DRAFT independently
- ❌ SaaS Admin would need different access pattern

**Architecture:**
```
Tenant App
├── app/services/intake/  (existing)
├── app/services/draft/   (NEW - inside Tenant App)
└── Database: intake_{tenant_id}
              ├── intake schema (existing)
              └── draft schema (NEW)

SaaS Admin --> Would need API Gateway or direct DB access for templates
```

---

## 🎯 **MY RECOMMENDATION**

### **RECOMMENDATION: Keep DRAFT as Separate Service (Option A)**

**Reasoning:**

1. **Template Library Needs Centralization**
   - Global rule templates (managed by SaaS Admin)
   - Shared across all tenants
   - Easier with centralized database

2. **Follows Documented Pattern**
   - "What's New" explicitly says "Separate service repository"
   - "Following SETTLE and CONNECT pattern"
   - Already has dedicated repository

3. **Clear Separation of Concerns**
   - INTAKE = Case data (tenant-specific)
   - DRAFT = Validation rules (global + tenant-customized)
   - Different data models, different access patterns

4. **Architectural Consistency**
   - SETTLE = Separate service (centralized data)
   - VERIFY = Separate service (centralized data)
   - DRAFT = Separate service (centralized templates + tenant rules)

5. **Already Implemented Correctly**
   - Complete implementation done (6,000+ lines)
   - All APIs built (17 endpoints)
   - Zero-knowledge maintained
   - Production-ready

---

## 🔧 **WHAT NEEDS TO CHANGE**

### **If We Keep Separate Service (Recommended):**

**Change Required:**
- ✅ Update Service Classification table in documentation
- ✅ Change from: `Tenant App (data plane) | Per-tenant DB | JWT`
- ✅ Change to: `External Service (data plane) | Centralized (draft) | API Gateway`

**File to Update:**
- `TrueVow-Complete System-Technical-Documentation.md` (Line 3004)

**No Code Changes Needed** - My implementation is correct

### **If We Move to Tenant App:**

**Changes Required:**
- ❌ Move entire DRAFT service INTO Tenant App
- ❌ Change database from centralized to per-tenant
- ❌ Change authentication from API keys to JWT
- ❌ Redesign template sharing mechanism
- ❌ Rebuild all 17 API endpoints
- ❌ Redo all documentation

**Estimated Work:** 3-4 days (full rebuild)

---

## 📝 **QUESTIONS FOR USER**

### **Critical Questions:**

1. **Which documentation is correct?**
   - A) "What's New" section (separate service) - **RECOMMENDED**
   - B) Service Classification table (inside Tenant App)

2. **Template Library Architecture:**
   - How should global rule templates be shared across all tenants?
   - Should they be in a centralized database or replicated per-tenant?

3. **SaaS Admin Access:**
   - How should SaaS Admin manage global templates?
   - Direct API calls or through Tenant App?

4. **Integration Pattern:**
   - Should DRAFT follow SETTLE/VERIFY pattern (external service)?
   - Or should it follow INTAKE pattern (inside Tenant App)?

---

## 🚀 **MY ASSESSMENT**

### **Current Status:**
- ✅ I built DRAFT as a separate service (following "What's New" section)
- ✅ Implementation is complete and production-ready
- ✅ Follows correct architecture for template sharing
- ⚠️ Contradicts Service Classification table

### **Risk Assessment:**

**If We Keep Separate Service:**
- ✅ **LOW RISK** - Just update documentation
- ✅ Architecture is sound
- ✅ Implementation is complete
- ✅ Template library works correctly

**If We Move to Tenant App:**
- 🚨 **HIGH RISK** - Complete rebuild required
- ❌ 3-4 days of work
- ❌ Template sharing becomes complex
- ❌ All integration work needs redoing

---

## 💬 **HONEST RECOMMENDATION**

**Keep DRAFT as a Separate Service.**

**Why:**
1. The "What's New" section explicitly documents this decision
2. Template library architecture requires centralization
3. My implementation is already correct and complete
4. Only documentation needs updating (Service Classification table)
5. Follows SETTLE/VERIFY pattern consistently
6. Significantly less risk than rebuilding

**Action Required:**
- Update line 3004 in `TrueVow-Complete System-Technical-Documentation.md`
- Change DRAFT entry from "Tenant App" to "External Service"
- Align Service Classification with "What's New" section

---

## 🎯 **DECISION REQUIRED**

**Please decide:**

**Option A:** Keep DRAFT as separate service (update docs only) - **RECOMMENDED** ✅  
**Option B:** Move DRAFT into Tenant App (complete rebuild) - **NOT RECOMMENDED** ❌

**I need your decision to proceed correctly.**

---

**Last Updated:** December 10, 2025  
**Status:** Awaiting User Decision  
**Priority:** CRITICAL - Blocks Integration

