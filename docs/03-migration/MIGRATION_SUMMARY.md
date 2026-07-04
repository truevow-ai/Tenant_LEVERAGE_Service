# DRAFT Migration Summary - Quick Reference

**Status:** ✅ APPROVED  
**Timeline:** 5-6 days  
**Risk Level:** LOW (all work is reusable, easy rollback)

---

## 🎯 **WHAT WE'RE DOING**

**Moving DRAFT from a separate service into Tenant App** (like INTAKE)

---

## 📊 **THE CHANGE**

### **Before (Wrong):**
```
Tenant App → API Call → DRAFT Service → Centralized Database
- Network latency
- More complex
- Wrong architecture pattern
```

### **After (Correct):**
```
Tenant App → Direct Database Access → Per-Tenant Database
- No network calls
- Simpler
- Matches INTAKE pattern
```

---

## ⏱️ **TIMELINE**

| Day | Phase | Tasks |
|-----|-------|-------|
| **Day 1** | Database | Per-tenant schema, state-specific templates |
| **Day 2-3** | Tenant App | Module structure, services, API, UI |
| **Day 4** | Integration | Client tools, SaaS Admin, INTAKE |
| **Day 5** | Testing | Unit, integration, end-to-end tests |
| **Day 6** | Deployment | Production deploy + monitoring |

**Total: 5-6 days** ✅

---

## ✅ **WHAT WE KEEP (NO WASTED WORK)**

- ✅ Browser Extension, Desktop App, Word Add-In (100% reusable)
- ✅ Validation engine (100% reusable)
- ✅ Database schema design (adapt for per-tenant)
- ✅ Business logic (move to Tenant App)
- ✅ All tests and patterns

**Estimated reuse: 80-90% of existing work** ✅

---

## 🔄 **WHAT CHANGES**

| Aspect | Before | After |
|--------|--------|-------|
| **Location** | Separate FastAPI service | Tenant App module |
| **Database** | Centralized | Per-tenant (like INTAKE) |
| **API Calls** | HTTP/REST | Direct function calls |
| **Authentication** | API keys | Tenant App auth |
| **Templates** | Global templates (wrong) | State-specific per tenant |

---

## 📋 **KEY DELIVERABLES**

### **Phase 1: Database**
- Per-tenant DRAFT schema (`draft.validation_rules`, `draft.template_library`, etc.)
- State-specific template library (Arizona, California, Texas, Federal)
- Seed scripts for tenant onboarding

### **Phase 2: Tenant App Module**
- `app/modules/draft/` folder structure
- Services: `rulesService.ts`, `validationService.ts`, `templateService.ts`
- API routes: `/api/draft/rules`, `/api/draft/validation`, `/api/draft/sync`
- UI components: Rule Manager, Validation History, Template Library

### **Phase 3: Integration**
- Update client-side tools (sync endpoint: DRAFT Service → Tenant App)
- Update SaaS Admin (remove DRAFT management, keep onboarding)
- INTAKE integration (validate intake documents)

### **Phase 4: Testing**
- Unit tests (services, components)
- Integration tests (full workflows)
- End-to-end tests (client tools → Tenant App)

### **Phase 5: Deployment**
- Migration script (create schemas, seed templates)
- Rollback plan (if needed)
- Monitoring dashboard

---

## 🎯 **SUCCESS CRITERIA**

**Technical:**
- ✅ All tenant databases have DRAFT schema
- ✅ Client-side tools syncing successfully
- ✅ API response times < 200ms
- ✅ Zero validation errors

**Business:**
- ✅ No customer complaints
- ✅ Validation usage stable
- ✅ Customer satisfaction maintained

---

## 🚀 **NEXT STEPS**

**Immediate:**
1. Review migration plan
2. Confirm approach
3. Begin Phase 1 (database schema)

**This Week:**
- Complete Phases 1-3 (database, Tenant App, integration)

**Next Week:**
- Complete Phases 4-5 (testing, deployment)
- Monitor for 7 days

---

## 📞 **QUESTIONS?**

**Architecture:**
- Why per-tenant databases? → Legal compliance, matches INTAKE
- Why not global templates? → Templates vary by state
- Why integrated? → DRAFT is per-tenant data (like INTAKE)

**Migration:**
- Can we roll back? → YES (keep old service running 30 days)
- What if it fails? → Rollback script included
- How long to migrate? → 5-6 days

**Business:**
- Will customers notice? → NO (client tools work the same)
- Any downtime? → NO (deploy during low-traffic window)
- Any risk? → LOW (easy rollback, 80% code reuse)

---

**Status:** ✅ Ready to implement

**Approval:** CONFIRMED

**Next:** Begin Phase 1 (database schema)

