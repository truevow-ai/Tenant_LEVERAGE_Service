# DRAFT Service - Testing Instructions for Another Agent

**⚠️ OUTDATED - USE CORRECTED VERSION**

**This file contains OUTDATED testing instructions** that assume server-side document validation endpoints. The actual DRAFT service implements **client-side validation (zero-knowledge architecture)**.

**Please use the corrected version instead:**
- **`DRAFT_TESTING_INSTRUCTIONS_CORRECTED.md`** - Updated instructions matching actual implementation

**Validation Status:**
- ✅ Validation completed: January 6, 2026
- ✅ All tests passed: 21/21 (100%)
- ✅ Service verified: PRODUCTION READY
- 📄 See: `VALIDATION_RESULTS_REPORT.md` for complete results
- 📄 See: `VALIDATION_COMPLETE.md` for summary

---

**Original Instructions (OUTDATED):**

**Date:** January 6, 2026  
**Service:** TrueVow DRAFT™ Service  
**Status:** ⚠️ **OUTDATED - Assumes server-side validation**  
**Purpose:** ~~Comprehensive testing instructions for independent validation~~ (Use corrected version)

---

## 🎯 TESTING OBJECTIVE

Validate that the DRAFT service is **production-ready** by testing:
1. ✅ All API endpoints are functional
2. ✅ Document parsing works (PDF, DOCX)
3. ✅ Validation engine correctly identifies compliance issues
4. ✅ Database operations work correctly
5. ✅ Integration with Tenant App works
6. ✅ Error handling is robust
7. ✅ Security and authentication work
8. ✅ All edge cases are handled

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

# Install document parsing libraries (if not in requirements.txt)
pip install PyPDF2==3.0.1
pip install python-docx==1.1.0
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

**Apply migrations (if needed):**
```powershell
# Check if migrations are needed
alembic current

# Apply migrations
alembic upgrade head
```

---

## 🧪 TEST SUITE 1: API ENDPOINTS

### Test 1.1: Health Check

**Endpoint:** `GET /health`

**Command:**
```powershell
# Start DRAFT service first
cd C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service
python -m uvicorn app.main:app --port 8003

# In another terminal, test health endpoint
curl http://localhost:8003/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "draft",
  "version": "2.0.0"
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Response contains "healthy"
- Service name is "draft"

---

### Test 1.2: Get Validation Rules

**Endpoint:** `GET /api/v1/validation/rules`

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/validation/rules?tenant_id=test-tenant-123&document_type=demand_letter&jurisdiction=arizona" \
  -H "Authorization: Bearer YOUR_API_KEY"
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
      "rule_config": {...}
    }
  ],
  "total": 1
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- Returns array of rules
- Rules are filtered by tenant_id, document_type, jurisdiction

---

### Test 1.3: Validate Document

**Endpoint:** `POST /api/v1/validation/validate`

**Test Document (Missing SOL section):**
```text
Smith & Associates Law Firm
123 Main Street
Phoenix, AZ 85001
State Bar No. 012345

January 15, 2025

State Farm Insurance Company
Attn: Claims Adjuster Jane Doe

RE: Demand Letter - John Smith v. ABC Company

Dear Ms. Doe,

This letter serves as a formal demand for settlement of our client John Smith's 
personal injury claim arising from the accident that occurred on June 1, 2024.

Medical Expenses: $15,000
Lost Wages: $5,000
Pain and Suffering: $80,000

Total Demand: $100,000

This demand must be accepted within 30 days.

Sincerely,
Attorney Robert Johnson
State Bar No. 012345
```

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "document_text": "Smith & Associates Law Firm\n123 Main Street\nPhoenix, AZ 85001\n...",
    "practice_area": "personal_injury"
  }'
```

