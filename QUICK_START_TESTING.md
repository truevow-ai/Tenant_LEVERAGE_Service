# DRAFT Service - Quick Start Testing Guide

**Status:** ✅ Implementation Complete - Ready for Testing  
**Date:** December 14, 2025

---

## 🚀 **STEP 1: INSTALL DEPENDENCIES**

```powershell
cd C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Tenant-Application

# Install document parsing libraries
pip install PyPDF2==3.0.1
pip install python-docx==1.1.0
```

**Expected Output:**
```
Successfully installed PyPDF2-3.0.1
Successfully installed python-docx-1.1.0
```

---

## 🌱 **STEP 2: SEED TEMPLATES**

**Option A: CLI (All States)**
```powershell
cd app\services\draft
python -m app.services.draft.templates.seed_templates
```

**Option B: CLI (Single State)**
```powershell
python -m app.services.draft.templates.seed_templates arizona
```

**Option C: Python Script**
```python
import asyncio
from app.services.draft.templates.seed_templates import seed_templates_for_tenant

asyncio.run(seed_templates_for_tenant())
```

**Expected Output:**
```
🌱 Seeding state-specific templates...

✅ Templates seeded successfully:
   • Arizona: 3 templates
   • California: 3 templates
   • Texas: 3 templates
   • Federal: 4 templates

🔍 Verifying templates...

✅ Verification complete:
   • Arizona: 3 templates in database
   • California: 3 templates in database
   • Texas: 3 templates in database
   • Federal: 4 templates in database
```

---

## 📄 **STEP 3: TEST DOCUMENT PARSING**

**Create test file:** `test_document_parser.py`

```python
"""Test document parser"""
import asyncio
from app.services.draft.validation import parse_document

# Test PDF parsing
def test_pdf_parser():
    with open("test_demand_letter.pdf", "rb") as f:
        content = f.read()
    
    result = parse_document(content, "application/pdf")
    
    if result["parse_success"]:
        print("✅ PDF parsing successful!")
        print(f"   Pages: {result['metadata']['page_count']}")
        print(f"   Words: {result['metadata']['word_count']}")
        print(f"   Text preview: {result['text'][:200]}...")
    else:
        print(f"❌ PDF parsing failed: {result['error']}")

# Test DOCX parsing
def test_docx_parser():
    with open("test_demand_letter.docx", "rb") as f:
        content = f.read()
    
    result = parse_document(content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    
    if result["parse_success"]:
        print("✅ DOCX parsing successful!")
        print(f"   Paragraphs: {result['metadata']['paragraph_count']}")
        print(f"   Words: {result['metadata']['word_count']}")
        print(f"   Has header: {result['metadata']['has_header']}")
        print(f"   Text preview: {result['text'][:200]}...")
    else:
        print(f"❌ DOCX parsing failed: {result['error']}")

if __name__ == "__main__":
    print("Testing Document Parser...\n")
    test_pdf_parser()
    print("\n" + "="*50 + "\n")
    test_docx_parser()
```

**Run:**
```powershell
python test_document_parser.py
```

**Expected Output:**
```
Testing Document Parser...

✅ PDF parsing successful!
   Pages: 2
   Words: 456
   Text preview: Smith & Associates Law Firm
123 Main Street
Phoenix, AZ 85001...

==================================================

✅ DOCX parsing successful!
   Paragraphs: 12
   Words: 456
   Has header: True
   Text preview: Smith & Associates Law Firm
123 Main Street...
```

---

## ✅ **STEP 4: TEST VALIDATION ENGINE**

**Create test file:** `test_validation_engine.py`

```python
"""Test validation engine"""
from app.services.draft.validation import validate_document

# Sample document (missing SOL section)
document_text = """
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
"""

# Sample rules (Arizona Demand Letter)
rules = [
    {
        "id": "az-sol-required",
        "rule_name": "Arizona Statute of Limitations Section Required",
        "rule_type": "content_check",
        "severity": "error",
        "rule_config": {
            "check_type": "section_exists",
            "section_name": "Statute of Limitations",
            "required": True,
            "keywords": ["A.R.S. § 12-542", "statute of limitations", "two years", "2 years"],
            "error_message": "Arizona demand letters must include Statute of Limitations section citing A.R.S. § 12-542"
        }
    },
    {
        "id": "demand-amount-required",
        "rule_name": "Total Demand Amount Required",
        "rule_type": "required_field",
        "severity": "error",
        "rule_config": {
            "field_name": "Total Demand Amount",
            "pattern": r"\$[0-9,]+(\.\d{2})?",
            "required": True,
            "error_message": "Demand letter must state a specific dollar amount"
        }
    },
    {
        "id": "client-name-required",
        "rule_name": "Client Full Name Required",
        "rule_type": "required_field",
        "severity": "error",
        "rule_config": {
            "field_name": "Client Name",
            "pattern": r"[A-Z][a-z]+ [A-Z][a-z]+",
            "required": True,
            "error_message": "Demand letter must include client's full name"
        }
    },
    {
        "id": "medical-expenses-section",
        "rule_name": "Medical Expenses Itemization",
        "rule_type": "content_check",
        "severity": "warning",
        "rule_config": {
            "check_type": "section_exists",
            "section_name": "Medical Expenses",
            "required": True,
            "keywords": ["medical expenses", "medical bills", "treatment costs"],
            "error_message": "Arizona demand letters should itemize medical expenses"
        }
    }
]

# Run validation
result = validate_document(document_text, rules)

# Print results
print("="*60)
print("VALIDATION RESULTS")
print("="*60)
print(f"\n✅ Validation Passed: {result['validation_passed']}")
print(f"⏱️  Duration: {result['validation_duration_ms']}ms")
print(f"📊 Rules Checked: {result['total_rules_checked']}")
print(f"\n🔴 Errors: {result['errors_count']}")
print(f"🟡 Warnings: {result['warnings_count']}")
print(f"🔵 Info: {result['info_count']}")

if result["errors"]:
    print("\n❌ ERRORS:")
    for error in result["errors"]:
        print(f"   • {error['rule_name']}")
        print(f"     {error['message']}")
        print(f"     Details: {error['details']}\n")

if result["warnings"]:
    print("⚠️  WARNINGS:")
    for warning in result["warnings"]:
        print(f"   • {warning['rule_name']}")
        print(f"     {warning['message']}\n")

print("="*60)
```

