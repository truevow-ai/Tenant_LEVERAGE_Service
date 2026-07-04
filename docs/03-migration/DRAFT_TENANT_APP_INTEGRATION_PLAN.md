# DRAFT Integration into Tenant App - Structure Plan

**Date:** December 10, 2025  
**Status:** Architecture Plan Before Implementation  
**Based On:** Tenant App architecture review (Python FastAPI backend)

---

## 🎯 **DISCOVERY SUMMARY**

### **Tenant App Structure:**
- **Backend:** Python FastAPI (NOT Next.js)
- **Services Location:** `app/services/`
- **Pattern:** Each service has its own folder with sub-components
- **Example:** `app/services/intake/` - well-organized with subdirectories
- **Database:** Per-tenant PostgreSQL databases

### **INTAKE Service Structure (Reference):**
```
app/services/intake/
├── __init__.py
├── service.py                    (Main service)
├── README.md                     (Documentation)
├── assets/                       (Templates, resources)
├── booking/                      (Submodule)
├── fsm/                          (Finite state machine)
├── nlp/                          (NLP engine)
├── components/                   (Core components)
└── [many other subdirectories]
```

---

## 📂 **RECOMMENDED DRAFT STRUCTURE**

### **New Folder:** `app/services/draft/`

```
app/services/draft/
│
├── __init__.py                           ✨ Module initialization
├── service.py                            ✨ Main DRAFT service class
├── README.md                             ✨ "DRAFT Compliance Validator Service"
│
├── validation/                           📊 Validation Engine
│   ├── __init__.py
│   ├── engine.py                         (Core validation logic)
│   ├── rule_evaluator.py                (Evaluate rules against documents)
│   ├── result_formatter.py              (Format validation results)
│   └── zero_knowledge.py                (Zero-knowledge processing)
│
├── rules/                                📋 Rule Management
│   ├── __init__.py
│   ├── rule_manager.py                  (CRUD operations for rules)
│   ├── rule_set_manager.py              (Manage rule sets)
│   ├── rule_types.py                    (Rule type definitions)
│   └── encryption.py                    (Rule encryption for sync)
│
├── templates/                            📚 Template Library
│   ├── __init__.py
│   ├── template_manager.py              (Browse, apply templates)
│   ├── template_importer.py             (Import new templates)
│   └── state_templates.py               (State-specific logic)
│
├── analytics/                            📈 Validation Analytics
│   ├── __init__.py
│   ├── analytics_service.py             (Track validation events)
│   ├── statistics.py                    (Calculate statistics)
│   └── reports.py                       (Generate reports)
│
├── sync/                                 🔄 Client Tool Sync
│   ├── __init__.py
│   ├── sync_service.py                  (Sync rules to client tools)
│   ├── encryption_handler.py            (Handle encrypted rule sync)
│   └── version_manager.py               (Track client versions)
│
├── api/                                  🌐 API Endpoints
│   ├── __init__.py
│   ├── rules.py                         (Rule CRUD endpoints)
│   ├── validation.py                    (Validation endpoints)
│   ├── templates.py                     (Template endpoints)
│   ├── sync.py                          (Client sync endpoints)
│   └── analytics.py                     (Analytics endpoints)
│
├── models/                               🗄️ Database Models
│   ├── __init__.py
│   ├── validation_rule.py               (ValidationRule model)
│   ├── template_library.py              (TemplateLibrary model)
│   ├── validation_history.py            (ValidationHistory model)
│   └── rule_set.py                      (RuleSet model)
│
├── schemas/                              📝 Pydantic Schemas
│   ├── __init__.py
│   ├── rule_schemas.py                  (Request/response schemas)
│   ├── validation_schemas.py            (Validation request/response)
│   ├── template_schemas.py              (Template schemas)
│   └── analytics_schemas.py             (Analytics schemas)
│
├── db/                                   💾 Database Utilities
│   ├── __init__.py
│   ├── connection.py                    (Per-tenant DB connection)
│   └── queries.py                       (Common queries)
│
├── integrations/                         🔗 Integration Points
│   ├── __init__.py
│   ├── intake_integration.py            (Validate INTAKE documents)
│   └── email_integration.py             (Email attachment validation)
│
├── tests/                                🧪 Tests
│   ├── __init__.py
│   ├── test_validation_engine.py
│   ├── test_rule_manager.py
│   ├── test_template_manager.py
│   └── test_api_endpoints.py
│
└── assets/                               📦 Static Assets
    ├── rule_type_definitions.json
    └── validation_error_messages.json
```

---

## 🎨 **VISUAL FOLDER NAMING CONVENTION**

### **Folder Names Chosen for Developer Clarity:**

**`draft/`** - Clear, short, memorable
- ✅ Immediately recognizable as "DRAFT Compliance Validator"
- ✅ Consistent with service naming (`intake`, `monitoring`, `compliance`)
- ✅ No confusion (not `validation` or `compliance` which are generic)

**Alternative Names Considered:**
- ❌ `document_validation/` - Too generic, doesn't convey DRAFT specifically
- ❌ `compliance_validator/` - Conflicts with existing `compliance/` service
- ❌ `draft_service/` - Redundant (already in `services/` folder)
- ✅ **`draft/`** - Perfect balance of clarity and brevity

---

## 📊 **FILE ORGANIZATION RATIONALE**

### **1. Separation of Concerns:**
- **`validation/`** - Core validation logic (client-side engine logic)
- **`rules/`** - Rule management (CRUD, encryption)
- **`templates/`** - Template library (browse, apply)
- **`analytics/`** - Tracking and reporting
- **`sync/`** - Client tool synchronization
- **`api/`** - API endpoint definitions

