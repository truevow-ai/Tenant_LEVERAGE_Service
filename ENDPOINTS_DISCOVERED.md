# DRAFT Service - All Endpoints Discovered

**Date:** January 6, 2026  
**Search Status:** ✅ Complete

---

## 📋 Summary

This document lists **ALL endpoints discovered** during the comprehensive search of the DRAFT service codebase.

**Total Endpoints Found:** 30+

---

## ✅ Core Endpoints

### Health & Root

1. **GET `/health`**
   - Location: `app/main.py`
   - Purpose: Service health check
   - Returns: Health status, database connection, version

2. **GET `/`**
   - Location: `app/main.py`
   - Purpose: Root endpoint
   - Returns: Service information

3. **GET `/api/v1/health`**
   - Location: `app/api/v1/router.py`
   - Purpose: API health check

---

## 🔐 Validation Rules Endpoints

### Validation Rules Sync (Client-Side Architecture)

4. **POST `/api/v1/validation-rules/sync`**
   - Location: `app/api/v1/endpoints/validation_rules.py`
   - Purpose: Sync validation rules to client devices (encrypted)
   - Architecture: Zero-knowledge (client-side validation)
   - Returns: Encrypted validation rules

5. **GET `/api/v1/validation-rules/{rule_id}`**
   - Location: `app/api/v1/endpoints/validation_rules.py`
   - Purpose: Get specific validation rule by ID

6. **POST `/api/v1/validation-rules/check-updates`**
   - Location: `app/api/v1/endpoints/validation_rules.py`
   - Purpose: Check for rule updates since client version

7. **GET `/api/v1/validation-rules/health`**
   - Location: `app/api/v1/endpoints/validation_rules.py`
   - Purpose: Health check for validation rules service

---

## 📧 Email Validation Endpoints

### Email Attachment Validation (Client-Side Architecture)

8. **POST `/api/v1/email/validation-context`**
   - Location: `app/api/v1/endpoints/email_validation.py`
   - Purpose: Get validation rules for email attachment validation
   - Architecture: Zero-knowledge (client-side validation)
   - Returns: Encrypted validation rules and context

9. **POST `/api/v1/email/validation-log`**
   - Location: `app/api/v1/endpoints/email_validation.py`
   - Purpose: Log email attachment validation metadata (NO CONTENT)
   - Privacy: Only logs validation results, not document content

10. **GET `/api/v1/email/validation-history`**
    - Location: `app/api/v1/endpoints/email_validation.py`
    - Purpose: Get email attachment validation history
    - Returns: List of validation history entries (metadata only)

11. **GET `/api/v1/email/validation-stats`**
    - Location: `app/api/v1/endpoints/email_validation.py`
    - Purpose: Get email attachment validation statistics
    - Returns: Aggregated statistics (pass rate, duration, etc.)

12. **GET `/api/v1/email/health`**
    - Location: `app/api/v1/endpoints/email_validation.py`
    - Purpose: Health check for email validation service

---

## 👥 Tenant Endpoints

### Tenant Rules Management

13. **GET `/api/v1/tenant/rules`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: List tenant-specific validation rules
    - Filters: document_type, practice_area, status

14. **GET `/api/v1/tenant/rules/{id}`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: Get specific tenant rule by ID

15. **POST `/api/v1/tenant/rules`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: Create tenant-specific validation rule

16. **PUT `/api/v1/tenant/rules/{id}`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: Update tenant-specific validation rule

17. **DELETE `/api/v1/tenant/rules/{id}`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: Archive tenant-specific validation rule

18. **GET `/api/v1/tenant/rules/by-document-type`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: List rules organized by document type

19. **GET `/api/v1/tenant/rules/health`**
    - Location: `app/api/v1/endpoints/tenant_rules.py`
    - Purpose: Health check for tenant rules service

### Tenant DRAFT Statistics

20. **GET `/api/v1/tenant/{tenant_id}/stats`**
    - Location: `app/api/v1/endpoints/tenant_draft.py`
    - Purpose: Get DRAFT statistics for tenant

21. **GET `/api/v1/tenant/{tenant_id}/documents`**
    - Location: `app/api/v1/endpoints/tenant_draft.py`
    - Purpose: List documents processed by DRAFT for tenant

22. **GET `/api/v1/tenant/{tenant_id}/documents/{document_id}`**
    - Location: `app/api/v1/endpoints/tenant_draft.py`
    - Purpose: Get detailed validation results for specific document

