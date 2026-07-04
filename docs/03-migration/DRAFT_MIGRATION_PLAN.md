# DRAFT Service - Migration Plan: Separate Service → Tenant App Integration

**Date:** December 10, 2025  
**Status:** ✅ APPROVED - Ready for Implementation  
**Estimated Effort:** 5-6 days  
**Target Architecture:** DRAFT integrated into Tenant App (like INTAKE)

---

## 🎯 **MIGRATION OVERVIEW**

### **From (Current - Wrong):**
```
┌─────────────┐       API       ┌──────────────┐
│ Tenant App  │ ───────────────→ │ DRAFT Service│
│             │                  │ (FastAPI)    │
└─────────────┘                  └──────────────┘
                                        │
                                        ▼
                                 ┌──────────────┐
                                 │ Centralized  │
                                 │   Database   │
                                 │ (All tenants)│
                                 └──────────────┘
```

### **To (Recommended - Correct):**
```
┌─────────────────────────────────────┐
│         Tenant App                  │
│  ┌──────────┐    ┌──────────┐      │
│  │ INTAKE   │    │  DRAFT   │      │
│  │ Module   │    │ Module   │      │
│  └──────────┘    └──────────┘      │
└─────────────────────────────────────┘
              │
              ▼
      ┌──────────────┐
      │ Per-Tenant   │
      │   Database   │
      │ - intake     │
      │ - draft ⭐   │
      └──────────────┘
```

---

## 📋 **MIGRATION PHASES**

### **Phase 1: Database Schema (Day 1)**
- Create per-tenant DRAFT schema
- Design state-specific template library
- Migration scripts

### **Phase 2: Tenant App Module (Days 2-3)**
- Create DRAFT module structure
- Migrate business logic
- Convert API endpoints to internal functions

### **Phase 3: Integration (Day 4)**
- Connect DRAFT with INTAKE
- Update client-side tools
- Update SaaS Admin

### **Phase 4: Testing (Day 5)**
- Unit tests
- Integration tests
- End-to-end tests

### **Phase 5: Deployment (Day 6)**
- Data migration
- Rollout strategy
- Monitoring

---

## 📊 **PHASE 1: DATABASE SCHEMA**

### **1.1 Per-Tenant Database Structure**

**Location:** Each tenant's database (e.g., `tenant_smith_firm`, `tenant_jones_law`)

```sql
-- ==========================================
-- DRAFT Schema (Per-Tenant Database)
-- ==========================================

-- 1. Validation Rules
CREATE TABLE draft.validation_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Rule Identity
    rule_name VARCHAR(255) NOT NULL,
    rule_description TEXT,
    rule_type VARCHAR(50) NOT NULL, -- 'required_field', 'format_check', 'content_check', etc.
    
    -- Organization
    document_type VARCHAR(100) NOT NULL, -- 'demand_letter', 'complaint', 'motion', etc.
    practice_area VARCHAR(100), -- 'personal_injury', 'family_law', etc.
    jurisdiction VARCHAR(100), -- 'arizona', 'california', 'federal', etc.
    
    -- Rule Configuration
    rule_config JSONB NOT NULL, -- Rule logic and parameters
    severity VARCHAR(20) NOT NULL DEFAULT 'error', -- 'error', 'warning', 'info'
    
    -- Template Tracking
    is_from_template BOOLEAN DEFAULT FALSE,
    template_source VARCHAR(100), -- 'truevow_arizona', 'truevow_california', 'custom'
    template_version VARCHAR(20),
    is_customized BOOLEAN DEFAULT FALSE, -- Has tenant customized this?
    customization_notes TEXT,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_archived BOOLEAN DEFAULT FALSE,
    
    -- Audit
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID REFERENCES auth.users(id),
    updated_by UUID REFERENCES auth.users(id),
    
    -- Indexes
    CONSTRAINT unique_rule_name UNIQUE (rule_name)
);

CREATE INDEX idx_draft_rules_document_type ON draft.validation_rules(document_type);
CREATE INDEX idx_draft_rules_practice_area ON draft.validation_rules(practice_area);
CREATE INDEX idx_draft_rules_jurisdiction ON draft.validation_rules(jurisdiction);
CREATE INDEX idx_draft_rules_active ON draft.validation_rules(is_active) WHERE is_active = TRUE;


-- 2. Validation History (Analytics)
CREATE TABLE draft.validation_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Validation Context
    document_type VARCHAR(100) NOT NULL,
    source_type VARCHAR(50) NOT NULL, -- 'browser_extension', 'desktop_app', 'word_addin', 'email_attachment'
    
    -- Results (Metadata Only - No Content)
    validation_passed BOOLEAN NOT NULL,
    errors_count INTEGER DEFAULT 0,
    warnings_count INTEGER DEFAULT 0,
    info_count INTEGER DEFAULT 0,
    total_rules_checked INTEGER NOT NULL,
    
    -- Rules Applied
    rules_applied JSONB, -- Array of rule IDs that were checked
    
    -- Errors/Warnings (No Document Content)
    errors JSONB, -- Array of {rule_id, rule_name, severity, message}
    warnings JSONB,
    info JSONB,
    
    -- Email Context (if applicable)
    email_message_id VARCHAR(255),
    attachment_filename VARCHAR(255),
    attachment_mime_type VARCHAR(100),
    attachment_size_bytes BIGINT,
    
    -- Performance
    validation_duration_ms INTEGER,
    
    -- Audit
    validated_at TIMESTAMP DEFAULT NOW(),
    validated_by UUID REFERENCES auth.users(id),
    
    -- Client Info
    client_version VARCHAR(50),
    client_platform VARCHAR(50)
);

CREATE INDEX idx_draft_history_document_type ON draft.validation_history(document_type);
CREATE INDEX idx_draft_history_source_type ON draft.validation_history(source_type);
CREATE INDEX idx_draft_history_validated_at ON draft.validation_history(validated_at);
CREATE INDEX idx_draft_history_user ON draft.validation_history(validated_by);


-- 3. Template Library (State-Specific)
CREATE TABLE draft.template_library (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Template Identity
    template_name VARCHAR(255) NOT NULL,
    template_description TEXT,
    template_category VARCHAR(100) NOT NULL, -- 'demand_letter', 'complaint', 'motion', etc.
    
    -- Jurisdiction
    state VARCHAR(50), -- 'arizona', 'california', 'texas', etc.
    jurisdiction_type VARCHAR(50), -- 'state', 'federal', 'local'
    
    -- Template Rules (Multiple Rules)
    rules JSONB NOT NULL, -- Array of rule configurations
    
    -- Source
    template_source VARCHAR(100) NOT NULL, -- 'truevow', 'tenant_custom'
    template_version VARCHAR(20) NOT NULL DEFAULT '1.0',
    
    -- Usage Tracking
    times_used INTEGER DEFAULT 0,
    last_used_at TIMESTAMP,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Audit
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID REFERENCES auth.users(id),
    
    CONSTRAINT unique_template_name UNIQUE (template_name)
);

CREATE INDEX idx_draft_templates_category ON draft.template_library(template_category);
CREATE INDEX idx_draft_templates_state ON draft.template_library(state);
CREATE INDEX idx_draft_templates_source ON draft.template_library(template_source);


-- 4. Rule Sets (Organize Rules by Document Type)
CREATE TABLE draft.rule_sets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Rule Set Identity
    rule_set_name VARCHAR(255) NOT NULL,
    rule_set_description TEXT,
    document_type VARCHAR(100) NOT NULL,
    
    -- Rules in This Set
    rule_ids UUID[] NOT NULL, -- Array of rule IDs
    
    -- Default for Document Type?
    is_default BOOLEAN DEFAULT FALSE,
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Audit
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID REFERENCES auth.users(id),
    
    CONSTRAINT unique_rule_set_name UNIQUE (rule_set_name)
);

CREATE INDEX idx_draft_rule_sets_document_type ON draft.rule_sets(document_type);
CREATE INDEX idx_draft_rule_sets_default ON draft.rule_sets(is_default) WHERE is_default = TRUE;
```

