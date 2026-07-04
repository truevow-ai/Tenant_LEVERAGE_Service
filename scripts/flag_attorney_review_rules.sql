\pset pager off
\pset format aligned
\pset border 2

-- ============================================================
-- Protocol V3 Final Attorney-Flag Pass
-- Flags NV-MED-MAL, PA-MED-MAL, LA-MED-MAL in DB as needs_review
-- so live DB state matches the attorney spot-check package
-- ============================================================

-- 1) NV-MED-MAL-SOL-2-YEARS
--    NRS 41A.097 amended by AB 404 (2023): now 2yr discovery, 3yr repose
--    Prior law was 1yr. The sol_period=2yr may be correct post-AB 404
--    but must be attorney-confirmed since self-attested statute_verified=true
UPDATE draft.validation_rules
SET
    review_status = 'needs_review',
    validator_config = validator_config
        - 'protocol_v3_flag'
        || jsonb_build_object(
            'protocol_v3_flag', jsonb_build_object(
                'flagged_by',        'protocol_v3_dual_pass',
                'flag_date',         '2026-03-02',
                'pass1_result',      'INCONCLUSIVE - NRS 41A.097 amended by AB 404 (2023). Seed claims 2yr from discovery + 3yr repose. Pre-2023 was 1yr. Need attorney confirmation that AB 404 changed SOL to 2yr from discovery.',
                'pass2_result',      'INCONCLUSIVE - AB 404 (2023) appears to extend SOL from 1yr to 2yr for injuries on/after Oct 1 2023. Corroboration limited to secondary sources. Primary statute text not independently verified.',
                'attorney_question', 'Confirm NRS 41A.097 post-AB 404 (2023): is SOL 2yr from discovery with 3yr absolute repose? Confirm effective date Oct 1 2023. If correct, update statute_verified=true and move to document_verified.',
                'priority',          'HIGH'
            )
        ),
    updated_at = NOW()
WHERE rule_name = 'NV-MED-MAL-SOL-2-YEARS';

-- 2) PA-MED-MAL-SOL-2-YEARS
--    Primary statute field cites 42 Pa.C.S. 5524(2) (general PI)
--    PA med mal governed by MCARE Act 40 P.S. 1303.513
--    SOL period (2yr) likely correct but statute citation may be wrong
UPDATE draft.validation_rules
SET
    review_status = 'needs_review',
    validator_config = validator_config
        - 'protocol_v3_flag'
        || jsonb_build_object(
            'protocol_v3_flag', jsonb_build_object(
                'flagged_by',        'protocol_v3_dual_pass',
                'flag_date',         '2026-03-02',
                'pass1_result',      'INCONCLUSIVE - Primary statute field = 42 Pa.C.S. 5524(2) (general PI). PA med-mal has specific MCARE Act (40 P.S. 1303.513). Sources array includes 1303.513 but primary citation is wrong statute.',
                'pass2_result',      'INCONCLUSIVE - MCARE Act (Act 13 of 2002) at 40 P.S. 1303.513 governs health care liability. 7yr repose is also from 1303.513, not 5524. The 2yr period is correct but primary statute citation should be 1303.513.',
                'attorney_question', 'Confirm whether 40 P.S. 1303.513 (MCARE Act) is the correct primary citation for PA med-mal SOL (not 42 Pa.C.S. 5524). If yes, update primary statute field. Confirm 2yr period and 7yr repose are correct under MCARE Act.',
                'priority',          'HIGH'
            )
        ),
    updated_at = NOW()
WHERE rule_name = 'PA-MED-MAL-SOL-2-YEARS';

-- 3) LA-MED-MAL-SOL-1-YEAR
--    Louisiana Acts 2024, No. 423 repealed Art. 3492 (general 1yr delictual).
--    Med-mal uses La. RS 9:5628 (1yr discovery / 3yr repose).
--    9:5628 is a Revised Statute (not Civil Code) -- may be unaffected by Acts 2024
--    but must be confirmed by reading Acts 2024 No. 423 scope
UPDATE draft.validation_rules
SET
    review_status = 'needs_review',
    validator_config = validator_config
        - 'protocol_v3_flag'
        || jsonb_build_object(
            'protocol_v3_flag', jsonb_build_object(
                'flagged_by',        'protocol_v3_dual_pass',
                'flag_date',         '2026-03-02',
                'pass1_result',      'INCONCLUSIVE - Louisiana Acts 2024, No. 423 repealed La. C.C. Art. 3492 (general 1yr delictual). Med-mal rule uses La. RS 9:5628 (1yr from discovery, 3yr repose). Acts 2024 may only affect Civil Code prescription (Art. 3492), not RS 9:5628.',
                'pass2_result',      'INCONCLUSIVE - RS 9:5628 is a Revised Statute in Title 9 (Civil Code Ancillaries), distinct from La. Civil Code. Acts 2024 No. 423 amended the Civil Code directly. Whether it also amended or supersedes 9:5628 requires reading the actual Act text.',
                'attorney_question', 'Confirm whether La. Acts 2024, No. 423 affects La. RS 9:5628 (med-mal SOL). If 9:5628 is unaffected, LA-MED-MAL-SOL-1-YEAR (1yr discovery / 3yr repose) remains correct. If affected, new period may be 2yr under Art. 3493.11.',
                'priority',          'URGENT',
                'related_change',    'LA-SLIP-FALL-SOL-1-YEAR: Art. 3492 repealed 2024-07-01; now needs_review with transitional notice'
            )
        ),
    updated_at = NOW()
WHERE rule_name = 'LA-MED-MAL-SOL-1-YEAR';

-- ============================================================
-- VERIFICATION: Full needs_review list post all fixes
-- ============================================================
SELECT
    rule_name,
    jurisdiction_state AS state,
    specialization     AS spec,
    is_active,
    review_status,
    CASE
        WHEN validator_config ? 'protocol_v3_flag'  THEN 'flagged'
        WHEN validator_config ? 'law_change_notice' THEN 'law_change'
        WHEN validator_config ? 'DEACTIVATED_reason' THEN 'deactivated'
        WHEN validator_config ? 'error_corrected'   THEN 'corrected'
        ELSE 'other'
    END AS flag_type
FROM draft.validation_rules
WHERE review_status = 'needs_review'
ORDER BY is_active DESC, jurisdiction_state, specialization, rule_name;

-- ============================================================
-- FINAL COUNTS BY review_status
-- ============================================================
SELECT
    review_status,
    COUNT(*)                                           AS rule_count,
    COUNT(*) FILTER (WHERE is_active = true)           AS active,
    COUNT(*) FILTER (WHERE is_active = false)          AS inactive
FROM draft.validation_rules
GROUP BY review_status
ORDER BY review_status;
