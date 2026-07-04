# DRAFT Module - Visual Folder Structure

**Where DRAFT Will Live in Tenant App**

---

## 📂 **CURRENT TENANT APP STRUCTURE**

```
C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Tenant-Application\

app/
├── api/
│   └── v1/
│       └── router.py              ← Will import DRAFT endpoints here
│
├── services/                      ← All services live here
│   ├── intake/                    ✅ Existing (well-organized)
│   │   ├── __init__.py
│   │   ├── service.py
│   │   ├── README.md
│   │   ├── booking/
│   │   ├── fsm/
│   │   ├── nlp/
│   │   ├── components/
│   │   └── [many subdirectories]
│   │
│   ├── draft/                     ⭐ NEW - Will create here
│   │   └── [see detailed structure below]
│   │
│   ├── compliance/                ✅ Existing
│   ├── monitoring/                ✅ Existing
│   ├── analytics/                 ✅ Existing
│   ├── billing/                   ✅ Existing
│   └── [other services]
│
└── [other directories]

database/
├── schemas/
│   └── draft_per_tenant.sql       ✅ Already created (Phase 1)
│
└── seeds/
    └── state_templates/           ✅ Already created (Phase 1)
        ├── arizona_templates.json
        ├── california_templates.json
        ├── texas_templates.json
        └── federal_templates.json
```

---

## ⭐ **NEW: DRAFT SERVICE STRUCTURE**

```
app/services/draft/                           🎯 DRAFT Compliance Validator
│
├── 📄 __init__.py                            Module entry point
├── 📄 service.py                             Main DraftService class
├── 📘 README.md                              "DRAFT - Zero-Knowledge Validator"
│
├── 📊 validation/                            Core Validation Engine
│   ├── __init__.py
│   ├── engine.py                             Validation logic (client-side algorithm)
│   ├── rule_evaluator.py                    Evaluate rules against documents
│   ├── result_formatter.py                  Format validation results
│   └── zero_knowledge.py                    Zero-knowledge processing
│
├── 📋 rules/                                 Rule Management
│   ├── __init__.py
│   ├── rule_manager.py                      CRUD operations for rules
│   ├── rule_set_manager.py                  Manage rule sets (collections)
│   ├── rule_types.py                        Rule type definitions
│   └── encryption.py                        Encrypt rules for client sync
│
├── 📚 templates/                             Template Library
│   ├── __init__.py
│   ├── template_manager.py                  Browse, apply state templates
│   ├── template_importer.py                 Import new templates
│   └── state_templates.py                   State-specific logic
│
├── 📈 analytics/                             Validation Analytics
│   ├── __init__.py
│   ├── analytics_service.py                 Track validation events
│   ├── statistics.py                        Calculate statistics
│   └── reports.py                           Generate reports
│
├── 🔄 sync/                                  Client Tool Sync
│   ├── __init__.py
│   ├── sync_service.py                      Sync rules to client tools
│   ├── encryption_handler.py                Handle encrypted sync
│   └── version_manager.py                   Track client versions
│
├── 🌐 api/                                   FastAPI Endpoints
│   ├── __init__.py
│   ├── rules.py                             /api/v1/draft/rules
│   ├── validation.py                        /api/v1/draft/validation
│   ├── templates.py                         /api/v1/draft/templates
│   ├── sync.py                              /api/v1/draft/sync
│   └── analytics.py                         /api/v1/draft/analytics
│
├── 🗄️ models/                                SQLAlchemy Models
│   ├── __init__.py
│   ├── validation_rule.py                   ValidationRule model
│   ├── template_library.py                  TemplateLibrary model
│   ├── validation_history.py                ValidationHistory model
│   └── rule_set.py                          RuleSet model
│
├── 📝 schemas/                               Pydantic Request/Response
│   ├── __init__.py
│   ├── rule_schemas.py
│   ├── validation_schemas.py
│   ├── template_schemas.py
│   └── analytics_schemas.py
│
├── 💾 db/                                    Database Utilities
│   ├── __init__.py
│   ├── connection.py                        Per-tenant DB connection
│   └── queries.py                           Common queries
│
├── 🔗 integrations/                          Integration Points
│   ├── __init__.py
│   ├── intake_integration.py                Validate INTAKE documents
│   └── email_integration.py                 Email attachment validation
│
├── 🧪 tests/                                 Tests
│   ├── __init__.py
│   ├── test_validation_engine.py
│   ├── test_rule_manager.py
│   ├── test_template_manager.py
│   └── test_api_endpoints.py
│
└── 📦 assets/                                Static Assets
    ├── rule_type_definitions.json
    └── validation_error_messages.json
```

---

## 🎨 **VISUAL COMPARISON: INTAKE vs DRAFT**

### **INTAKE (Existing - Reference Pattern):**
```
app/services/intake/
├── service.py                Main INTAKE service
├── README.md                 Documentation
├── booking/                  Submodule
├── fsm/                      Finite state machine
├── nlp/                      Natural language processing
├── components/               Core components
└── [many subdirectories]
```

### **DRAFT (New - Similar Pattern):**
```
app/services/draft/
├── service.py                Main DRAFT service
├── README.md                 Documentation
├── validation/               Validation engine
├── rules/                    Rule management
├── templates/                Template library
├── analytics/                Analytics tracking
└── api/                      API endpoints
```

**Pattern:** ✅ Consistent, self-documenting, familiar to developers

---

## 🔌 **HOW DRAFT CONNECTS TO TENANT APP**