---

### **1.2 State-Specific Template Seeds**

**Template Organization:**

```
TrueVow Starter Templates
├── Arizona
│   ├── Demand Letter (Personal Injury)
│   ├── Demand Letter (Property Damage)
│   ├── Complaint (Superior Court)
│   └── Motion to Compel
├── California
│   ├── Demand Letter (Personal Injury)
│   ├── Complaint (Superior Court)
│   └── Motion for Summary Judgment
├── Texas
│   ├── Demand Letter (Personal Injury)
│   ├── Petition (District Court)
│   └── Motion to Dismiss
└── Federal
    ├── Federal Complaint (Civil Rights)
    └── Federal Motion to Dismiss
```

**Example Template (Arizona Demand Letter):**

```json
{
  "template_name": "Arizona Demand Letter (Personal Injury)",
  "template_description": "Arizona Bar-compliant demand letter format for personal injury cases",
  "template_category": "demand_letter",
  "state": "arizona",
  "jurisdiction_type": "state",
  "template_source": "truevow",
  "template_version": "1.0",
  "rules": [
    {
      "rule_name": "Arizona SOL Required",
      "rule_type": "content_check",
      "rule_config": {
        "check_type": "section_exists",
        "section_name": "Statute of Limitations",
        "required": true,
        "error_message": "Arizona demand letters must include Statute of Limitations section (A.R.S. § 12-542)"
      },
      "severity": "error"
    },
    {
      "rule_name": "Demand Amount Required",
      "rule_type": "required_field",
      "rule_config": {
        "field_name": "Total Demand Amount",
        "pattern": "\\$[0-9,]+",
        "required": true,
        "error_message": "Demand letter must state a specific dollar amount"
      },
      "severity": "error"
    },
    {
      "rule_name": "Client Name Required",
      "rule_type": "required_field",
      "rule_config": {
        "field_name": "Client Name",
        "required": true,
        "error_message": "Demand letter must include client's full name"
      },
      "severity": "error"
    },
    {
      "rule_name": "Incident Date Required",
      "rule_type": "required_field",
      "rule_config": {
        "field_name": "Date of Incident",
        "pattern": "[0-9]{1,2}/[0-9]{1,2}/[0-9]{4}",
        "required": true,
        "error_message": "Demand letter must include date of incident"
      },
      "severity": "error"
    },
    {
      "rule_name": "Medical Bills Summary",
      "rule_type": "content_check",
      "rule_config": {
        "check_type": "section_exists",
        "section_name": "Medical Expenses",
        "required": true,
        "error_message": "Arizona demand letters should itemize medical expenses"
      },
      "severity": "warning"
    },
    {
      "rule_name": "Attorney Letterhead",
      "rule_type": "format_check",
      "rule_config": {
        "check_type": "header_exists",
        "required": true,
        "error_message": "Professional letterhead required (Arizona Bar Rule 7.1)"
      },
      "severity": "warning"
    }
  ]
}
```

