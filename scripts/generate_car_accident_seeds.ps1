# Generate Car Accident Seed Files for All 50 States
# This script creates seed SQL files following Protocol v3 standards

$CarAccidentData = @{
    "AK" = @("pure_comparative", "", "AS § 09.17.060")
    "AL" = @("contributory", "", "Alabama common law")
    "AR" = @("modified_comparative_50", "", "Ark. Code Ann. § 16-64-122")
    "AZ" = @("pure_comparative", "", "A.R.S. § 12-2505")
    "CA" = @("pure_comparative", "", "Li v. Yellow Cab Co., 13 Cal.3d 804 (1975)")
    "CO" = @("modified_comparative_50", "", "C.R.S. § 13-21-111")
    "CT" = @("modified_comparative_50", "", "Gen. Stat. § 52-572h")
    "DE" = @("contributory", "", "Delaware common law")
    "FL" = @("pure_comparative", "", "Fla. Stat. § 768.81")
    "GA" = @("modified_comparative_50", "", "O.C.G.A. § 51-12-33")
    "HI" = @("modified_comparative_51", "", "HRS § 663-31")
    "IA" = @("modified_comparative_50", "", "Iowa Code § 668.3(1)")
    "ID" = @("modified_comparative_50", "", "Idaho Code § 6-801")
    "IL" = @("modified_comparative_50", "", "735 ILCS 5/2-1116")
    "IN" = @("modified_comparative_51", "", "Ind. Code § 34-51-2-6")
    "KS" = @("modified_comparative_50", "", "K.S.A. § 60-258a")
    "KY" = @("pure_comparative", "", "KRS § 411.182")
    "LA" = @("pure_comparative", "", "La. Civ. Code art. 2323")
    "MA" = @("modified_comparative_51", "", "M.G.L. c. 231, § 85")
    "MD" = @("contributory", "", "Maryland common law")
    "ME" = @("modified_comparative_50", "", "14 M.R.S. § 156")
    "MI" = @("modified_comparative_50", "", "MCL § 600.2959")
    "MN" = @("modified_comparative_50", "", "Minn. Stat. § 604.01")
    "MO" = @("pure_comparative", "", "Mo. Rev. Stat. § 537.060")
    "MS" = @("pure_comparative", "", "Miss. Code Ann. § 11-7-15")
    "MT" = @("modified_comparative_50", "", "MCA § 27-1-702")
    "NC" = @("contributory", "", "North Carolina common law")
    "ND" = @("modified_comparative_50", "", "N.D.C.C. § 32-03-21")
    "NE" = @("modified_comparative_50", "", "Neb. Rev. Stat. § 25-21,185.09")
    "NH" = @("modified_comparative_51", "", "RSA § 507:7-d")
    "NJ" = @("modified_comparative_50", "", "N.J.S.A. § 2A:15-5.1")
    "NM" = @("pure_comparative", "", "NMSA § 41-3A-1")
    "NV" = @("modified_comparative_50", "", "NRS § 41.141")
    "NY" = @("pure_comparative", "", "CPLR § 1411")
    "OH" = @("modified_comparative_50", "", "ORC § 2315.33")
    "OK" = @("modified_comparative_50", "", "12 Okl. St. § 13-2")
    "OR" = @("modified_comparative_50", "", "ORS § 31.600")
    "PA" = @("modified_comparative_51", "", "42 Pa.C.S. § 7102")
    "RI" = @("pure_comparative", "", "Gen. Laws § 9-20-0.1")
    "SC" = @("modified_comparative_51", "", "S.C. Code Ann. § 15-38-20")
    "SD" = @("modified_comparative_50", "", "SDCL § 15-1-1")
    "TN" = @("modified_comparative_50", "", "Tenn. Code Ann. § 20-1-119")
    "TX" = @("modified_comparative_51", "", "Tex. Civ. Prac. & Rem. Code § 33.001")
    "UT" = @("modified_comparative_50", "", "Utah Code Ann. § 78B-5-818")
    "VA" = @("contributory", "", "Virginia common law")
    "VT" = @("modified_comparative_51", "", "12 V.S.A. § 1079")
    "WA" = @("pure_comparative", "", "RCW § 4.22.005")
    "WI" = @("modified_comparative_51", "", "Wis. Stat. § 895.045")
    "WV" = @("modified_comparative_50", "", "W. Va. Code § 55-7-13a")
    "WY" = @("modified_comparative_50", "", "Wyo. Stat. Ann. § 1-1-109")
}