23. **GET `/api/v1/tenant/{tenant_id}/analytics`**
    - Location: `app/api/v1/endpoints/tenant_draft.py`
    - Purpose: Get analytics for tenant

---

## 🔧 Admin Endpoints

### Admin - Validation Rules Management

24. **POST `/api/v1/admin/validation-rules`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Create validation rule (SaaS Admin only)

25. **GET `/api/v1/admin/validation-rules`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: List all validation rules (SaaS Admin only)

26. **PUT `/api/v1/admin/validation-rules/{rule_id}`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Update validation rule (SaaS Admin only)

27. **DELETE `/api/v1/admin/validation-rules/{rule_id}`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Archive validation rule (SaaS Admin only)

### Admin - Templates Management

28. **POST `/api/v1/admin/templates`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Create template (SaaS Admin only)

29. **GET `/api/v1/admin/templates`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: List all templates (SaaS Admin only)

### Admin - Compliance & Analytics

30. **GET `/api/v1/admin/compliance/report`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Generate compliance report (SaaS Admin only)

31. **GET `/api/v1/admin/compliance/aba-status`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Get ABA compliance status (SaaS Admin only)

32. **GET `/api/v1/admin/analytics/validation-usage`**
    - Location: `app/api/v1/endpoints/admin.py`
    - Purpose: Get validation usage analytics (SaaS Admin only)

---

## 📊 Additional Admin Endpoints

### Admin Analytics

33. **GET `/api/v1/admin/analytics`**
    - Location: `app/api/v1/endpoints/admin_analytics.py`
    - Purpose: Get comprehensive validation analytics across all tenants

### Admin Compliance

34. **GET `/api/v1/admin/compliance/stats`**
    - Location: `app/api/v1/endpoints/admin_compliance.py`
    - Purpose: Get compliance statistics

35. **GET `/api/v1/admin/compliance/reports`**
    - Location: `app/api/v1/endpoints/admin_compliance.py`
    - Purpose: List compliance reports

36. **POST `/api/v1/admin/compliance/reports/generate`**
    - Location: `app/api/v1/endpoints/admin_compliance.py`
    - Purpose: Generate new compliance report

37. **GET `/api/v1/admin/compliance/reports/{report_id}/download`**
    - Location: `app/api/v1/endpoints/admin_compliance.py`
    - Purpose: Download compliance report

38. **GET `/api/v1/admin/compliance/audit-trail`**
    - Location: `app/api/v1/endpoints/admin_compliance.py`
    - Purpose: Get compliance audit trail

### Admin Templates

39. **GET `/api/v1/admin/templates/stats`**
    - Location: `app/api/v1/endpoints/admin_templates.py`
    - Purpose: Get template statistics

40. **GET `/api/v1/admin/templates`**
    - Location: `app/api/v1/endpoints/admin_templates.py`
    - Purpose: List all templates

41. **POST `/api/v1/admin/templates`**
    - Location: `app/api/v1/endpoints/admin_templates.py`
    - Purpose: Create template

42. **PUT `/api/v1/admin/templates/{template_id}`**
    - Location: `app/api/v1/endpoints/admin_templates.py`
    - Purpose: Update template

43. **DELETE `/api/v1/admin/templates/{template_id}`**
    - Location: `app/api/v1/endpoints/admin_templates.py`
    - Purpose: Delete template

44. **GET `/api/v1/admin/templates/{template_id}`**
    - Location: `app/api/v1/endpoints/admin_templates.py`
    - Purpose: Get template by ID

### Admin Rule Templates

45. **GET `/api/v1/admin/rule-templates`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: List rule templates

46. **GET `/api/v1/admin/rule-templates/{template_id}`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: Get rule template by ID

47. **POST `/api/v1/admin/rule-templates`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: Create rule template

48. **PUT `/api/v1/admin/rule-templates/{template_id}`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: Update rule template

49. **DELETE `/api/v1/admin/rule-templates/{template_id}`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: Delete rule template

50. **GET `/api/v1/admin/rule-templates/{template_id}/rules`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: Get rules in template

51. **GET `/api/v1/admin/rule-templates/{template_id}/usage`**
    - Location: `app/api/v1/endpoints/admin_rule_templates.py`
    - Purpose: Get template usage statistics

---

## 🔄 Rule Selection & Template Inheritance

### Rule Selection