---

### **1.3 Seed Script for Tenant Onboarding**

**File:** `database/seeds/draft_starter_templates.sql`

```sql
-- ==========================================
-- DRAFT Starter Templates Seed Script
-- Run during tenant onboarding
-- ==========================================

-- Function to seed DRAFT templates for a tenant
CREATE OR REPLACE FUNCTION seed_draft_templates_for_tenant(
    tenant_db_name TEXT,
    tenant_state TEXT, -- 'arizona', 'california', 'texas', etc.
    tenant_practice_areas TEXT[] DEFAULT ARRAY['personal_injury'] -- Default to PI
)
RETURNS VOID AS $$
DECLARE
    template_record RECORD;
BEGIN
    -- Connect to tenant database
    EXECUTE format('SET search_path TO %I', tenant_db_name);
    
    -- Seed state-specific templates based on tenant's state
    CASE tenant_state
        WHEN 'arizona' THEN
            -- Insert Arizona templates
            INSERT INTO draft.template_library (
                template_name,
                template_description,
                template_category,
                state,
                jurisdiction_type,
                template_source,
                template_version,
                rules
            ) VALUES
            (
                'Arizona Demand Letter (Personal Injury)',
                'Arizona Bar-compliant demand letter format for personal injury cases',
                'demand_letter',
                'arizona',
                'state',
                'truevow',
                '1.0',
                '[
                    {
                        "rule_name": "Arizona SOL Required",
                        "rule_type": "content_check",
                        "rule_config": {
                            "check_type": "section_exists",
                            "section_name": "Statute of Limitations",
                            "required": true,
                            "error_message": "Arizona demand letters must include Statute of Limitations section (A.R.S. § 12-542)"
                        },
                        "severity": "error"
                    },
                    {
                        "rule_name": "Demand Amount Required",
                        "rule_type": "required_field",
                        "rule_config": {
                            "field_name": "Total Demand Amount",
                            "pattern": "\\$[0-9,]+",
                            "required": true,
                            "error_message": "Demand letter must state a specific dollar amount"
                        },
                        "severity": "error"
                    }
                ]'::JSONB
            );
            
        WHEN 'california' THEN
            -- Insert California templates
            INSERT INTO draft.template_library (
                template_name,
                template_description,
                template_category,
                state,
                jurisdiction_type,
                template_source,
                template_version,
                rules
            ) VALUES
            (
                'California Demand Letter (Personal Injury)',
                'California Bar-compliant demand letter format for personal injury cases',
                'demand_letter',
                'california',
                'state',
                'truevow',
                '1.0',
                '[
                    {
                        "rule_name": "California SOL Required",
                        "rule_type": "content_check",
                        "rule_config": {
                            "check_type": "section_exists",
                            "section_name": "Statute of Limitations",
                            "required": true,
                            "error_message": "California demand letters must include Statute of Limitations section (CCP § 335.1)"
                        },
                        "severity": "error"
                    }
                ]'::JSONB
            );
            
        WHEN 'texas' THEN
            -- Insert Texas templates
            INSERT INTO draft.template_library (
                template_name,
                template_description,
                template_category,
                state,
                jurisdiction_type,
                template_source,
                template_version,
                rules
            ) VALUES
            (
                'Texas Demand Letter (Personal Injury)',
                'Texas Bar-compliant demand letter format for personal injury cases',
                'demand_letter',
                'texas',
                'state',
                'truevow',
                '1.0',
                '[
                    {
                        "rule_name": "Texas SOL Required",
                        "rule_type": "content_check",
                        "rule_config": {
                            "check_type": "section_exists",
                            "section_name": "Statute of Limitations",
                            "required": true,
                            "error_message": "Texas demand letters must include Statute of Limitations section (CPRC § 16.003)"
                        },
                        "severity": "error"
                    }
                ]'::JSONB
            );
    END CASE;
    
    -- Insert federal templates (common to all states)
    INSERT INTO draft.template_library (
        template_name,
        template_description,
        template_category,
        state,
        jurisdiction_type,
        template_source,
        template_version,
        rules
    ) VALUES
    (
        'Federal Complaint (Civil Rights)',
        'Federal court complaint format for 42 U.S.C. § 1983 civil rights cases',
        'complaint',
        NULL,
        'federal',
        'truevow',
        '1.0',
        '[
            {
                "rule_name": "Federal Jurisdiction Statement",
                "rule_type": "content_check",
                "rule_config": {
                    "check_type": "section_exists",
                    "section_name": "Jurisdiction",
                    "required": true,
                    "error_message": "Federal complaints must include jurisdiction statement (FRCP 8(a))"
                },
                "severity": "error"
            }
        ]'::JSONB
    );
    
    RAISE NOTICE 'DRAFT templates seeded for tenant: % (state: %)', tenant_db_name, tenant_state;
END;
$$ LANGUAGE plpgsql;
```

---

## 🏗️ **PHASE 2: TENANT APP MODULE**

### **2.1 Folder Structure**

