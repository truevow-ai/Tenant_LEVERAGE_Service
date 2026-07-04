-- Full SOL audit for all 50 states (slip_fall + med_mal)
-- Uses actual JSON field: statute_of_limitations

\echo '=== SLIP FALL SOL: ALL STATES ==='
SELECT 
    jurisdiction_state,
    rule_name,
    COALESCE(
        validator_config->>'statute_of_limitations',
        validator_config->>'sol_period',
        validator_config->>'sol_years'
    ) AS sol,
    COALESCE(
        validator_config->>'statute',
        validator_config->>'primary_statute'
    ) AS statute,
    review_status
FROM draft.validation_rules
WHERE specialization = 'slip_fall'
  AND rule_name LIKE '%-SOL%'
ORDER BY jurisdiction_state;

\echo ''
\echo '=== MED MAL SOL: ALL STATES ==='
SELECT 
    jurisdiction_state,
    rule_name,
    COALESCE(
        validator_config->>'statute_of_limitations',
        validator_config->>'sol_period',
        validator_config->>'sol_years'
    ) AS sol,
    COALESCE(
        validator_config->>'statute',
        validator_config->>'primary_statute'
    ) AS statute,
    review_status
FROM draft.validation_rules
WHERE specialization = 'medical_malpractice'
  AND rule_name LIKE '%-SOL%'
ORDER BY jurisdiction_state;

\echo ''
\echo '=== DOG BITE RULES: ALL STATES ==='
SELECT 
    jurisdiction_state,
    rule_name,
    validator_config->>'liability_model' AS liability_model,
    COALESCE(
        validator_config->>'statute',
        validator_config->>'primary_statute'
    ) AS statute,
    review_status
FROM draft.validation_rules
WHERE specialization = 'dog_bite'
ORDER BY jurisdiction_state;

\echo ''
\echo '=== DOCUMENT_VERIFIED RULES (need protocol v3 audit) ==='
SELECT 
    jurisdiction_state,
    specialization,
    rule_name,
    review_status
FROM draft.validation_rules
WHERE review_status = 'document_verified'
ORDER BY jurisdiction_state, specialization, rule_name;

\echo ''
\echo '=== COVERAGE COUNT PER STATE ==='
SELECT 
    jurisdiction_state,
    specialization,
    COUNT(*) as rule_count,
    STRING_AGG(DISTINCT review_status, ', ') as statuses
FROM draft.validation_rules
GROUP BY jurisdiction_state, specialization
ORDER BY jurisdiction_state, specialization;