**Expected Response:**
```json
{
  "validation_passed": false,
  "errors_count": 1,
  "warnings_count": 0,
  "info_count": 0,
  "total_rules_checked": 4,
  "validation_duration_ms": 42,
  "errors": [
    {
      "rule_id": "az-sol-required",
      "rule_name": "Arizona Statute of Limitations Section Required",
      "message": "Arizona demand letters must include Statute of Limitations section citing A.R.S. § 12-542",
      "severity": "error",
      "details": {
        "found": false,
        "section_name": "Statute of Limitations"
      }
    }
  ],
  "warnings": [],
  "info": []
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- `validation_passed` is `false` (document missing SOL section)
- At least 1 error detected
- Error message is clear and actionable
- `validation_duration_ms` is reasonable (< 1000ms)

---

### Test 1.4: Validate Document with Correct Content

**Test Document (With SOL section):**
```text
Smith & Associates Law Firm
123 Main Street
Phoenix, AZ 85001
State Bar No. 012345

January 15, 2025

State Farm Insurance Company
Attn: Claims Adjuster Jane Doe

RE: Demand Letter - John Smith v. ABC Company

Dear Ms. Doe,

This letter serves as a formal demand for settlement of our client John Smith's 
personal injury claim arising from the accident that occurred on June 1, 2024.

STATUTE OF LIMITATIONS

Pursuant to A.R.S. § 12-542, the statute of limitations for personal injury claims 
in Arizona is two (2) years from the date of the incident. This demand is being 
made within the applicable limitations period.

Medical Expenses: $15,000
Lost Wages: $5,000
Pain and Suffering: $80,000

Total Demand: $100,000

This demand must be accepted within 30 days.

Sincerely,
Attorney Robert Johnson
State Bar No. 012345
```

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "document_text": "Smith & Associates Law Firm\n...STATUTE OF LIMITATIONS\nPursuant to A.R.S. § 12-542...",
    "practice_area": "personal_injury"
  }'
```

**Expected Response:**
```json
{
  "validation_passed": true,
  "errors_count": 0,
  "warnings_count": 0,
  "info_count": 0,
  "total_rules_checked": 4,
  "validation_duration_ms": 38,
  "errors": [],
  "warnings": [],
  "info": []
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- `validation_passed` is `true`
- No errors detected
- Validation completes quickly (< 100ms)

---

### Test 1.5: Validate PDF Document

**Endpoint:** `POST /api/v1/validation/validate-file`

**Prerequisites:**
- Create a test PDF file: `test_demand_letter.pdf`

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate-file" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "tenant_id=test-tenant-123" \
  -F "document_type=demand_letter" \
  -F "jurisdiction=arizona" \
  -F "practice_area=personal_injury" \
  -F "file=@test_demand_letter.pdf"
```

**Expected Response:**
```json
{
  "validation_passed": false,
  "errors_count": 1,
  "warnings_count": 0,
  "parse_success": true,
  "document_metadata": {
    "page_count": 2,
    "word_count": 456,
    "file_type": "application/pdf"
  },
  "errors": [...]
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- PDF is parsed successfully (`parse_success: true`)
- Document metadata is extracted
- Validation rules are applied

---

### Test 1.6: Validate DOCX Document

**Endpoint:** `POST /api/v1/validation/validate-file`

**Prerequisites:**
- Create a test DOCX file: `test_demand_letter.docx`

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate-file" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "tenant_id=test-tenant-123" \
  -F "document_type=demand_letter" \
  -F "jurisdiction=arizona" \
  -F "practice_area=personal_injury" \
  -F "file=@test_demand_letter.docx"
```

**Expected Response:**
```json
{
  "validation_passed": false,
  "errors_count": 1,
  "warnings_count": 0,
  "parse_success": true,
  "document_metadata": {
    "paragraph_count": 12,
    "word_count": 456,
    "has_header": true,
    "file_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
  },
  "errors": [...]
}
```

**✅ PASS CRITERIA:**
- Status code: 200
- DOCX is parsed successfully
- Document metadata is extracted (paragraphs, header detection)
- Validation rules are applied

---

## 🧪 TEST SUITE 2: VALIDATION ENGINE

### Test 2.1: Rule Hierarchy (5-Tier Validation)

**Test:** Verify that validation follows the 5-tier hierarchy:
1. Format validation
2. Content validation
3. Compliance validation
4. Quality validation
5. Custom validation