```
tenant-app/
├── app/
│   ├── modules/
│   │   ├── intake/              (Existing)
│   │   │   ├── components/
│   │   │   ├── services/
│   │   │   ├── hooks/
│   │   │   └── types/
│   │   │
│   │   └── draft/               ⭐ NEW
│   │       ├── components/
│   │       │   ├── RuleManager/
│   │       │   │   ├── RuleList.tsx
│   │       │   │   ├── RuleEditor.tsx
│   │       │   │   ├── RuleSetManager.tsx
│   │       │   │   └── index.ts
│   │       │   ├── ValidationHistory/
│   │       │   │   ├── ValidationList.tsx
│   │       │   │   ├── ValidationDetail.tsx
│   │       │   │   └── index.ts
│   │       │   ├── EmailValidator/
│   │       │   │   ├── EmailAttachmentValidator.tsx
│   │       │   │   ├── EmailList.tsx
│   │       │   │   └── index.ts
│   │       │   ├── TemplateLibrary/
│   │       │   │   ├── TemplateList.tsx
│   │       │   │   ├── TemplateDetail.tsx
│   │       │   │   ├── TemplateImport.tsx
│   │       │   │   └── index.ts
│   │       │   └── ClientTools/
│   │       │       ├── DownloadExtension.tsx
│   │       │       ├── DownloadDesktopApp.tsx
│   │       │       └── index.ts
│   │       │
│   │       ├── services/
│   │       │   ├── rulesService.ts        ⭐ Core business logic
│   │       │   ├── validationService.ts   ⭐ Validation logic
│   │       │   ├── templateService.ts     ⭐ Template management
│   │       │   ├── analyticsService.ts    ⭐ Analytics tracking
│   │       │   └── index.ts
│   │       │
│   │       ├── hooks/
│   │       │   ├── useRules.ts
│   │       │   ├── useValidation.ts
│   │       │   ├── useTemplates.ts
│   │       │   └── index.ts
│   │       │
│   │       ├── types/
│   │       │   ├── rule.ts
│   │       │   ├── validation.ts
│   │       │   ├── template.ts
│   │       │   └── index.ts
│   │       │
│   │       ├── lib/
│   │       │   ├── validation-engine.ts    ⭐ Client-side engine (copied from current)
│   │       │   └── encryption.ts           ⭐ Rule encryption
│   │       │
│   │       └── api/                        ⭐ Internal API routes
│   │           ├── rules/
│   │           │   └── route.ts
│   │           ├── validation/
│   │           │   └── route.ts
│   │           ├── templates/
│   │           │   └── route.ts
│   │           └── sync/
│   │               └── route.ts            ⭐ For client-side tools
│   │
│   └── (dashboard)/
│       └── draft/                          ⭐ NEW - Dashboard pages
│           ├── page.tsx                    (Overview)
│           ├── rules/
│           │   ├── page.tsx                (Rule list)
│           │   └── [id]/
│           │       └── page.tsx            (Rule detail/edit)
│           ├── validation-history/
│           │   ├── page.tsx                (History list)
│           │   └── [id]/
│           │       └── page.tsx            (Validation detail)
│           ├── templates/
│           │   ├── page.tsx                (Template library)
│           │   └── [id]/
│           │       └── page.tsx            (Template detail)
│           ├── email-validation/
│           │   └── page.tsx                (Email attachment validator)
│           └── client-tools/
│               └── page.tsx                (Download client tools)
```

---

### **2.2 Core Services (Business Logic)**

**File:** `app/modules/draft/services/rulesService.ts`

```typescript
/**
 * DRAFT Rules Service
 * Manages validation rules for the tenant
 */

import { createClient } from '@/lib/supabase/server';
import type { ValidationRule, RuleSet, CreateRuleInput, UpdateRuleInput } from '../types';

export class RulesService {
  /**
   * List all rules for the current tenant
   */
  static async listRules(filters?: {
    documentType?: string;
    practiceArea?: string;
    jurisdiction?: string;
    isActive?: boolean;
  }): Promise<ValidationRule[]> {
    const supabase = createClient();
    
    let query = supabase
      .from('draft.validation_rules')
      .select('*')
      .order('created_at', { ascending: false });
    
    if (filters?.documentType) {
      query = query.eq('document_type', filters.documentType);
    }
    if (filters?.practiceArea) {
      query = query.eq('practice_area', filters.practiceArea);
    }
    if (filters?.jurisdiction) {
      query = query.eq('jurisdiction', filters.jurisdiction);
    }
    if (filters?.isActive !== undefined) {
      query = query.eq('is_active', filters.isActive);
    }
    
    const { data, error } = await query;
    
    if (error) throw error;
    return data as ValidationRule[];
  }

  /**
   * Get a single rule by ID
   */
  static async getRule(ruleId: string): Promise<ValidationRule> {
    const supabase = createClient();
    
    const { data, error } = await supabase
      .from('draft.validation_rules')
      .select('*')
      .eq('id', ruleId)
      .single();
    
    if (error) throw error;
    return data as ValidationRule;
  }

  /**
   * Create a new rule
   */
  static async createRule(input: CreateRuleInput): Promise<ValidationRule> {
    const supabase = createClient();
    
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) throw new Error('Unauthorized');
    
    const { data, error } = await supabase
      .from('draft.validation_rules')
      .insert({
        ...input,
        created_by: user.id,
        updated_by: user.id,
      })
      .select()
      .single();
    
    if (error) throw error;
    return data as ValidationRule;
  }

  /**
   * Update an existing rule
   */
  static async updateRule(ruleId: string, input: UpdateRuleInput): Promise<ValidationRule> {
    const supabase = createClient();
    
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) throw new Error('Unauthorized');
    
    const { data, error } = await supabase
      .from('draft.validation_rules')
      .update({
        ...input,
        updated_by: user.id,
        updated_at: new Date().toISOString(),
      })
      .eq('id', ruleId)
      .select()
      .single();
    
    if (error) throw error;
    return data as ValidationRule;
  }

  /**
   * Delete (archive) a rule
   */
  static async deleteRule(ruleId: string): Promise<void> {
    const supabase = createClient();
    
    const { error } = await supabase
      .from('draft.validation_rules')
      .update({ is_archived: true, is_active: false })
      .eq('id', ruleId);
    
    if (error) throw error;
  }

  /**
   * Get rules for a specific document type (for validation)
   */
  static async getRulesForDocumentType(documentType: string): Promise<ValidationRule[]> {
    return this.listRules({
      documentType,
      isActive: true,
    });
  }

  /**
   * Create a rule from a template
   */
  static async createRuleFromTemplate(
    templateId: string,
    customizations?: Partial<CreateRuleInput>
  ): Promise<ValidationRule> {
    const supabase = createClient();
    
    // Get template
    const { data: template, error: templateError } = await supabase
      .from('draft.template_library')
      .select('*')
      .eq('id', templateId)
      .single();
    
    if (templateError) throw templateError;
    
    // Create rule from template
    const ruleInput: CreateRuleInput = {
      rule_name: customizations?.rule_name || template.template_name,
      rule_description: customizations?.rule_description || template.template_description,
      rule_type: customizations?.rule_type || 'content_check',
      document_type: customizations?.document_type || template.template_category,
      rule_config: customizations?.rule_config || template.rules[0].rule_config,
      severity: customizations?.severity || 'error',
      is_from_template: true,
      template_source: template.template_source,
      template_version: template.template_version,
      ...customizations,
    };
    
    return this.createRule(ruleInput);
  }
}
```

