\pset pager off

-- Fix WV-SLIP-FALL-OPEN-OBVIOUS: wrong reference to "pure comparative"
UPDATE draft.validation_rules
SET validator_config = validator_config
    - 'wv_approach'
    || jsonb_build_object(
        'wv_approach', jsonb_build_object(
            'general_rule', 'Does not eliminate duty',
            'effect', 'Reduces recovery by fault percentage - MODIFIED comparative (51% bar per W.Va. Code § 55-7-13a)',
            'note', 'WV changed from pure to modified comparative in 2015'
        )
    )
WHERE rule_name = 'WV-SLIP-FALL-OPEN-OBVIOUS';

-- Fix WV-SLIP-FALL-CHECKLIST: wrong reference to "pure comparative"
UPDATE draft.validation_rules
SET validator_config = validator_config
    - 'pure_comparative_advantage'
    || jsonb_build_object(
        'modified_comparative_note', 'West Virginia MODIFIED comparative (51% bar per W.Va. Code § 55-7-13a, enacted 2015) - plaintiff can recover only if fault is 50% or less'
    )
WHERE rule_name = 'WV-SLIP-FALL-CHECKLIST';

-- Verify
SELECT rule_name, is_active, review_status 
FROM draft.validation_rules 
WHERE rule_name IN ('WV-SLIP-FALL-OPEN-OBVIOUS','WV-SLIP-FALL-CHECKLIST','WV-SLIP-FALL-PURE-COMPARATIVE','WV-SLIP-FALL-MODIFIED-COMPARATIVE');