**Run:**
```powershell
python test_validation_engine.py
```

**Expected Output:**
```
============================================================
VALIDATION RESULTS
============================================================

✅ Validation Passed: False
⏱️  Duration: 42ms
📊 Rules Checked: 4

🔴 Errors: 1
🟡 Warnings: 0
🔵 Info: 0

❌ ERRORS:
   • Arizona Statute of Limitations Section Required
     Arizona demand letters must include Statute of Limitations section citing A.R.S. § 12-542
     Details: {'found': False, 'section_name': 'Statute of Limitations', 'keywords': ['A.R.S. § 12-542', 'statute of limitations', 'two years', '2 years']}

============================================================
```

---

## 🧪 **STEP 5: TEST INTAKE INTEGRATION**

**Create test file:** `test_intake_validation.py`

```python
"""Test INTAKE integration"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.draft.integrations import validate_intake_document
from app.services.draft.db.connection import get_draft_db_session

async def test_intake_validation():
    async with get_draft_db_session() as db:
        result = await validate_intake_document(
            db=db,
            document_type="demand_letter",
            document_content="Sample demand letter text...",
            tenant_id="test-tenant-123",
            user_id=None  # Optional
        )
        
        print("✅ INTAKE Validation Complete!")
        print(f"   Validation Passed: {result['validation_passed']}")
        print(f"   Errors: {result['errors_count']}")
        print(f"   Warnings: {result['warnings_count']}")
        print(f"   Duration: {result['validation_duration_ms']}ms")

if __name__ == "__main__":
    asyncio.run(test_intake_validation())
```

**Run:**
```powershell
python test_intake_validation.py
```

---

## 📧 **STEP 6: TEST EMAIL ATTACHMENT VALIDATION**

**Create test file:** `test_email_validation.py`

```python
"""Test email attachment validation"""
import asyncio
from app.services.draft.integrations import validate_email_attachment
from app.services.draft.db.connection import get_draft_db_session

async def test_email_attachment():
    # Load test PDF
    with open("test_demand_letter.pdf", "rb") as f:
        content = f.read()
    
    async with get_draft_db_session() as db:
        result = await validate_email_attachment(
            db=db,
            document_type="demand_letter",
            attachment_content=content,
            attachment_filename="demand_letter.pdf",
            attachment_mime_type="application/pdf",
            tenant_id="test-tenant-123",
            email_message_id="msg_12345",
            user_id=None  # Optional
        )
        
        print("✅ Email Attachment Validation Complete!")
        print(f"   Validation Passed: {result['validation_passed']}")
        print(f"   Errors: {result['errors_count']}")
        print(f"   Warnings: {result['warnings_count']}")
        print(f"   Duration: {result['validation_duration_ms']}ms")
        print(f"   File Size: {result['attachment_size_bytes']} bytes")

if __name__ == "__main__":
    asyncio.run(test_email_attachment())
```

**Run:**
```powershell
python test_email_validation.py
```

---

## ✅ **SUCCESS CRITERIA**

After running all tests, you should see:

1. ✅ Python dependencies installed
2. ✅ 13 templates seeded (AZ: 3, CA: 3, TX: 3, Federal: 4)
3. ✅ PDF parsing working
4. ✅ DOCX parsing working
5. ✅ Validation engine detecting errors
6. ✅ INTAKE validation working
7. ✅ Email attachment validation working

---

## 🐛 **TROUBLESHOOTING**

### **Issue: PyPDF2 ImportError**
```powershell
pip install --upgrade PyPDF2==3.0.1
```

### **Issue: python-docx ImportError**
```powershell
pip install --upgrade python-docx==1.1.0
```

### **Issue: Template seeding fails**
- Check database connection in `app/services/draft/db/connection.py`
- Verify `draft` schema exists in tenant database
- Check templates directory path

### **Issue: Validation always passes**
- Verify rules are loaded from database
- Check rule severity (`error`, `warning`, `info`)
- Ensure document text is being parsed correctly

---

## 📊 **MANUAL TESTING CHECKLIST**

- [ ] Install PyPDF2 and python-docx
- [ ] Seed all state templates
- [ ] Test PDF parsing
- [ ] Test DOCX parsing
- [ ] Test validation engine
- [ ] Test INTAKE validation
- [ ] Test email attachment validation
- [ ] Verify analytics logging (check `draft.validation_history` table)
- [ ] Verify feature flags work (enable/disable server-side)
- [ ] Test with real demand letter (should catch missing SOL)

---

**All tests passing?** 🎉 **Ready for Phase 4 (full test suite)!**