---

**File:** `app/modules/draft/services/validationService.ts`

```typescript
/**
 * DRAFT Validation Service
 * Handles document validation and analytics logging
 */

import { createClient } from '@/lib/supabase/server';
import type { ValidationResult, ValidationHistoryEntry, LogValidationInput } from '../types';

export class ValidationService {
  /**
   * Get validation context (rules) for client-side validation
   * This is called by client-side tools to fetch rules
   */
  static async getValidationContext(documentType: string): Promise<{
    rules: any[];
    encryptionKey: string;
  }> {
    const supabase = createClient();
    
    // Get active rules for this document type
    const { data: rules, error } = await supabase
      .from('draft.validation_rules')
      .select('*')
      .eq('document_type', documentType)
      .eq('is_active', true);
    
    if (error) throw error;
    
    // Generate encryption key for this session (zero-knowledge)
    const encryptionKey = crypto.randomUUID();
    
    return {
      rules: rules || [],
      encryptionKey,
    };
  }

  /**
   * Log validation result (metadata only, no content)
   */
  static async logValidation(input: LogValidationInput): Promise<ValidationHistoryEntry> {
    const supabase = createClient();
    
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) throw new Error('Unauthorized');
    
    const { data, error } = await supabase
      .from('draft.validation_history')
      .insert({
        document_type: input.documentType,
        source_type: input.sourceType,
        validation_passed: input.validationPassed,
        errors_count: input.errors?.length || 0,
        warnings_count: input.warnings?.length || 0,
        info_count: input.info?.length || 0,
        total_rules_checked: input.totalRulesChecked,
        rules_applied: input.rulesApplied,
        errors: input.errors,
        warnings: input.warnings,
        info: input.info,
        email_message_id: input.emailMessageId,
        attachment_filename: input.attachmentFilename,
        attachment_mime_type: input.attachmentMimeType,
        attachment_size_bytes: input.attachmentSizeBytes,
        validation_duration_ms: input.validationDurationMs,
        validated_by: user.id,
        client_version: input.clientVersion,
        client_platform: input.clientPlatform,
      })
      .select()
      .single();
    
    if (error) throw error;
    return data as ValidationHistoryEntry;
  }

  /**
   * Get validation history
   */
  static async getValidationHistory(filters?: {
    documentType?: string;
    sourceType?: string;
    startDate?: Date;
    endDate?: Date;
    limit?: number;
  }): Promise<ValidationHistoryEntry[]> {
    const supabase = createClient();
    
    let query = supabase
      .from('draft.validation_history')
      .select('*')
      .order('validated_at', { ascending: false });
    
    if (filters?.documentType) {
      query = query.eq('document_type', filters.documentType);
    }
    if (filters?.sourceType) {
      query = query.eq('source_type', filters.sourceType);
    }
    if (filters?.startDate) {
      query = query.gte('validated_at', filters.startDate.toISOString());
    }
    if (filters?.endDate) {
      query = query.lte('validated_at', filters.endDate.toISOString());
    }
    if (filters?.limit) {
      query = query.limit(filters.limit);
    }
    
    const { data, error } = await query;
    
    if (error) throw error;
    return data as ValidationHistoryEntry[];
  }

  /**
   * Get validation analytics
   */
  static async getAnalytics(filters?: {
    startDate?: Date;
    endDate?: Date;
  }): Promise<{
    totalValidations: number;
    passedValidations: number;
    failedValidations: number;
    passRate: number;
    avgErrorsPerValidation: number;
    avgWarningsPerValidation: number;
    topDocumentTypes: Array<{ documentType: string; count: number }>;
    topSourceTypes: Array<{ sourceType: string; count: number }>;
  }> {
    const supabase = createClient();
    
    // This would typically use database views or aggregation queries
    // For now, we'll fetch and aggregate in code
    const history = await this.getValidationHistory(filters);
    
    const totalValidations = history.length;
    const passedValidations = history.filter(v => v.validation_passed).length;
    const failedValidations = totalValidations - passedValidations;
    const passRate = totalValidations > 0 ? (passedValidations / totalValidations) * 100 : 0;
    
    const totalErrors = history.reduce((sum, v) => sum + v.errors_count, 0);
    const totalWarnings = history.reduce((sum, v) => sum + v.warnings_count, 0);
    const avgErrorsPerValidation = totalValidations > 0 ? totalErrors / totalValidations : 0;
    const avgWarningsPerValidation = totalValidations > 0 ? totalWarnings / totalValidations : 0;
    
    // Top document types
    const documentTypeCounts = history.reduce((acc, v) => {
      acc[v.document_type] = (acc[v.document_type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    const topDocumentTypes = Object.entries(documentTypeCounts)
      .map(([documentType, count]) => ({ documentType, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, 5);
    
    // Top source types
    const sourceTypeCounts = history.reduce((acc, v) => {
      acc[v.source_type] = (acc[v.source_type] || 0) + 1;
      return acc;
    }, {} as Record<string, number>);
    const topSourceTypes = Object.entries(sourceTypeCounts)
      .map(([sourceType, count]) => ({ sourceType, count }))
      .sort((a, b) => b.count - a.count);
    
    return {
      totalValidations,
      passedValidations,
      failedValidations,
      passRate,
      avgErrorsPerValidation,
      avgWarningsPerValidation,
      topDocumentTypes,
      topSourceTypes,
    };
  }
}
```

