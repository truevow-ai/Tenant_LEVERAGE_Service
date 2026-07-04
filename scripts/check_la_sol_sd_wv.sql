\pset pager off

-- Check LA slip_fall and med_mal SOL rules for 2024 update
SELECT rule_name, is_active, review_status, validator_config 
FROM draft.validation_rules 
WHERE rule_name IN ('LA-SLIP-FALL-SOL-1-YEAR', 'LA-MED-MAL-SOL-1-YEAR', 'LA-SOL-3493-1-PI-2YEAR');

-- Check SD pure comparative rule content and active status
SELECT rule_name, is_active, review_status,
       validator_config->>'negligence_model' as neg_model,
       validator_config->>'statute' as statute,
       validator_config->>'effective_date' as eff_date,
       validator_config->>'note' as note
FROM draft.validation_rules 
WHERE rule_name IN ('SD-SLIP-FALL-PURE-COMPARATIVE','SD-SLIP-FALL-COMPARATIVE-51-BAR');

-- Check WV pure comparative rule content and active status
SELECT rule_name, is_active, review_status,
       validator_config->>'negligence_model' as neg_model,
       validator_config->>'statute' as statute,
       validator_config->>'effective_date' as eff_date,
       validator_config->>'note' as note
FROM draft.validation_rules 
WHERE rule_name IN ('WV-SLIP-FALL-PURE-COMPARATIVE','WV-SLIP-FALL-MODIFIED-COMPARATIVE');