### **1. API Router (Main Entry Point)**

**File:** `app/api/v1/router.py`

```python
from fastapi import APIRouter

# Existing imports
from app.services.intake.api import intake_router
from app.services.monitoring.api import monitoring_router

# NEW: DRAFT imports
from app.services.draft.api import (
    rules as draft_rules,
    validation as draft_validation,
    templates as draft_templates,
    sync as draft_sync,
    analytics as draft_analytics
)

api_router = APIRouter()

# Existing routes
api_router.include_router(intake_router, prefix="/intake", tags=["INTAKE"])
api_router.include_router(monitoring_router, prefix="/monitoring", tags=["Monitoring"])

# NEW: DRAFT routes
api_router.include_router(draft_rules.router, prefix="/draft/rules", tags=["DRAFT Rules"])
api_router.include_router(draft_validation.router, prefix="/draft/validation", tags=["DRAFT Validation"])
api_router.include_router(draft_templates.router, prefix="/draft/templates", tags=["DRAFT Templates"])
api_router.include_router(draft_sync.router, prefix="/draft/sync", tags=["DRAFT Sync"])
api_router.include_router(draft_analytics.router, prefix="/draft/analytics", tags=["DRAFT Analytics"])
```

---

### **2. INTAKE Integration (Cross-Service)**

**File:** `app/services/intake/validation/draft_integration.py` (NEW)

```python
from app.services.draft.validation.engine import ValidationEngine
from app.services.draft.analytics.analytics_service import AnalyticsService

async def validate_intake_document(document_type: str, document_content: str):
    """
    Validate documents uploaded during INTAKE process
    Uses DRAFT validation engine
    """
    # Get validation rules for this document type
    engine = ValidationEngine()
    result = await engine.validate(document_type, document_content)
    
    # Log validation metadata (no content)
    analytics = AnalyticsService()
    await analytics.log_validation(
        document_type=document_type,
        source_type="intake_upload",
        validation_passed=result.passed,
        errors=result.errors,
        warnings=result.warnings
    )
    
    return result
```

---

### **3. Database Connection (Per-Tenant)**

**File:** `app/services/draft/db/connection.py`

```python
from app.core.database import get_tenant_db
from sqlalchemy.ext.asyncio import AsyncSession

async def get_draft_db() -> AsyncSession:
    """
    Get per-tenant database connection for DRAFT
    Routes to correct tenant database based on request context
    """
    return await get_tenant_db()
```

**How It Works:**
```
Request: https://smithlaw.truevow.law/api/v1/draft/rules
          ↓
Middleware extracts: tenant_id = "smithlaw"
          ↓
Database router: Connects to database "draft_smithlaw"
          ↓
DRAFT service: Queries draft.validation_rules table
          ↓
Response: Rules for Smith Law Firm only
```

---

## 📊 **DATA FLOW DIAGRAM**

### **Client Tool → Tenant App → Database**

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT TOOLS                              │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │  Browser   │  │  Desktop   │  │    Word    │           │
│  │ Extension  │  │    App     │  │   Add-In   │           │
│  └────────────┘  └────────────┘  └────────────┘           │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTPS
                       │ GET /api/v1/draft/sync/rules
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              TENANT APP (FastAPI Backend)                    │
│  ┌──────────────────────────────────────────────┐           │
│  │  app/services/draft/                         │           │
│  │    ├── api/sync.py (endpoint)                │           │
│  │    ├── sync/sync_service.py (logic)          │           │
│  │    ├── rules/rule_manager.py (fetch rules)   │           │
│  │    └── db/connection.py (DB connection)      │           │
│  └──────────────────────────────────────────────┘           │
└──────────────────────┬──────────────────────────────────────┘
                       │ SQL Query
                       │ SELECT * FROM draft.validation_rules
                       ▼
┌─────────────────────────────────────────────────────────────┐
│          PER-TENANT DATABASE (PostgreSQL)                    │
│  Database: draft_smithlaw                                    │
│  ┌──────────────────────────────────────────────┐           │
│  │  draft.validation_rules                      │           │
│  │  draft.template_library                      │           │
│  │  draft.validation_history                    │           │
│  │  draft.rule_sets                             │           │
│  └──────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 **WHY THIS STRUCTURE?**

### **1. Visual Clarity for Developers:**
- Folder opens to clear structure
- README.md explains purpose immediately
- Subdirectories are self-documenting (`validation/`, `rules/`, `templates/`)

### **2. Consistent with INTAKE Pattern:**
- Same organizational approach as existing `intake/` service
- Developers familiar with INTAKE will understand DRAFT immediately

### **3. Separation of Concerns:**
- **`validation/`** → Core engine logic
- **`rules/`** → Rule management (CRUD)
- **`templates/`** → Template library (state-specific)
- **`analytics/`** → Tracking and reporting
- **`sync/`** → Client tool synchronization
- **`api/`** → API endpoint definitions

### **4. Easy Navigation:**
- "I need to add a new rule type" → `rules/rule_types.py`
- "I need to modify validation logic" → `validation/engine.py`
- "I need to add an API endpoint" → `api/rules.py`

---

## ✅ **READY TO IMPLEMENT**

**Phase 2 will create:**
1. ✅ Folder structure (as shown above)
2. ✅ Core service classes
3. ✅ API endpoints
4. ✅ Database models
5. ✅ Integration with INTAKE
6. ✅ Tests

**Estimated Time:** 2-3 days

---

**Your approval:** Type "continue" or "proceed" to start Phase 2 implementation.