---

### **2.3 API Routes (Internal)**

**File:** `app/modules/draft/api/rules/route.ts`

```typescript
/**
 * DRAFT Rules API
 * Internal API routes for rules management
 */

import { NextRequest, NextResponse } from 'next/server';
import { RulesService } from '../../services/rulesService';

// GET /api/draft/rules - List rules
export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    
    const filters = {
      documentType: searchParams.get('documentType') || undefined,
      practiceArea: searchParams.get('practiceArea') || undefined,
      jurisdiction: searchParams.get('jurisdiction') || undefined,
      isActive: searchParams.get('isActive') === 'true' ? true : undefined,
    };
    
    const rules = await RulesService.listRules(filters);
    
    return NextResponse.json({ rules }, { status: 200 });
  } catch (error) {
    console.error('Error listing rules:', error);
    return NextResponse.json(
      { error: 'Failed to list rules' },
      { status: 500 }
    );
  }
}

// POST /api/draft/rules - Create rule
export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    
    const rule = await RulesService.createRule(body);
    
    return NextResponse.json({ rule }, { status: 201 });
  } catch (error) {
    console.error('Error creating rule:', error);
    return NextResponse.json(
      { error: 'Failed to create rule' },
      { status: 500 }
    );
  }
}

// PUT /api/draft/rules/:id - Update rule
export async function PUT(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const ruleId = searchParams.get('id');
    
    if (!ruleId) {
      return NextResponse.json(
        { error: 'Rule ID required' },
        { status: 400 }
      );
    }
    
    const body = await request.json();
    
    const rule = await RulesService.updateRule(ruleId, body);
    
    return NextResponse.json({ rule }, { status: 200 });
  } catch (error) {
    console.error('Error updating rule:', error);
    return NextResponse.json(
      { error: 'Failed to update rule' },
      { status: 500 }
    );
  }
}

// DELETE /api/draft/rules/:id - Delete rule
export async function DELETE(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const ruleId = searchParams.get('id');
    
    if (!ruleId) {
      return NextResponse.json(
        { error: 'Rule ID required' },
        { status: 400 }
      );
    }
    
    await RulesService.deleteRule(ruleId);
    
    return NextResponse.json({ success: true }, { status: 200 });
  } catch (error) {
    console.error('Error deleting rule:', error);
    return NextResponse.json(
      { error: 'Failed to delete rule' },
      { status: 500 }
    );
  }
}
```

---

**File:** `app/modules/draft/api/sync/route.ts`

```typescript
/**
 * DRAFT Sync API
 * For client-side tools (Browser Extension, Desktop App, Word Add-In)
 * to fetch rules and log validation results
 */

import { NextRequest, NextResponse } from 'next/server';
import { ValidationService } from '../../services/validationService';
import { createClient } from '@/lib/supabase/server';

// POST /api/draft/sync/context - Get validation context
export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { documentType } = body;
    
    if (!documentType) {
      return NextResponse.json(
        { error: 'documentType required' },
        { status: 400 }
      );
    }
    
    const context = await ValidationService.getValidationContext(documentType);
    
    return NextResponse.json(context, { status: 200 });
  } catch (error) {
    console.error('Error getting validation context:', error);
    return NextResponse.json(
      { error: 'Failed to get validation context' },
      { status: 500 }
    );
  }
}

// POST /api/draft/sync/log - Log validation result
export async function PUT(request: NextRequest) {
  try {
    const body = await request.json();
    
    const historyEntry = await ValidationService.logValidation(body);
    
    return NextResponse.json({ historyEntry }, { status: 201 });
  } catch (error) {
    console.error('Error logging validation:', error);
    return NextResponse.json(
      { error: 'Failed to log validation' },
      { status: 500 }
    );
  }
}
```

---

## 🔗 **PHASE 3: INTEGRATION**

### **3.1 Client-Side Tools Update**

**Browser Extension, Desktop App, Word Add-In:**

**Change:** Update sync endpoint from DRAFT Service to Tenant App

