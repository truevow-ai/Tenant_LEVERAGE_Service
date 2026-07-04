# DRAFT Service - Corrected Testing Instructions

**Date:** January 6, 2026  
**Service:** TrueVow DRAFT™ Service  
**Status:** ✅ Implementation Complete - Ready for Validation Testing  
**Architecture:** **CLIENT-SIDE VALIDATION (Zero-Knowledge)**  
**Purpose:** Comprehensive testing instructions matching the actual implementation

---

## ⚠️ CRITICAL ARCHITECTURE NOTE

**The DRAFT service implements CLIENT-SIDE VALIDATION (zero-knowledge architecture):**

- ✅ **Rules are synced to client devices** (encrypted)
- ✅ **Validation happens client-side** (on attorney's device)
- ✅ **Documents are NEVER uploaded** to the server
- ✅ **Only validation metadata is logged** (no document content)

**This is NOT a server-side validation service.** The service provides:
1. Validation rules sync (for client-side validation)
2. Analytics and history logging (metadata only)
3. Rule management (SaaS Admin and Tenant App)

---

## 📋 PREREQUISITES

### 1. Environment Setup

**Repository Location:**
```
C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service
```

**Required Software:**
- Python 3.9+
- PostgreSQL database (or Supabase connection)
- pip package manager

**Required Environment Variables:**
```bash
# Database connection
DATABASE_URL=postgresql://user:password@host:port/database
# Or Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key

# DRAFT Service configuration
DRAFT_SERVICE_PORT=8003
DRAFT_SERVICE_API_KEY=your-api-key-here
```

### 2. Install Dependencies

```powershell
cd C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service

# Install all dependencies
pip install -r requirements.txt
```

### 3. Database Setup

**Verify database connection:**
```python
# Test database connection
python -c "
from app.core.database import get_db
import asyncio

async def test_db():
    async for db in get_db():
        result = await db.execute('SELECT 1')
        print('✅ Database connection successful!')
        break

asyncio.run(test_db())
"
```

---

## 🧪 TEST SUITE 1: API ENDPOINTS (ACTUAL IMPLEMENTATION)

### Test 1.1: Health Check ✅

**Endpoint:** `GET /health`

**Command:**
```powershell
# Start DRAFT service
cd C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service
python -m uvicorn app.main:app --port 8003

# In another terminal, test health endpoint
curl http://localhost:8003/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "TrueVow DRAFT Service",
  "version": "1.0.0",
  "database": "connected",
  "zero_knowledge_compliant": true
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Response contains "healthy"
- `zero_knowledge_compliant: true`

---

### Test 1.2: Validation Rules Sync ✅

**Endpoint:** `POST /api/v1/validation-rules/sync`

**Purpose:** Sync validation rules to client device (for client-side validation)

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation-rules/sync" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "practice_area": "personal_injury"
  }'
```

**Expected Response:**
```json
{
  "rules": [
    {
      "id": "rule-123",
      "rule_name": "Arizona Statute of Limitations Required",
      "rule_type": "content_check",
      "severity": "error",
      "rule_config": {
        "check_type": "section_exists",
        "section_name": "Statute of Limitations",
        "keywords": ["A.R.S. § 12-542", "statute of limitations"]
      }
    }
  ],
  "total": 1,
  "encrypted": true,
  "sync_timestamp": "2026-01-06T12:00:00Z"
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns array of rules
- Rules are filtered by tenant_id, document_type, jurisdiction
- Rules are encrypted for client-side use

---

### Test 1.3: Email Validation Context ✅

**Endpoint:** `POST /api/v1/email/validation-context`

**Purpose:** Get validation rules for email attachment validation (client-side)

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/email/validation-context" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "email_provider": "gmail"
  }'
```

**Expected Response:**
```json
{
  "validation_rules": [...],
  "validation_engine_config": {
    "client_side": true,
    "zero_knowledge": true
  },
  "instructions": "Download attachment to browser memory and validate locally"
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns validation rules
- Config indicates client-side validation
- Instructions are clear

---

### Test 1.4: Email Validation Log ✅

**Endpoint:** `POST /api/v1/email/validation-log`

**Purpose:** Log validation metadata (NO document content)

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/email/validation-log" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "validation_passed": false,
    "errors_count": 1,
    "warnings_count": 0,
    "missing_fields": ["statute_of_limitations"],
    "email_message_id": "msg_12345",
    "attachment_filename": "demand_letter.pdf",
    "attachment_size_bytes": 45678
  }'
```

**Expected Response:**
```json
{
  "log_id": "log-123",
  "status": "logged",
  "message": "Validation metadata logged successfully"
}
```

**✅ PASS CRITERIA:**
- Status code: 200 or 201
- Metadata is logged
- NO document content in request/response
- Only validation results are logged

---

### Test 1.5: Email Validation History ✅

**Endpoint:** `GET /api/v1/email/validation-history`

**Purpose:** Get validation history (metadata only)

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/email/validation-history?tenant_id=test-tenant-123&limit=10" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**Expected Response:**
```json
{
  "history": [
    {
      "log_id": "log-123",
      "document_type": "demand_letter",
      "jurisdiction": "arizona",
      "validation_passed": false,
      "errors_count": 1,
      "timestamp": "2026-01-06T12:00:00Z"
    }
  ],
  "total": 1
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns validation history
- NO document content in response
- Only metadata is returned

---

### Test 1.6: Email Validation Stats ✅

**Endpoint:** `GET /api/v1/email/validation-stats`

**Purpose:** Get validation statistics

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/email/validation-stats?tenant_id=test-tenant-123" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**Expected Response:**
```json
{
  "total_validations": 100,
  "passed": 75,
  "failed": 25,
  "pass_rate": 0.75,
  "by_document_type": {
    "demand_letter": 50,
    "complaint": 30,
    "motion": 20
  }
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns statistics
- NO document content in response

---

## 🧪 TEST SUITE 2: RULE MANAGEMENT

### Test 2.1: Get Tenant Rules ✅

**Endpoint:** `GET /api/v1/tenant/{tenant_id}/rules`

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/tenant/test-tenant-123/rules?document_type=demand_letter&jurisdiction=arizona" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**Expected Response:**
```json
{
  "rules": [...],
  "total": 5
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns tenant-specific rules
- Rules are filtered correctly

---

### Test 2.2: Create Tenant Rule ✅

**Endpoint:** `POST /api/v1/tenant/{tenant_id}/rules`

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/tenant/test-tenant-123/rules" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "rule_name": "Custom Rule",
    "rule_type": "content_check",
    "severity": "error",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "rule_config": {
      "check_type": "section_exists",
      "section_name": "Custom Section"
    }
  }'
```

**Expected Response:**
```json
{
  "rule_id": "rule-456",
  "status": "created",
  "message": "Rule created successfully"
}
```

**✅ PASS CRITERIA:**
- Status code: 201
- Rule is created
- Rule ID is returned

---

### Test 2.3: Update Tenant Rule ✅

**Endpoint:** `PATCH /api/v1/tenant/{tenant_id}/rules/{rule_id}`

**Command:**
```powershell
curl -X PATCH "http://localhost:8003/api/v1/tenant/test-tenant-123/rules/rule-456" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "rule_name": "Updated Custom Rule",
    "severity": "warning"
  }'
```

**Expected Response:**
```json
{
  "rule_id": "rule-456",
  "status": "updated",
  "message": "Rule updated successfully"
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Rule is updated
- Changes are persisted

---

## 🧪 TEST SUITE 3: ADMIN ENDPOINTS

### Test 3.1: Get Admin Rule Templates ✅

**Endpoint:** `GET /api/v1/admin/rule-templates`

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/admin/rule-templates?jurisdiction=arizona" \
  -H "Authorization: Bearer ADMIN_API_KEY"
```

**Expected Response:**
```json
{
  "templates": [...],
  "total": 10
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns rule templates
- Admin authentication works

---

### Test 3.2: Create Admin Rule Template ✅

**Endpoint:** `POST /api/v1/admin/rule-templates`

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/admin/rule-templates" \
  -H "Authorization: Bearer ADMIN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "template_name": "Arizona Demand Letter Template",
    "jurisdiction": "arizona",
    "document_type": "demand_letter",
    "rules": [...]
  }'
```

**Expected Response:**
```json
{
  "template_id": "template-789",
  "status": "created"
}
```

**✅ PASS CRITERIA:**
- Status code: 201
- Template is created
- Admin authentication works

---

## 🧪 TEST SUITE 4: ANALYTICS

### Test 4.1: Get Validation Analytics ✅

**Endpoint:** `GET /api/v1/admin/analytics`

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/admin/analytics?tenant_id=test-tenant-123&from_date=2026-01-01&to_date=2026-01-31" \
  -H "Authorization: Bearer ADMIN_API_KEY"
```

**Expected Response:**
```json
{
  "total_validations": 1000,
  "pass_rate": 0.75,
  "by_document_type": {...},
  "by_jurisdiction": {...},
  "by_severity": {...}
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns analytics
- NO document content in response
- Only metadata/statistics

---

## 🧪 TEST SUITE 5: ERROR HANDLING

### Test 5.1: Invalid API Key ✅

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/validation-rules/sync" \
  -H "Authorization: Bearer INVALID_KEY"
```

**Expected Response:**
```json
{
  "error": "Unauthorized",
  "message": "Invalid API key"
}
```

**✅ PASS CRITERIA:**
- Status code: 401
- Error message is clear
- No sensitive information leaked

---

### Test 5.2: Missing Required Fields ✅

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation-rules/sync" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Response:**
```json
{
  "error": "Validation Error",
  "message": "Missing required field: tenant_id"
}
```

**✅ PASS CRITERIA:**
- Status code: 400
- Error message identifies missing field

---

### Test 5.3: Database Connection Failure ✅

**Test:** Verify graceful handling when database is unavailable

**Command:**
```python
# Temporarily break database connection
# Then run any endpoint

# Should return error, not crash
```

**✅ PASS CRITERIA:**
- Service doesn't crash
- Error is returned gracefully
- Error message is user-friendly

---

## 🧪 TEST SUITE 6: ZERO-KNOWLEDGE VERIFICATION

### Test 6.1: Verify No Document Content in Logs ✅

**Test:** Verify that validation logs NEVER contain document content

**Command:**
```powershell
# Log a validation
curl -X POST "http://localhost:8003/api/v1/email/validation-log" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "validation_passed": false,
    "errors_count": 1
  }'

# Retrieve the log
curl -X GET "http://localhost:8003/api/v1/email/validation-history?tenant_id=test-tenant-123" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**✅ PASS CRITERIA:**
- Log does NOT contain document text
- Log does NOT contain document content
- Log does NOT contain client data
- Only metadata is logged (validation status, error counts, field names)

---

### Test 6.2: Verify Rules Sync Encryption ✅

**Test:** Verify that rules are encrypted when synced to client

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation-rules/sync" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona"
  }'
```

**✅ PASS CRITERIA:**
- Response indicates encryption (`"encrypted": true`)
- Rules are not in plain text
- Encryption key is separate from rules

---

## 📊 TEST RESULTS REPORTING

### Test Results Template

After completing all tests, create a report:

```markdown
# DRAFT Service Test Results (Corrected)

**Date:** [Date]
**Tester:** [Agent Name]
**Service Version:** 1.0.0
**Architecture:** Client-Side Validation (Zero-Knowledge)

## Test Summary
- Total Tests: [Number]
- Passed: [Number]
- Failed: [Number]
- Pass Rate: [Percentage]

## Test Suite Results

### API Endpoints (Actual Implementation)
- [ ] Health Check: PASS/FAIL
- [ ] Validation Rules Sync: PASS/FAIL
- [ ] Email Validation Context: PASS/FAIL
- [ ] Email Validation Log: PASS/FAIL
- [ ] Email Validation History: PASS/FAIL
- [ ] Email Validation Stats: PASS/FAIL

### Rule Management
- [ ] Get Tenant Rules: PASS/FAIL
- [ ] Create Tenant Rule: PASS/FAIL
- [ ] Update Tenant Rule: PASS/FAIL

### Admin Endpoints
- [ ] Get Admin Rule Templates: PASS/FAIL
- [ ] Create Admin Rule Template: PASS/FAIL

### Analytics
- [ ] Get Validation Analytics: PASS/FAIL

### Error Handling
- [ ] Invalid API Key: PASS/FAIL
- [ ] Missing Fields: PASS/FAIL
- [ ] Database Failure: PASS/FAIL

### Zero-Knowledge Verification
- [ ] No Document Content in Logs: PASS/FAIL
- [ ] Rules Sync Encryption: PASS/FAIL

## Zero-Knowledge Compliance
- [ ] Documents are NEVER uploaded
- [ ] Validation happens client-side
- [ ] Only metadata is logged
- [ ] Rules are encrypted when synced

## Issues Found
[List any issues found]

## Final Verdict
✅ PRODUCTION READY / ❌ NOT PRODUCTION READY

[Reasoning]
```

---

## ✅ SUCCESS CRITERIA

The DRAFT service is **PRODUCTION READY** if:

1. ✅ All API endpoints return correct responses
2. ✅ Rules sync works correctly
3. ✅ Email validation endpoints work
4. ✅ Analytics and history logging work
5. ✅ Error handling is robust (no crashes)
6. ✅ Security and authentication work
7. ✅ Zero-knowledge architecture is maintained
8. ✅ NO document content is ever logged
9. ✅ Rules are encrypted when synced
10. ✅ All tests pass with 90%+ pass rate

---

## 🎯 ARCHITECTURE SUMMARY

**DRAFT Service Architecture:**
- ✅ **Client-Side Validation** (zero-knowledge)
- ✅ **Rules Sync** (encrypted, to client devices)
- ✅ **Analytics Logging** (metadata only, no document content)
- ✅ **Rule Management** (SaaS Admin and Tenant App)

**What the Service Does:**
1. Syncs validation rules to client devices (encrypted)
2. Provides validation context for client-side validation
3. Logs validation metadata (no document content)
4. Manages rules (create, update, delete)

**What the Service Does NOT Do:**
1. ❌ Server-side document validation
2. ❌ Document parsing (server-side)
3. ❌ Document upload
4. ❌ Document content storage

---

**Document Created By:** DRAFT Service Agent  
**Date:** January 6, 2026  
**Status:** ✅ **CORRECTED - MATCHES ACTUAL IMPLEMENTATION**

