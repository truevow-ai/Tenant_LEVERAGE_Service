# DRAFT Service Integration - Tenant App Implementation Guide

**Date:** December 8, 2025  
**For:** Tenant App Development Agent  
**Status:** Ready for Implementation  
**Estimated Time:** 3-4 days

---

## 🎯 **MISSION**

Integrate TrueVow DRAFT™ email attachment validation into the Tenant App customer portal. The SaaS Admin team has built the backend API and validation engine. Your job is to create the customer-facing UI in the Tenant App.

---

## 📦 **WHAT YOU'RE RECEIVING**

### **From DRAFT Service Backend:**
- ✅ Email validation API endpoints (already deployed)
- ✅ Client-side validation engine (JavaScript)
- ✅ Analytics API (for validation history)

### **API Endpoints Available:**
```
POST   /api/v1/email/validation-context       # Get encrypted validation rules
POST   /api/v1/email/validation-log           # Log validation metadata
GET    /api/v1/email/validation-history       # Get validation history
GET    /api/v1/email/validation-stats         # Get statistics
```

### **Files to Reuse:**
```
client/javascript/validation_engine.js         # Core validation engine (copy this)
```

---

## 🏗️ **WHAT YOU NEED TO BUILD**

### **Phase 1: Python DRAFT API Client** (Day 1)

**Location:** `app/services/draft/`

**Create these files:**

#### **File 1: `app/services/draft/__init__.py`**
```python
"""
TrueVow DRAFT™ Service Integration
API client for validation rules, templates, and email attachment validation
"""

from .client import DraftServiceClient

__all__ = ['DraftServiceClient']
```

#### **File 2: `app/services/draft/client.py`**
```python
"""
DRAFT Service API Client
Handles communication with TrueVow DRAFT service
"""

import os
import httpx
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib


class DraftServiceClient:
    """
    Python client for TrueVow DRAFT™ Service
    
    Usage:
        client = DraftServiceClient(
            base_url=os.getenv('DRAFT_API_URL'),
            api_key=os.getenv('DRAFT_API_KEY')
        )
        
        # Get validation rules
        rules = await client.get_validation_context(
            practice_area='personal_injury',
            document_type='demand_letter',
            jurisdiction_state='AZ'
        )
        
        # Log validation (metadata only)
        await client.log_email_validation(
            tenant_id=tenant_id,
            practice_area='personal_injury',
            validation_result={...}
        )
    """
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            },
            timeout=30.0
        )
    
    async def get_validation_context(
        self,
        practice_area: str,
        specialization: Optional[str] = None,
        document_type: str = 'demand_letter',
        jurisdiction_state: str = 'AZ',
        jurisdiction_county: Optional[str] = None,
        tenant_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get encrypted validation rules for client-side validation
        
        Returns:
            {
                'rules': [...],  # Encrypted validation rules
                'context': {...},
                'encryption': {...}
            }
        """
        response = await self.client.post(
            f'{self.base_url}/api/v1/email/validation-context',
            json={
                'practice_area': practice_area,
                'specialization': specialization,
                'document_type': document_type,
                'jurisdiction_state': jurisdiction_state,
                'jurisdiction_county': jurisdiction_county,
                'tenant_id': tenant_id
            }
        )
        response.raise_for_status()
        return response.json()
    
    async def log_email_validation(
        self,
        tenant_id: str,
        user_id: Optional[str],
        practice_area: str,
        document_type: str,
        jurisdiction_state: str,
        validation_passed: bool,
        validation_result: Dict[str, Any],
        email_metadata: Dict[str, Any],
        client_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Log email attachment validation metadata (NO CONTENT)
        
        Args:
            validation_result: {
                'errors': ['error1', 'error2'],
                'warnings': ['warning1'],
                'rules_checked': 25,
                'rules_passed': 22,
                'rules_failed': 3,
                'duration_ms': 450
            }
            
            email_metadata: {
                'sender': 'client@lawfirm.com',
                'date': '2025-12-08T10:00:00Z',
                'subject': 'RE: Demand Letter'  # Will be hashed
            }
        """
        response = await self.client.post(
            f'{self.base_url}/api/v1/email/validation-log',
            json={
                'tenant_id': tenant_id,
                'user_id': user_id,
                'practice_area': practice_area,
                'document_type': document_type,
                'jurisdiction_state': jurisdiction_state,
                'validation_passed': validation_passed,
                'validation_result': validation_result,
                'email_metadata': email_metadata,
                'client_info': client_info or {
                    'client_type': 'tenant_app',
                    'client_version': '1.0.0'
                }
            }
        )
        response.raise_for_status()
        return response.json()
    
    async def get_validation_history(
        self,
        tenant_id: str,
        limit: int = 50,
        offset: int = 0,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Get email validation history (metadata only)"""
        params = {
            'tenant_id': tenant_id,
            'limit': limit,
            'offset': offset
        }
        if filters:
            params.update(filters)
        
        response = await self.client.get(
            f'{self.base_url}/api/v1/email/validation-history',
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    async def get_validation_stats(
        self,
        tenant_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get validation statistics"""
        params = {'tenant_id': tenant_id}
        if start_date:
            params['start_date'] = start_date
        if end_date:
            params['end_date'] = end_date
        
        response = await self.client.get(
            f'{self.base_url}/api/v1/email/validation-stats',
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()
```

