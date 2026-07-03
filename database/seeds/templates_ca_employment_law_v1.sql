
-- v1.0 Global Rule Templates: California Employment Law
-- Published by SaaS Admin → LEVERAGE inherits via tenancy_id
-- Template Inheritance Model: is_template=true, tenant_id=NULL

INSERT INTO leverage.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, tenant_id, created_at, updated_at
) VALUES
-- 1. Employment Discrimination (FEHA)
(
    'TMPL-CA-EMPLOYMENT-DISCRIMINATION', 5, 'CA Employment - Employment Discrimination', 'content_check', 'employment',
    'employment_discrimination', 'general', 'state', 'CA',
    '{"state_agency": "DFEH", "state_law_name": "FEHA", "statutory_citation": "Cal. Gov. Code \u00a7 12940", "authority_level": "hard_rule"}'::jsonb,
    'error', 'document_verified', true, true, NULL, NOW(), NOW()
),
-- 2. FMLA / Leave Laws (CFRA + PFL)
(
    'TMPL-CA-EMPLOYMENT-FMLA-STATE', 5, 'CA Employment - FMLA Leave', 'content_check', 'employment',
    'fmla_state', 'general', 'state', 'CA',
    '{"leave_law_name": "CFRA + PFL", "paid_leave_available": true, "max_weeks": 12, "statutory_citation": "Cal. Gov. Code \u00a7 12945.2; UI Code \u00a7 3301", "authority_level": "hard_rule"}'::jsonb,
    'error', 'document_verified', true, true, NULL, NOW(), NOW()
),
-- 3. Wage Theft / Wage & Hour (Labor Code)
(
    'TMPL-CA-EMPLOYMENT-WAGE-THEFT', 5, 'CA Employment - Wage Theft', 'content_check', 'employment',
    'wage_theft', 'general', 'state', 'CA',
    '{"state_min_wage_usd": 17.0, "overtime_statute": "Cal. Lab. Code \u00a7 510", "statutory_citation": "Cal. Lab. Code \u00a7 1182.12", "authority_level": "hard_rule"}'::jsonb,
    'error', 'document_verified', true, true, NULL, NOW(), NOW()
),
-- 4. Workers Compensation
(
    'TMPL-CA-EMPLOYMENT-WORKERS-COMP', 5, 'CA Employment - Workers Comp', 'content_check', 'employment',
    'workers_comp_employment', 'general', 'state', 'CA',
    '{"wc_system_type": "private_only", "exclusive_remedy": true, "statutory_citation": "Cal. Lab. Code \u00a7 3600", "authority_level": "hard_rule"}'::jsonb,
    'error', 'document_verified', true, true, NULL, NOW(), NOW()
),
-- 5. Wrongful Termination
(
    'TMPL-CA-EMPLOYMENT-WRONGFUL-TERMINATION', 5, 'CA Employment - Wrongful Termination', 'content_check', 'employment',
    'wrongful_termination', 'general', 'state', 'CA',
    '{"at_will_rule": "at_will", "public_policy_exception": true, "implied_contract_exception": true, "statutory_citation": "Cal. Lab. Code \u00a7 2922; Tameny v. Atlantic Richfield, 27 Cal.3d 167 (1980)", "authority_level": "hard_rule"}'::jsonb,
    'error', 'document_verified', true, true, NULL, NOW(), NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    is_template        = true,
    tenant_id          = NULL,
    review_status      = 'document_verified',
    validator_config   = EXCLUDED.validator_config,
    updated_at         = NOW();

-- Also create 4 Level-2 universal employment law templates (CA-specific)
INSERT INTO leverage.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, tenant_id, created_at, updated_at
) VALUES
-- Universal employment: Statute of Limitations check
(
    'TMPL-CA-EMPLOYMENT-SOL', 2, 'CA Employment - Statute of Limitations', 'content_check', 'employment',
    NULL, 'general', 'state', 'CA',
    '{"sol_years": 2, "sol_type": "administrative_exhaustion", "dfeh_filing_deadline_days": 365, "eeoc_cross_filing_days": 300, "statutory_citation": "Cal. Gov. Code \u00a7 12960; 42 U.S.C. \u00a7 2000e-5(e)", "authority_level": "hard_rule"}'::jsonb,
    'error', 'document_verified', true, true, NULL, NOW(), NOW()
),
-- Universal employment: Attorney review required
(
    'TMPL-CA-EMPLOYMENT-ATTORNEY-REVIEW', 2, 'CA Employment - Attorney Review Required', 'content_check', 'employment',
    NULL, 'general', 'state', 'CA',
    '{"requires_attorney_review": true, "reason": "California employment law claims require FEHA/DFEH exhaustion analysis", "statutory_citation": "Cal. Gov. Code \u00a7 12960", "authority_level": "hard_rule"}'::jsonb,
    'warning', 'document_verified', true, true, NULL, NOW(), NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    is_template        = true,
    tenant_id          = NULL,
    review_status      = 'document_verified',
    validator_config   = EXCLUDED.validator_config,
    updated_at         = NOW();
