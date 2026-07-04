# DRAFT Service - Integration Execution Guide

**Date:** January 9, 2026  
**Purpose:** Step-by-step guide to execute the integration  
**Status:** ✅ Ready to Execute

---

## 🚀 Quick Start

### Option 1: Automated Integration (Recommended)

Run the integration scripts:

```powershell
# From DRAFT service directory
cd C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service

# Run complete integration
.\scripts\integrate-all.ps1

# Or run individually:
.\scripts\integrate-tenant-app.ps1
.\scripts\integrate-saas-admin.ps1
```

### Option 2: Manual Integration

Follow the manual steps below.

---

## 📋 Integration Steps

### Step 1: Tenant App Integration

#### 1.1 Copy Customer Portal UI

```powershell
# From DRAFT service directory
$source = "C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service\web\draft"
$dest = "C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Tenant-Application\web\draft"

# Create directory if needed
New-Item -ItemType Directory -Path $dest -Force

# Copy all files
Copy-Item -Path "$source\*" -Destination $dest -Recurse -Force
```

#### 1.2 Configure API Endpoints

Edit `2025-TrueVow-Tenant-Application/web/draft/draft-client.js`:

```javascript
// Update these values
const draftClient = new DraftClient({
    apiUrl: 'https://draft.truevow.law', // Or your DRAFT service URL
    apiKey: getTenantApiKey() // From Tenant App auth system
});
```

#### 1.3 Add Routing

**If Tenant App uses FastAPI (Python):**

Add to `app/api/v1/router.py`:
```python
from fastapi.responses import FileResponse

@router.get("/draft")
async def draft_portal():
    return FileResponse("web/draft/index.html")
```

**If Tenant App uses Next.js:**

Create `app/tenant-portal/draft/page.tsx`:
```typescript
'use client'
import { useEffect } from 'react'

export default function DraftPage() {
  return (
    <iframe 
      src="/web/draft/index.html" 
      style={{ width: '100%', height: '100vh', border: 'none' }}
    />
  )
}
```

#### 1.4 Test Integration

1. Start Tenant App
2. Navigate to `/draft`
3. Test document upload
4. Test validation
5. Test history viewer
6. Test rules viewer

---

### Step 2: SaaS Admin Integration

#### 2.1 Copy Compliance Reports UI

```powershell
# From DRAFT service directory
$source = "C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-Draft-Service\web\saas-admin\compliance-reports-page.tsx"
$dest = "C:\Users\yasha\OneDrive\Documents\TrueVow\Cursor\2025-TrueVow-SaaS-Administration\app\(dashboard)\draft\compliance\page.tsx"

# Create directory if needed
New-Item -ItemType Directory -Path (Split-Path $dest) -Force -Recurse

# Copy file
Copy-Item -Path $source -Destination $dest -Force
```

#### 2.2 Verify UI Component Dependencies

Ensure these components exist in SaaS Admin:
- `@/components/ui/card`
- `@/components/ui/button`
- `@/components/ui/badge`
- `@/components/ui/progress`

If missing, install shadcn/ui components:
```bash
npx shadcn-ui@latest add card button badge progress
```

#### 2.3 Configure API Endpoints

The UI expects these endpoints:
- `POST /api/admin/draft/compliance/reports` - Generate report
- `GET /api/admin/draft/compliance/reports` - List reports
- `GET /api/admin/draft/compliance/reports/{id}` - Get report
- `GET /api/admin/draft/compliance/reports/{id}/export` - Export report

**These endpoints are already implemented in DRAFT service!**

Ensure SaaS Admin can reach DRAFT service:
- Update API Gateway configuration
- Add DRAFT service URL to environment variables
- Configure authentication

#### 2.4 Test Integration

1. Start SaaS Admin
2. Navigate to `/draft/compliance`
3. Test report generation
4. Test report export
5. Test report history

---

## ✅ Verification Checklist

### Tenant App Integration
- [ ] Customer Portal UI files copied
- [ ] API endpoints configured
- [ ] Routing added
- [ ] Authentication integrated
- [ ] Document validation works
- [ ] History viewer works
- [ ] Rules viewer works
- [ ] Download tools page works

### SaaS Admin Integration
- [ ] Compliance Reports UI copied
- [ ] UI component dependencies verified
- [ ] API endpoints accessible
- [ ] Report generation works
- [ ] Report export works
- [ ] Report history works

### DRAFT Service
- [ ] Service running
- [ ] API endpoints accessible
- [ ] Database connected
- [ ] Authentication working
- [ ] CORS configured

---

## 🔧 Troubleshooting

### CORS Errors
**Problem:** Browser blocks API requests

**Solution:**
Update DRAFT service CORS configuration in `app/main.py`:
```python
CORS_ORIGINS = [
    "https://tenant-app.truevow.law",
    "https://saas-admin.truevow.law",
    "http://localhost:8000",  # For development
]
```

### API Key Issues
**Problem:** 401 Unauthorized errors

**Solution:**
1. Verify API key is correctly passed
2. Check Tenant App auth integration
3. Verify tenant_id is included in requests

### File Upload Issues
**Problem:** File upload fails

**Solution:**
1. Check file size limits
2. Verify content-type headers
3. Check DRAFT service file upload endpoint

### Missing UI Components
**Problem:** React components not found

**Solution:**
Install missing shadcn/ui components:
```bash
npx shadcn-ui@latest add [component-name]
```

---

## 📝 Post-Integration Tasks

1. **Update Environment Variables**
   - Add DRAFT_API_URL to Tenant App
   - Add DRAFT_API_URL to SaaS Admin
   - Configure API keys

2. **Update Documentation**
   - Update Tenant App README
   - Update SaaS Admin README
   - Document new routes

3. **Testing**
   - Test all features end-to-end
   - Test error handling
   - Test edge cases

4. **Deployment**
   - Deploy DRAFT service
   - Deploy Tenant App updates
   - Deploy SaaS Admin updates

---

## 🎯 Success Criteria

Integration is successful when:
- ✅ Customer Portal accessible in Tenant App
- ✅ Compliance Reports accessible in SaaS Admin
- ✅ All API endpoints working
- ✅ No CORS errors
- ✅ Authentication working
- ✅ All features functional

---

## 📞 Support

For issues:
1. Check integration guides in `docs/`
2. Review API documentation
3. Check error logs
4. Verify configuration

---

**Last Updated:** January 9, 2026  
**Status:** ✅ Ready for Execution