---

### **Phase 2: Web UI Components** (Days 2-3)

**Location:** `web/draft/`

**Create this structure:**
```
web/draft/
├── index.html                 # DRAFT module dashboard
├── email-validator.html       # Email attachment validator
├── validation-history.html    # Validation history
├── download-tools.html        # Download client tools
├── rules-viewer.html          # View validation rules
├── css/
│   └── draft.css              # Shared styles
└── js/
    ├── draft-client.js        # API client (JavaScript)
    ├── validation-engine.js   # Core validation engine (COPY FROM DRAFT SERVICE)
    └── email-validator.js     # Email validation logic
```

#### **File 1: `web/draft/index.html`**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DRAFT™ - Document Validation | TrueVow</title>
    <link rel="stylesheet" href="/static/css/main.css">
    <link rel="stylesheet" href="css/draft.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>TrueVow DRAFT™</h1>
            <p>Client-Side Document Validation & Compliance</p>
        </header>

        <div class="dashboard-grid">
            <!-- Email Validation Card -->
            <div class="card">
                <h2>📧 Email Attachment Validation</h2>
                <p>Validate documents received via email (Gmail/Outlook)</p>
                <a href="email-validator.html" class="btn btn-primary">Validate Email Attachments</a>
            </div>

            <!-- Validation History Card -->
            <div class="card">
                <h2>📊 Validation History</h2>
                <p>View past validation results and analytics</p>
                <a href="validation-history.html" class="btn btn-secondary">View History</a>
            </div>

            <!-- Download Tools Card -->
            <div class="card">
                <h2>⬇️ Download Validation Tools</h2>
                <p>Browser extension, desktop app, Word add-in</p>
                <a href="download-tools.html" class="btn btn-secondary">Download Tools</a>
            </div>

            <!-- Rules Viewer Card -->
            <div class="card">
                <h2>📋 Validation Rules</h2>
                <p>View active validation rules (read-only)</p>
                <a href="rules-viewer.html" class="btn btn-secondary">View Rules</a>
            </div>
        </div>
    </div>
</body>
</html>
```

#### **File 2: `web/draft/js/draft-client.js`**
```javascript
/**
 * DRAFT Service API Client (JavaScript)
 * Communicates with DRAFT backend API
 */

class DraftServiceClient {
    constructor(baseUrl, apiKey) {
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.apiKey = apiKey;
    }

    async getValidationContext(context) {
        const response = await fetch(`${this.baseUrl}/api/v1/email/validation-context`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.apiKey}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(context)
        });

        if (!response.ok) {
            throw new Error(`DRAFT API error: ${await response.text()}`);
        }

        return await response.json();
    }

    async logEmailValidation(data) {
        const response = await fetch(`${this.baseUrl}/api/v1/email/validation-log`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${this.apiKey}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error(`DRAFT API error: ${await response.text()}`);
        }

        return await response.json();
    }

    async getValidationHistory(params) {
        const queryString = new URLSearchParams(params).toString();
        const response = await fetch(
            `${this.baseUrl}/api/v1/email/validation-history?${queryString}`,
            {
                headers: {
                    'Authorization': `Bearer ${this.apiKey}`
                }
            }
        );

        if (!response.ok) {
            throw new Error(`DRAFT API error: ${await response.text()}`);
        }

        return await response.json();
    }

    async getValidationStats(params) {
        const queryString = new URLSearchParams(params).toString();
        const response = await fetch(
            `${this.baseUrl}/api/v1/email/validation-stats?${queryString}`,
            {
                headers: {
                    'Authorization': `Bearer ${this.apiKey}`
                }
            }
        );

        if (!response.ok) {
            throw new Error(`DRAFT API error: ${await response.text()}`);
        }

        return await response.json();
    }
}
```

#### **File 3: `web/draft/email-validator.html`**
*(Full implementation - copy from SaaS Admin EmailAttachmentValidator component and convert to vanilla HTML/JS)*

#### **File 4: `web/draft/validation-history.html`**
*(Full implementation - copy from SaaS Admin email-validations page and convert to vanilla HTML/JS)*

---

### **Phase 3: Integration with Tenant App** (Day 3)

#### **1. Add Environment Variables**

**File: `.env` or `config/env.example`**
```bash
# DRAFT Service Configuration
DRAFT_API_URL=https://draft.truevow.law
DRAFT_API_KEY=your_tenant_api_key_here
```

#### **2. Add Navigation Link**

**Update main navigation to include DRAFT module:**
```html
<nav>
    <a href="/intake">Intake</a>
    <a href="/draft">DRAFT</a>  <!-- NEW -->
    <a href="/settings">Settings</a>