52. **POST `/api/v1/tenant/rule-selection/select`**
    - Location: `app/api/v1/endpoints/rule_selection.py`
    - Purpose: Select rules for validation

53. **GET `/api/v1/tenant/rule-selection/selected`**
    - Location: `app/api/v1/endpoints/rule_selection.py`
    - Purpose: Get selected rules

54. **GET `/api/v1/tenant/rule-selection/available`**
    - Location: `app/api/v1/endpoints/rule_selection.py`
    - Purpose: Get available rules for selection

### Template Inheritance

55. **GET `/api/v1/tenant/template-inheritance/templates`**
    - Location: `app/api/v1/endpoints/template_inheritance.py`
    - Purpose: List templates available for inheritance

56. **GET `/api/v1/tenant/template-inheritance/inherited`**
    - Location: `app/api/v1/endpoints/template_inheritance.py`
    - Purpose: Get inherited templates

57. **POST `/api/v1/tenant/template-inheritance/inherit`**
    - Location: `app/api/v1/endpoints/template_inheritance.py`
    - Purpose: Inherit from template

58. **GET `/api/v1/tenant/template-inheritance/customizations`**
    - Location: `app/api/v1/endpoints/template_inheritance.py`
    - Purpose: Get template customizations

---

## 🔍 SaaS Admin Adapter

59. **GET `/api/v1/admin/tenant/{tenant_id}/rules`**
    - Location: `app/api/v1/endpoints/saas_admin_adapter.py`
    - Purpose: List validation rules for specific tenant (SaaS Admin)

60. **POST `/api/v1/admin/tenant/{tenant_id}/rules`**
    - Location: `app/api/v1/endpoints/saas_admin_adapter.py`
    - Purpose: Create validation rule for tenant (SaaS Admin)

61. **GET `/api/v1/admin/tenant/{tenant_id}/rules/{rule_id}`**
    - Location: `app/api/v1/endpoints/saas_admin_adapter.py`
    - Purpose: Get specific rule for tenant (SaaS Admin)

62. **PUT `/api/v1/admin/tenant/{tenant_id}/rules/{rule_id}`**
    - Location: `app/api/v1/endpoints/saas_admin_adapter.py`
    - Purpose: Update rule for tenant (SaaS Admin)

63. **DELETE `/api/v1/admin/tenant/{tenant_id}/rules/{rule_id}`**
    - Location: `app/api/v1/endpoints/saas_admin_adapter.py`
    - Purpose: Delete rule for tenant (SaaS Admin)

---

## ❌ Missing Endpoints (Expected but Not Found)

The following endpoints were expected based on testing instructions but **NOT FOUND**:

1. **POST `/api/v1/validation/validate`**
   - Expected: Server-side document validation
   - Status: ❌ NOT IMPLEMENTED
   - Reason: Zero-knowledge architecture (client-side validation)

2. **POST `/api/v1/validation/validate-file`**
   - Expected: Server-side file validation (PDF/DOCX)
   - Status: ❌ NOT IMPLEMENTED
   - Reason: Zero-knowledge architecture (client-side validation)

3. **GET `/api/v1/validation/rules`**
   - Expected: GET endpoint for validation rules
   - Status: ⚠️ PARTIAL - Uses POST `/api/v1/validation-rules/sync` instead

---

## 🏗️ Architecture Notes

### Zero-Knowledge Architecture

**All validation endpoints use client-side validation:**

1. **Validation Rules Sync:**
   - Client requests rules: `POST /api/v1/validation-rules/sync`
   - Server returns encrypted rules
   - Client validates documents locally
   - Client logs metadata only (no document content)

2. **Email Attachment Validation:**
   - Client requests rules: `POST /api/v1/email/validation-context`
   - Client downloads attachment to browser memory
   - Client validates locally
   - Client logs metadata: `POST /api/v1/email/validation-log`

**Key Principle:** Documents NEVER leave the client device. Only validation rules and metadata are exchanged.

---

## 📝 Summary

- **Total Endpoints Found:** 63+
- **Core Endpoints:** 3
- **Validation Rules:** 4
- **Email Validation:** 5
- **Tenant Endpoints:** 11
- **Admin Endpoints:** 40+
- **Missing (Expected):** 2

**Architecture:** Zero-knowledge (client-side validation)  
**Server-Side Validation:** ❌ Not implemented  
**Client-Side Validation:** ✅ Implemented via rule sync

---

**Last Updated:** January 6, 2026  
**Search Status:** ✅ Complete