**Command:**
```python
# Create test file: test_rule_hierarchy.py
from app.services.draft.validation import validate_document

# Test document with various issues
document = """
DEMAND LETTER
[Missing header, missing SOL, missing client name, poor formatting]
"""

rules = [
    # Format rule
    {"id": "format-1", "rule_type": "format_check", "severity": "error", ...},
    # Content rule
    {"id": "content-1", "rule_type": "content_check", "severity": "error", ...},
    # Compliance rule
    {"id": "compliance-1", "rule_type": "compliance_check", "severity": "error", ...},
    # Quality rule
    {"id": "quality-1", "rule_type": "quality_check", "severity": "warning", ...},
    # Custom rule
    {"id": "custom-1", "rule_type": "custom_check", "severity": "info", ...}
]

result = validate_document(document, rules)

# Verify hierarchy is respected
assert result["errors"][0]["rule_type"] == "format_check"  # Format first
assert result["errors"][1]["rule_type"] == "content_check"  # Content second
# etc.
```

**✅ PASS CRITERIA:**
- Rules are checked in correct order (Format → Content → Compliance → Quality → Custom)
- Errors are prioritized correctly
- Validation stops at appropriate tier if critical error found

---

### Test 2.2: Severity Levels

**Test:** Verify that severity levels (error, warning, info) are correctly handled

**Command:**
```python
# Test severity levels
document = "Sample document text..."

rules = [
    {"id": "error-rule", "severity": "error", ...},
    {"id": "warning-rule", "severity": "warning", ...},
    {"id": "info-rule", "severity": "info", ...}
]

result = validate_document(document, rules)

# Verify severity classification
assert len(result["errors"]) > 0  # Errors in errors array
assert len(result["warnings"]) > 0  # Warnings in warnings array
assert len(result["info"]) > 0  # Info in info array
assert result["errors_count"] == len(result["errors"])
assert result["warnings_count"] == len(result["warnings"])
assert result["info_count"] == len(result["info"])
```

**✅ PASS CRITERIA:**
- Errors are in `errors` array
- Warnings are in `warnings` array
- Info messages are in `info` array
- Counts match array lengths
- `validation_passed` is `false` if any errors exist

---

### Test 2.3: Rule Matching

**Test:** Verify that rules correctly match document content

**Test Cases:**
1. **Required field present** → No error
2. **Required field missing** → Error
3. **Pattern match found** → No error
4. **Pattern match not found** → Error
5. **Section exists** → No error
6. **Section missing** → Error

**✅ PASS CRITERIA:**
- Rules correctly identify presence/absence of required elements
- Pattern matching works correctly
- Section detection works correctly
- False positives are minimized

---

## 🧪 TEST SUITE 3: DATABASE OPERATIONS

### Test 3.1: Rule Storage and Retrieval

**Test:** Verify rules can be stored and retrieved from database

**Command:**
```python
# Test rule CRUD operations
from app.services.draft.db.rules import create_rule, get_rules_for_tenant

# Create a rule
rule = await create_rule(
    tenant_id="test-tenant-123",
    rule_name="Test Rule",
    rule_type="content_check",
    severity="error",
    rule_config={"check_type": "section_exists", "section_name": "Test Section"}
)

# Retrieve rules
rules = await get_rules_for_tenant(
    tenant_id="test-tenant-123",
    document_type="demand_letter",
    jurisdiction="arizona"
)

# Verify rule is in results
assert any(r["id"] == rule["id"] for r in rules)
```

**✅ PASS CRITERIA:**
- Rules can be created
- Rules can be retrieved
- Rules are filtered by tenant_id, document_type, jurisdiction
- Rule configuration is preserved

---

### Test 3.2: Validation History Logging

**Test:** Verify validation results are logged to database

**Command:**
```python
# Run a validation
result = await validate_document(...)

# Check validation_history table
from app.services.draft.db.analytics import get_validation_history

history = await get_validation_history(
    tenant_id="test-tenant-123",
    limit=10
)

# Verify latest validation is logged
assert history[0]["validation_passed"] == result["validation_passed"]
assert history[0]["errors_count"] == result["errors_count"]
```