**Before (Wrong):**
```javascript
// config.js
const API_BASE_URL = 'https://draft-api.truevow.law';
const SYNC_ENDPOINT = `${API_BASE_URL}/api/v1/sync`;
```

**After (Correct):**
```javascript
// config.js
const TENANT_APP_URL = 'https://portal.truevow.law';
const SYNC_ENDPOINT = `${TENANT_APP_URL}/api/draft/sync`;
```

**No other changes needed** - validation engine stays the same ✅

---

### **3.2 SaaS Admin Changes**

**Remove:**
- ❌ DRAFT admin UI (global rule templates management)
- ❌ DRAFT API integration

**Keep:**
- ✅ Tenant onboarding (seed starter templates)
- ✅ Compliance monitoring (read-only, via Tenant App API)

**Add to Tenant Onboarding:**

```typescript
// saas-admin/lib/tenant/onboarding.ts

async function onboardNewTenant(tenantData: TenantInput) {
  // ... existing onboarding code ...
  
  // 5. Seed DRAFT starter templates
  await seedDraftTemplates({
    tenantId: tenant.id,
    tenantDbName: tenant.database_name,
    state: tenantData.state, // 'arizona', 'california', etc.
    practiceAreas: tenantData.practice_areas,
  });
  
  console.log(`✅ DRAFT templates seeded for ${tenant.firm_name}`);
}
```

---

### **3.3 INTAKE Integration**

**File:** `tenant-app/app/modules/intake/services/documentValidation.ts`

```typescript
/**
 * INTAKE → DRAFT Integration
 * Validate intake documents using DRAFT rules
 */

import { ValidationService } from '@/modules/draft/services/validationService';

export class IntakeDocumentValidation {
  /**
   * Validate a document uploaded during intake
   */
  static async validateIntakeDocument(
    documentType: string,
    documentContent: string
  ): Promise<{
    passed: boolean;
    errors: any[];
    warnings: any[];
  }> {
    // Get validation context from DRAFT
    const context = await ValidationService.getValidationContext(documentType);
    
    // Run validation (client-side engine)
    // This would typically happen on the client, but can also run server-side
    const result = await runValidationEngine(documentContent, context.rules);
    
    // Log validation result
    await ValidationService.logValidation({
      documentType,
      sourceType: 'intake_upload',
      validationPassed: result.passed,
      errors: result.errors,
      warnings: result.warnings,
      info: result.info,
      totalRulesChecked: context.rules.length,
      rulesApplied: context.rules.map(r => r.id),
      validationDurationMs: result.durationMs,
      clientVersion: '1.0.0',
      clientPlatform: 'server',
    });
    
    return result;
  }
}
```

---

## 🧪 **PHASE 4: TESTING**

### **4.1 Unit Tests**

**File:** `tenant-app/app/modules/draft/__tests__/rulesService.test.ts`

```typescript
import { describe, it, expect, beforeEach } from '@jest/globals';
import { RulesService } from '../services/rulesService';

describe('RulesService', () => {
  beforeEach(async () => {
    // Setup test database
    await setupTestDatabase();
  });

  describe('listRules', () => {
    it('should list all rules', async () => {
      const rules = await RulesService.listRules();
      expect(rules).toBeInstanceOf(Array);
    });

    it('should filter by document type', async () => {
      const rules = await RulesService.listRules({
        documentType: 'demand_letter',
      });
      expect(rules.every(r => r.document_type === 'demand_letter')).toBe(true);
    });
  });

  describe('createRule', () => {
    it('should create a new rule', async () => {
      const input = {
        rule_name: 'Test Rule',
        rule_description: 'Test description',
        rule_type: 'content_check',
        document_type: 'demand_letter',
        rule_config: { check_type: 'section_exists' },
        severity: 'error',
      };

      const rule = await RulesService.createRule(input);
      expect(rule.id).toBeDefined();
      expect(rule.rule_name).toBe('Test Rule');
    });
  });
});
```

---

### **4.2 Integration Tests**

**File:** `tenant-app/app/modules/draft/__tests__/integration.test.ts`

```typescript
import { describe, it, expect } from '@jest/globals';
import { RulesService } from '../services/rulesService';
import { ValidationService } from '../services/validationService';

describe('DRAFT Integration', () => {
  it('should create rule and use it for validation', async () => {
    // 1. Create a rule
    const rule = await RulesService.createRule({
      rule_name: 'Demand Amount Required',
      rule_type: 'required_field',
      document_type: 'demand_letter',
      rule_config: {
        field_name: 'Total Demand Amount',
        pattern: '\\$[0-9,]+',
        required: true,
      },
      severity: 'error',
    });

    // 2. Get validation context
    const context = await ValidationService.getValidationContext('demand_letter');
    expect(context.rules.some(r => r.id === rule.id)).toBe(true);

    // 3. Log validation result
    const historyEntry = await ValidationService.logValidation({
      documentType: 'demand_letter',
      sourceType: 'browser_extension',
      validationPassed: true,
      errors: [],
      warnings: [],
      info: [],
      totalRulesChecked: 1,
      rulesApplied: [rule.id],
      validationDurationMs: 100,
      clientVersion: '1.0.0',
      clientPlatform: 'chrome',
    });

    expect(historyEntry.id).toBeDefined();
  });
});
```

---

## 🚀 **PHASE 5: DEPLOYMENT**

### **5.1 Migration Script**

**File:** `migration/migrate-draft-to-tenant-app.sh`

