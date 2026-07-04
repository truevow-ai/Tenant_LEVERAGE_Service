-- Check specializations + CA med_mal SOL + MT med_mal full config

\pset pager off

SELECT DISTINCT specialization FROM draft.validation_rules ORDER BY specialization;

SELECT validator_config->>'statute_of_limitations' as sol,
       validator_config->>'sol_period' as sol_period,
       validator_config->>'sol_years' as sol_years,
       validator_config
FROM draft.validation_rules
WHERE rule_name = 'CA-MED-MAL-SOL-3-YEARS';

SELECT rule_name, validator_config->>'statute_of_limitations' as sol, validator_config->>'statute' as statute
FROM draft.validation_rules
WHERE rule_name = 'MT-MED-MAL-SOL-2-YEARS';

SELECT rule_name, validator_config->>'statute_of_limitations' as sol, validator_config->>'statute' as statute
FROM draft.validation_rules
WHERE rule_name IN ('MI-SLIP-FALL-SOL-3-YEARS','MI-MED-MAL-SOL-2-YEARS');