**✅ PASS CRITERIA:**
- Validation results are logged to `draft.validation_history` table
- All validation metadata is stored
- History can be retrieved
- Tenant isolation is enforced

---

## 🧪 TEST SUITE 4: ERROR HANDLING

### Test 4.1: Invalid API Key

**Command:**
```powershell
curl -X GET "http://localhost:8003/api/v1/validation/rules" \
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

### Test 4.2: Missing Required Fields

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "document_text": "Sample text"
    // Missing tenant_id, document_type, jurisdiction
  }'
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
- All required fields are validated

---

### Test 4.3: Invalid Document Format

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate-file" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "tenant_id=test-tenant-123" \
  -F "file=@invalid_file.txt"  # Not PDF or DOCX
```

**Expected Response:**
```json
{
  "error": "Unsupported File Type",
  "message": "File must be PDF or DOCX"
}
```

**✅ PASS CRITERIA:**
- Status code: 400
- Error message is clear
- Only PDF and DOCX are accepted

---

### Test 4.4: Database Connection Failure

**Test:** Verify graceful handling when database is unavailable

**Command:**
```python
# Temporarily break database connection
# Then run validation

result = await validate_document(...)

# Should return error, not crash
assert "error" in result or result["validation_passed"] == False
```

**✅ PASS CRITERIA:**
- Service doesn't crash
- Error is returned gracefully
- Error message is user-friendly

---

## 🧪 TEST SUITE 5: INTEGRATION TESTS

### Test 5.1: Tenant App Integration

**Test:** Verify DRAFT service can be called from Tenant App

**Prerequisites:**
- Tenant App is running
- DRAFT service is running
- API key is configured in Tenant App

**Command:**
```python
# From Tenant App
from app.services.draft.client import DraftClient

client = DraftClient(api_key="YOUR_API_KEY", base_url="http://localhost:8003")

result = await client.validate_document(
    tenant_id="test-tenant-123",
    document_type="demand_letter",
    jurisdiction="arizona",
    document_text="Sample demand letter..."
)

assert "validation_passed" in result
```

**✅ PASS CRITERIA:**
- Tenant App can call DRAFT service
- Authentication works
- Response format is correct
- Errors are handled gracefully

---

### Test 5.2: SaaS Admin Integration

**Test:** Verify SaaS Admin can manage rule templates

**Prerequisites:**
- SaaS Admin is running
- DRAFT service is running
- Admin API key is configured

**Command:**
```powershell
# From SaaS Admin
curl -X GET "http://localhost:8003/api/v1/templates" \
  -H "Authorization: Bearer ADMIN_API_KEY"
```

**Expected Response:**
```json
{
  "templates": [
    {
      "id": "template-123",
      "template_name": "Arizona Demand Letter Template",
      "jurisdiction": "arizona",
      "document_type": "demand_letter"
    }
  ]
}
```

**✅ PASS CRITERIA:**
- SaaS Admin can retrieve templates
- Templates are properly formatted
- Admin authentication works

---

## 🧪 TEST SUITE 6: EDGE CASES

### Test 6.1: Empty Document

**Command:**
```powershell
curl -X POST "http://localhost:8003/api/v1/validation/validate" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "test-tenant-123",
    "document_type": "demand_letter",
    "jurisdiction": "arizona",
    "document_text": ""
  }'
```

**Expected Response:**
```json
{
  "validation_passed": false,
  "errors": [
    {
      "message": "Document is empty"
    }
  ]
}
```

**✅ PASS CRITERIA:**
- Empty document is detected
- Appropriate error is returned
- Service doesn't crash

---

### Test 6.2: Very Large Document

**Test:** Verify service handles large documents (10MB+)

**Command:**
```python
# Create large document (10MB of text)
large_document = "A" * (10 * 1024 * 1024)

result = await validate_document(
    tenant_id="test-tenant-123",
    document_type="demand_letter",
    jurisdiction="arizona",
    document_text=large_document
)

# Should complete without timeout
assert "validation_passed" in result
```