```bash
#!/bin/bash

# ==========================================
# DRAFT Service Migration Script
# From: Separate Service → To: Tenant App
# ==========================================

set -e

echo "🚀 Starting DRAFT service migration..."

# 1. Create DRAFT schema in each tenant database
echo "📊 Creating DRAFT schema in tenant databases..."

psql -c "SELECT database_name FROM public.tenants WHERE is_active = true" | while read -r tenant_db; do
  echo "  - Creating schema in: $tenant_db"
  psql -d "$tenant_db" -f database/schemas/draft_per_tenant.sql
done

# 2. Seed starter templates for each tenant
echo "🌱 Seeding starter templates..."

psql -c "SELECT database_name, state FROM public.tenants WHERE is_active = true" | while read -r tenant_db state; do
  echo "  - Seeding templates for: $tenant_db (state: $state)"
  psql -d "$tenant_db" -c "SELECT seed_draft_templates_for_tenant('$tenant_db', '$state')"
done

# 3. Deploy Tenant App with DRAFT module
echo "🏗️  Deploying Tenant App (with DRAFT module)..."
cd tenant-app
npm run build
npm run deploy

# 4. Update client-side tools
echo "🔧 Updating client-side tools..."
cd ../client-tools
./update-sync-endpoint.sh

# 5. Decommission old DRAFT service
echo "🗑️  Decommissioning old DRAFT service..."
# (Manual step - keep service running for 30 days as backup)

echo "✅ Migration complete!"
echo ""
echo "Next steps:"
echo "  1. Test Tenant App DRAFT features"
echo "  2. Test client-side tools (Browser Extension, Desktop App, Word Add-In)"
echo "  3. Monitor for 7 days"
echo "  4. After 30 days: Decommission old DRAFT service"
```

---

### **5.2 Rollback Plan**

**If migration fails:**

```bash
#!/bin/bash

# Rollback Script

echo "⏪ Rolling back DRAFT migration..."

# 1. Point client-side tools back to old DRAFT service
cd client-tools
./rollback-sync-endpoint.sh

# 2. Remove DRAFT schema from tenant databases
psql -c "SELECT database_name FROM public.tenants" | while read -r tenant_db; do
  psql -d "$tenant_db" -c "DROP SCHEMA IF EXISTS draft CASCADE"
done

# 3. Re-enable old DRAFT service
# (Service should still be running for 30 days after migration)

echo "✅ Rollback complete"
```

---

## 📋 **MIGRATION CHECKLIST**

### **Pre-Migration:**
- [ ] Review architecture decision documents
- [ ] Backup all DRAFT service data
- [ ] Backup all tenant databases
- [ ] Test migration on staging environment
- [ ] Notify clients (if needed)

### **Phase 1: Database (Day 1)**
- [ ] Create DRAFT schema in tenant databases
- [ ] Seed starter templates for each tenant
- [ ] Verify schema creation
- [ ] Test database queries

### **Phase 2: Tenant App Module (Days 2-3)**
- [ ] Create DRAFT module structure
- [ ] Migrate business logic services
- [ ] Create API routes
- [ ] Create UI components
- [ ] Test DRAFT features in Tenant App

### **Phase 3: Integration (Day 4)**
- [ ] Update client-side tools (sync endpoint)
- [ ] Test Browser Extension
- [ ] Test Desktop App
- [ ] Test Word Add-In
- [ ] Update SaaS Admin (remove DRAFT management)
- [ ] Test INTAKE integration

### **Phase 4: Testing (Day 5)**
- [ ] Run unit tests
- [ ] Run integration tests
- [ ] Test end-to-end workflows
- [ ] Test email attachment validation
- [ ] Load testing

### **Phase 5: Deployment (Day 6)**
- [ ] Deploy to production
- [ ] Monitor for errors
- [ ] Verify client tools working
- [ ] Verify analytics logging
- [ ] Monitor for 7 days before decommissioning old service

### **Post-Migration:**
- [ ] Monitor for 30 days
- [ ] Decommission old DRAFT service
- [ ] Update documentation
- [ ] Archive old DRAFT codebase

---

## 📊 **SUCCESS METRICS**

**Technical Metrics:**
- ✅ All tenant databases have DRAFT schema
- ✅ All tenants have starter templates seeded
- ✅ Client-side tools syncing successfully
- ✅ Zero validation errors in logs
- ✅ API response times < 200ms (vs. previous network latency)

**Business Metrics:**
- ✅ No customer complaints
- ✅ Validation usage remains stable
- ✅ Customer satisfaction maintained

---

## 🎯 **FINAL NOTES**

### **What We Keep (100% Reusable):**
- ✅ Client-side tools (Browser Extension, Desktop App, Word Add-In)
- ✅ Validation engine (client-side JavaScript)
- ✅ Database schema design (adapted for per-tenant)
- ✅ Business logic (moved to Tenant App services)

### **What Changes:**
- 🔄 Location: FastAPI service → Tenant App module
- 🔄 Database: Centralized → Per-tenant
- 🔄 API: HTTP/REST → Internal function calls
- 🔄 Auth: API keys → Tenant App auth

### **Estimated Timeline:**
- **Day 1:** Database schema + seed scripts
- **Days 2-3:** Tenant App module (services, API, UI)
- **Day 4:** Integration (client tools, SaaS Admin, INTAKE)
- **Day 5:** Testing
- **Day 6:** Deployment + monitoring

**Total: 5-6 days** ✅

---

**Ready to begin implementation?**

**Next Step:** Create Phase 1 database schemas and seed scripts.

**Your approval to proceed:** [AWAITING]

