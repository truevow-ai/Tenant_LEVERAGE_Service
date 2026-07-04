\pset pager off

-- Check MN old SOL reference rule
SELECT rule_name, validator_config FROM draft.validation_rules WHERE rule_name = 'MN-SOL-541-05-PI-6YEAR';

-- Check LA repealed rule  
SELECT rule_name, validator_config FROM draft.validation_rules WHERE rule_name = 'LA-SOL-3492-PI-1YEAR-REPEALED';

-- Check SD negligence model conflict
SELECT rule_name, validator_config->>'negligence_model' as neg_model, validator_config->>'fault_threshold' as threshold
FROM draft.validation_rules 
WHERE jurisdiction_state = 'SD' AND specialization = 'slip_fall'
AND rule_name IN ('SD-SLIP-FALL-PURE-COMPARATIVE','SD-SLIP-FALL-COMPARATIVE-51-BAR');

-- Check WV negligence model conflict
SELECT rule_name, validator_config->>'negligence_model' as neg_model, validator_config->>'fault_threshold' as threshold
FROM draft.validation_rules 
WHERE jurisdiction_state = 'WV' AND specialization = 'slip_fall'
AND rule_name IN ('WV-SLIP-FALL-PURE-COMPARATIVE','WV-SLIP-FALL-MODIFIED-COMPARATIVE');

-- Check count of dog bite rules by state
SELECT jurisdiction_state, COUNT(*) as dog_bite_rules
FROM draft.validation_rules
WHERE rule_name LIKE '%-DOG-%' OR rule_name LIKE '%-DOG-BITE-%'
GROUP BY jurisdiction_state
ORDER BY jurisdiction_state;