**✅ PASS CRITERIA:**
- Large documents are processed
- No timeout errors
- Performance is acceptable (< 5 seconds for 10MB)

---

### Test 6.3: Special Characters and Unicode

**Test:** Verify service handles special characters and Unicode

**Command:**
```python
document = """
Demand Letter with Special Characters:
• Bullet points
© Copyright symbol
€ Euro symbol
中文 Chinese characters
العربية Arabic text
"""

result = await validate_document(...)

assert "validation_passed" in result
```

**✅ PASS CRITERIA:**
- Special characters are handled
- Unicode is preserved
- No encoding errors

---

## 📊 TEST RESULTS REPORTING

### Test Results Template

After completing all tests, create a report with:

```markdown
# DRAFT Service Test Results

**Date:** [Date]
**Tester:** [Agent Name]
**Service Version:** 2.0.0

## Test Summary
- Total Tests: [Number]
- Passed: [Number]
- Failed: [Number]
- Pass Rate: [Percentage]

## Test Suite Results

### API Endpoints
- [ ] Health Check: PASS/FAIL
- [ ] Get Rules: PASS/FAIL
- [ ] Validate Document: PASS/FAIL
- [ ] Validate PDF: PASS/FAIL
- [ ] Validate DOCX: PASS/FAIL

### Validation Engine
- [ ] Rule Hierarchy: PASS/FAIL
- [ ] Severity Levels: PASS/FAIL
- [ ] Rule Matching: PASS/FAIL

### Database Operations
- [ ] Rule Storage: PASS/FAIL
- [ ] Validation History: PASS/FAIL

### Error Handling
- [ ] Invalid API Key: PASS/FAIL
- [ ] Missing Fields: PASS/FAIL
- [ ] Invalid Format: PASS/FAIL
- [ ] Database Failure: PASS/FAIL

### Integration
- [ ] Tenant App: PASS/FAIL
- [ ] SaaS Admin: PASS/FAIL

### Edge Cases
- [ ] Empty Document: PASS/FAIL
- [ ] Large Document: PASS/FAIL
- [ ] Special Characters: PASS/FAIL

## Issues Found
[List any issues found]

## Recommendations
[Any recommendations for improvements]

## Final Verdict
✅ PRODUCTION READY / ❌ NOT PRODUCTION READY

[Reasoning]
```

---

## ✅ SUCCESS CRITERIA

The DRAFT service is **PRODUCTION READY** if:

1. ✅ All API endpoints return correct responses
2. ✅ Document parsing works for PDF and DOCX
3. ✅ Validation engine correctly identifies compliance issues
4. ✅ Database operations work correctly
5. ✅ Error handling is robust (no crashes)
6. ✅ Security and authentication work
7. ✅ Integration with Tenant App works
8. ✅ Edge cases are handled gracefully
9. ✅ Performance is acceptable (< 1s for typical document)
10. ✅ All tests pass with 90%+ pass rate

---

## 🐛 TROUBLESHOOTING

### Issue: Service won't start
- Check Python version: `python --version` (should be 3.9+)
- Check dependencies: `pip list`
- Check database connection
- Check port 8003 is available

### Issue: Database connection fails
- Verify DATABASE_URL is correct
- Check database is running
- Verify credentials
- Check network connectivity

### Issue: Validation always passes
- Check rules are loaded from database
- Verify rule severity is "error" (not "info")
- Check document text is being parsed correctly
- Verify rule configuration is correct

### Issue: PDF/DOCX parsing fails
- Install PyPDF2: `pip install PyPDF2==3.0.1`
- Install python-docx: `pip install python-docx==1.1.0`
- Verify file is valid PDF/DOCX
- Check file size (not corrupted)

---

## 📞 SUPPORT

If you encounter issues during testing:

1. Check the logs: `logs/draft_service.log`
2. Review documentation: `docs/`
3. Check test files: `tests/`
4. Review implementation: `app/services/draft/`

---

**Document Created By:** DRAFT Service Agent  
**Date:** January 6, 2026  
**Status:** ✅ **READY FOR INDEPENDENT VALIDATION**