$StateNames = @{
    "AK" = "Alaska"; "AL" = "Alabama"; "AR" = "Arkansas"; "AZ" = "Arizona"
    "CA" = "California"; "CO" = "Colorado"; "CT" = "Connecticut"; "DE" = "Delaware"
    "FL" = "Florida"; "GA" = "Georgia"; "HI" = "Hawaii"; "IA" = "Iowa"; "ID" = "Idaho"
    "IL" = "Illinois"; "IN" = "Indiana"; "KS" = "Kansas"; "KY" = "Kentucky"
    "LA" = "Louisiana"; "MA" = "Massachusetts"; "MD" = "Maryland"; "ME" = "Maine"
    "MI" = "Michigan"; "MN" = "Minnesota"; "MO" = "Missouri"; "MS" = "Mississippi"
    "MT" = "Montana"; "NC" = "North Carolina"; "ND" = "North Dakota"; "NE" = "Nebraska"
    "NH" = "New Hampshire"; "NJ" = "New Jersey"; "NM" = "New Mexico"; "NV" = "Nevada"
    "NY" = "New York"; "OH" = "Ohio"; "OK" = "Oklahoma"; "OR" = "Oregon"
    "PA" = "Pennsylvania"; "RI" = "Rhode Island"; "SC" = "South Carolina"; "SD" = "South Dakota"
    "TN" = "Tennessee"; "TX" = "Texas"; "UT" = "Utah"; "VA" = "Virginia"
    "VT" = "Vermont"; "WA" = "Washington"; "WI" = "Wisconsin"; "WV" = "West Virginia"
    "WY" = "Wyoming"
}

$outputDir = "database\seeds"
if (!(Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

foreach ($state in $CarAccidentData.Keys) {
    $system = $CarAccidentData[$state][0]
    $threshold = $CarAccidentData[$state][1]
    $statute = $CarAccidentData[$state][2]
    $stateName = $StateNames[$state]
    
    # Create rule name based on system type
    $systemShort = $system -replace 'modified_comparative_', 'mod-comp-' -replace 'pure_comparative', 'pure-comp' -replace 'contributory', 'contrib'
    $ruleName = "$state-PI-CAR-ACCDT-$systemShort"
    $displayName = "$stateName ${system.Replace('_', ' ')} Rule"
    
    $sqlContent = @"
-- Car Accident Rules - $stateName ($state)
-- Negligence System: $system

INSERT INTO draft.validation_rules (
    id, rule_name, display_name, description, specialization, 
    document_type, level, is_active, validator_config, 
    depends_on_rule_ids, created_at, updated_at, review_status
) VALUES 
(
    gen_random_uuid(),
    '$ruleName',
    '$displayName',
    '$stateName follows a $system system for car accidents.',
    'car_accident',
    'all_documents',
    2,
    true,
    jsonb_build_object(
        'negligence_system', '$system',
"@
    
    if ($threshold) {
        $sqlContent += @"
        'no_fault_threshold', '$threshold',
"@
    }
    
    $sqlContent += @"
        'statute', '$statute'
    ),
    ARRAY[]::uuid[],
    NOW(),
    NOW(),
    'needs_review'
)
ON CONFLICT DO NOTHING;
"@
    
    $filePath = Join-Path $outputDir "seed_${state}_car_accident_rules.sql"
    Set-Content -Path $filePath -Value $sqlContent -Encoding UTF8
    Write-Host "Created: $filePath"
}

Write-Host "`nGenerated $($CarAccidentData.Count) car accident seed files"