### **2. Follows INTAKE Pattern:**
- Similar structure to `app/services/intake/`
- Familiar to developers already working on Tenant App
- Consistent with project conventions

### **3. Clear Visual Hierarchy:**
```
app/services/
├── intake/           ← Existing (familiar structure)
├── draft/            ← NEW (similar structure)
├── compliance/       ← Existing
├── monitoring/       ← Existing
└── ...
```

---

## 🔌 **INTEGRATION POINTS**

### **1. API Router Integration:**
**File:** `app/api/v1/router.py`

```python
# Add DRAFT endpoints
from app.services.draft.api import rules, validation, templates, sync, analytics

api_router.include_router(rules.router, prefix="/draft/rules", tags=["DRAFT Rules"])
api_router.include_router(validation.router, prefix="/draft/validation", tags=["DRAFT Validation"])
api_router.include_router(templates.router, prefix="/draft/templates", tags=["DRAFT Templates"])
api_router.include_router(sync.router, prefix="/draft/sync", tags=["DRAFT Sync"])
api_router.include_router(analytics.router, prefix="/draft/analytics", tags=["DRAFT Analytics"])
```

### **2. INTAKE Integration:**
**File:** `app/services/intake/validation/draft_integration.py`

```python
from app.services.draft.validation.engine import ValidationEngine

async def validate_intake_document(document_type: str, document_content: str):
    """Validate documents uploaded during INTAKE"""
    engine = ValidationEngine()
    result = await engine.validate(document_type, document_content)
    return result
```

### **3. Database Connection:**
**File:** `app/services/draft/db/connection.py`

```python
from app.core.database import get_tenant_db

async def get_draft_db():
    """Get per-tenant database connection for DRAFT"""
    return await get_tenant_db()
```

---

## 📝 **README.md Content (Visual Introduction)**

**File:** `app/services/draft/README.md`

```markdown
# DRAFT™ - Document Review & Automation For Transparency

**Zero-Knowledge Compliance Validator for Legal Documents**

---

## 🎯 Purpose

DRAFT validates legal documents (demand letters, complaints, motions, etc.) against Bar rules and firm-specific standards. All validation happens **client-side** (zero-knowledge architecture).

## 🏗️ Architecture

- **Per-Tenant Database:** Each law firm's rules in their own database
- **State-Specific Templates:** Arizona, California, Texas, Federal templates
- **Zero-Knowledge:** Documents never uploaded, validation happens locally
- **Client Tools:** Browser Extension, Desktop App, Word Add-In

## 📂 Structure

```
draft/
├── validation/       Core validation engine
├── rules/            Rule management (CRUD)
├── templates/        Template library (state-specific)
├── analytics/        Validation tracking
├── sync/             Client tool synchronization
├── api/              FastAPI endpoints
└── models/           SQLAlchemy models
```

## 🔗 Integration Points

- **INTAKE:** Validates documents uploaded during intake
- **Email:** Validates email attachments
- **Client Tools:** Syncs rules to Browser Extension, Desktop App, Word Add-In

## 🚀 Quick Start

```python
from app.services.draft import DraftService

# Initialize service
draft = DraftService()

# Get rules for document type
rules = await draft.get_rules_for_document_type("demand_letter")

# Validate document (metadata only, no content)
result = await draft.log_validation(
    document_type="demand_letter",
    validation_passed=True,
    errors=[],
    warnings=[]
)
```

## 📚 Documentation

- **Database Schema:** `database/schemas/draft_per_tenant.sql`
- **State Templates:** `database/seeds/state_templates/`
- **Migration Plan:** `docs/03-migration/DRAFT_MIGRATION_PLAN.md`

---

**Status:** ✅ Integrated into Tenant App (per-tenant architecture)
```

---

## ✅ **VISUAL CLARITY FOR DEVELOPERS**

### **Why This Structure Works:**

**1. Self-Documenting Folder Names:**
- `validation/` → "Oh, this is the validation engine"
- `rules/` → "This manages validation rules"
- `templates/` → "State-specific templates here"
- `sync/` → "Client tool synchronization"

**2. Consistent with INTAKE Pattern:**
- Developers familiar with INTAKE will immediately understand DRAFT
- Same conventions, same structure

**3. README.md at Root:**
- First thing a developer sees when opening `draft/` folder
- Clear explanation of purpose before diving into code

**4. Separation by Concern:**
- Each subdirectory has a clear, single responsibility
- Easy to navigate ("I need to add a new rule type → `rules/rule_types.py`")

---

## 🚀 **NEXT STEPS**

**Phase 2 Implementation:**
1. ✅ Structure defined (this document)
2. ⏳ Create folder structure
3. ⏳ Implement core services
4. ⏳ Create API endpoints
5. ⏳ Write tests
6. ⏳ Integration with INTAKE

**Estimated Time:** 2-3 days

---

## 📋 **APPROVAL CHECKLIST**

Before proceeding with Phase 2:
- [x] Reviewed Tenant App architecture (Python FastAPI)
- [x] Analyzed INTAKE service structure (reference pattern)
- [x] Designed DRAFT folder structure (clear, self-documenting)
- [x] Identified integration points (API router, INTAKE, database)
- [x] Created visual README for developer onboarding
- [ ] **User approval to proceed** ← AWAITING

---

**Ready to implement?** Type "proceed" to start Phase 2.