</nav>
```

#### **3. Add Route Handler**

**File: `app/main.py` (or wherever routes are defined)**
```python
from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(prefix="/draft", tags=["draft"])

@router.get("/")
async def draft_dashboard():
    """DRAFT module dashboard"""
    return FileResponse("web/draft/index.html")

@router.get("/email-validator")
async def email_validator():
    """Email attachment validator"""
    return FileResponse("web/draft/email-validator.html")

@router.get("/validation-history")
async def validation_history():
    """Validation history"""
    return FileResponse("web/draft/validation-history.html")

# Include in main app
app.include_router(router)
```

---

### **Phase 4: Testing** (Day 4)

#### **Test Checklist:**
- [ ] Python client connects to DRAFT API
- [ ] Validation rules sync successfully
- [ ] Email attachment validation works
- [ ] Validation results display correctly
- [ ] Validation history loads
- [ ] Statistics dashboard works
- [ ] Navigation works
- [ ] Mobile responsive
- [ ] Zero-knowledge verified (no content sent to server)

---

## 🔐 **CRITICAL: Zero-Knowledge Architecture**

**NEVER send document content to server!**

**Client-Side Only:**
- ✅ Download attachment to browser memory
- ✅ Sync validation rules (encrypted)
- ✅ Run validation in JavaScript
- ✅ Display results locally

**Server-Side (Metadata Only):**
- ✅ Practice area, document type
- ✅ Validation result (passed/failed)
- ✅ Error counts, warning counts
- ✅ Hashed email subject (SHA-256)

**NEVER Log:**
- ❌ Document content
- ❌ Attachment file data
- ❌ Email body
- ❌ Client names
- ❌ Any PII/PHI

---

## 📚 **REFERENCE FILES**

**Files to copy from DRAFT service:**
1. `client/javascript/validation_engine.js` → Copy to `web/draft/js/`

**Files to reference from SaaS Admin** (convert to vanilla JS):
1. `components/draft/EmailAttachmentValidator.tsx`
2. `app/(dashboard)/draft/email-validations/page.tsx`

---

## 🚀 **DEPLOYMENT**

After implementation:

1. **Test locally:**
   ```bash
   # Start Tenant App
   cd 2025-TrueVow-Tenant-Application
   python app/main.py
   
   # Navigate to http://localhost:8000/draft
   ```

2. **Verify zero-knowledge:**
   - Open browser dev tools
   - Validate an attachment
   - Verify no document content in network requests

3. **Deploy to production:**
   - Update environment variables
   - Deploy Tenant App
   - Test with real tenant

---

## 📞 **SUPPORT**

**Questions?**
- Check: `DRAFT_SERVICE_ARCHITECTURE_COMPLETE.md`
- Check: `EMAIL_ATTACHMENT_VALIDATION_IMPLEMENTATION_SUMMARY.md`
- API Documentation: `2025-TrueVow-Draft-Service/README.md`

**API Issues?**
- Contact: DRAFT Service team
- API Health: `https://draft.truevow.law/api/v1/email/health`

---

## ✅ **SUCCESS CRITERIA**

**You're done when:**
- [ ] Attorneys can validate email attachments from Tenant App
- [ ] Validation history displays correctly
- [ ] Statistics dashboard shows tenant-specific data
- [ ] Zero-knowledge architecture verified
- [ ] Tests passing
- [ ] Documentation updated

---

**Estimated Time:** 3-4 days  
**Priority:** High  
**Dependencies:** DRAFT Service API (already deployed)  

**Good luck!** 🚀

