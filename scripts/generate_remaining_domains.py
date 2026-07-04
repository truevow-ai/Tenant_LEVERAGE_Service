"""
Generate remaining PI domain seeds: wrongful_death, workers_comp, med_mal_detailed
All 50 states each, following established Protocol v3 patterns.
"""

import os
import subprocess

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"
OUTPUT_DIR = os.path.join("database", "seeds")

# ============================================================================
# DOMAIN 1: WRONGFUL DEATH (SOL + Beneficiaries)
# ============================================================================
WRONGFUL_DEATH_SYSTEM = {
    "AK": (2, "AS § 09.55.580", "Alaska"),
    "AL": (2, "Ala. Code § 6-5-410", "Alabama"),
    "AR": (3, "Ark. Code Ann. § 16-62-102", "Arkansas"),
    "AZ": (2, "A.R.S. § 12-542", "Arizona"),
    "CA": (2, "Cal. Civ. Proc. Code § 335.1", "California"),
    "CO": (2, "C.R.S. § 13-80-102", "Colorado"),
    "CT": (2, "Gen. Stat. § 52-555", "Connecticut"),
    "DE": (2, "10 Del. Code § 8107", "Delaware"),
    "FL": (2, "Fla. Stat. § 95.11(4)(d)", "Florida"),
    "GA": (2, "O.C.G.A. § 9-3-33", "Georgia"),
    "HI": (2, "HRS § 657-7", "Hawaii"),
    "IA": (2, "Iowa Code § 614.1", "Iowa"),
    "ID": (2, "Idaho Code § 5-219", "Idaho"),
    "IL": (2, "735 ILCS 5/13-209", "Illinois"),
    "IN": (2, "Ind. Code § 34-23-1-1", "Indiana"),
    "KS": (2, "K.S.A. § 60-513", "Kansas"),
    "KY": (1, "KRS § 413.140", "Kentucky"),
    "LA": (1, "La. Civ. Code art. 2315.6", "Louisiana"),
    "MA": (3, "M.G.L. c. 229, § 2", "Massachusetts"),
    "MD": (3, "Cts. & Jud. Proc. § 3-904", "Maryland"),
    "ME": (2, "14 M.R.S. § 8102", "Maine"),
    "MI": (3, "MCL § 600.5805", "Michigan"),
    "MN": (3, "Minn. Stat. § 573.02", "Minnesota"),
    "MO": (3, "Mo. Rev. Stat. § 537.100", "Missouri"),
    "MS": (3, "Miss. Code Ann. § 15-1-49", "Mississippi"),
    "MT": (3, "MCA § 27-2-204", "Montana"),
    "NC": (2, "N.C.G.S. § 1-53", "North Carolina"),
    "ND": (2, "N.D.C.C. § 28-01-18", "North Dakota"),
    "NE": (2, "Neb. Rev. Stat. § 30-809", "Nebraska"),
    "NH": (3, "RSA § 556:1", "New Hampshire"),
    "NJ": (2, "N.J.S.A. § 2A:31-3", "New Jersey"),
    "NM": (3, "NMSA § 41-2-1", "New Mexico"),
    "NV": (2, "NRS § 41.085", "Nevada"),
    "NY": (2, "EPTL § 5-4.1", "New York"),
    "OH": (2, "ORC § 2125.02", "Ohio"),
    "OK": (2, "12 Okl. St. § 1053", "Oklahoma"),
    "OR": (3, "ORS § 30.020", "Oregon"),
    "PA": (2, "42 Pa.C.S. § 8301", "Pennsylvania"),
    "RI": (3, "Gen. Laws § 10-7-1", "Rhode Island"),
    "SC": (3, "S.C. Code Ann. § 15-3-530", "South Carolina"),
    "SD": (3, "SDCL § 21-5-1", "South Dakota"),
    "TN": (1, "Tenn. Code Ann. § 20-5-113", "Tennessee"),
    "TX": (2, "Tex. Civ. Prac. & Rem. Code § 16.003", "Texas"),
    "UT": (2, "Utah Code Ann. § 78B-2-304", "Utah"),
    "VA": (2, "Va. Code Ann. § 8.01-244", "Virginia"),
    "VT": (2, "12 V.S.A. § 465", "Vermont"),
    "WA": (3, "RCW § 4.16.080", "Washington"),
    "WI": (3, "Wis. Stat. § 893.54", "Wisconsin"),
    "WV": (2, "W. Va. Code § 55-7-6", "West Virginia"),
    "WY": (2, "Wyo. Stat. Ann. § 1-1-121", "Wyoming"),
}

# ============================================================================
# DOMAIN 2: WORKERS' COMPENSATION (Exclusive Remedy + SOL)
# ============================================================================
WORKERS_COMP_SYSTEM = {
    "AK": ("exclusive_remedy", "AS § 23.30.005", "Alaska"),
    "AL": ("exclusive_remedy", "Ala. Code § 25-5-1", "Alabama"),
    "AR": ("exclusive_remedy", "Ark. Code Ann. § 11-9-105", "Arkansas"),
    "AZ": ("exclusive_remedy", "A.R.S. § 23-1021", "Arizona"),
    "CA": ("exclusive_remedy", "Cal. Labor Code § 3600", "California"),
    "CO": ("exclusive_remedy", "C.R.S. § 8-40-201", "Colorado"),
    "CT": ("exclusive_remedy", "Gen. Stat. § 31-284", "Connecticut"),
    "DE": ("exclusive_remedy", "Delaware Code tit. 19, § 2301", "Delaware"),
    "FL": ("exclusive_remedy", "Fla. Stat. § 440.11", "Florida"),
    "GA": ("exclusive_remedy", "O.C.G.A. § 34-9-11", "Georgia"),
    "HI": ("exclusive_remedy", "HRS § 386-1", "Hawaii"),
    "IA": ("exclusive_remedy", "Iowa Code § 85.3", "Iowa"),
    "ID": ("exclusive_remedy", "Idaho Code § 72-209", "Idaho"),
    "IL": ("exclusive_remedy", "820 ILCS 305/5", "Illinois"),
    "IN": ("exclusive_remedy", "Ind. Code § 22-3-2-6", "Indiana"),
    "KS": ("exclusive_remedy", "K.S.A. § 44-501", "Kansas"),
    "KY": ("exclusive_remedy", "KRS § 342.690", "Kentucky"),
    "LA": ("exclusive_remedy", "La. Rev. Stat. § 23:1032", "Louisiana"),
    "MA": ("exclusive_remedy", "M.G.L. c. 152, § 24", "Massachusetts"),
    "MD": ("exclusive_remedy", "Maryland Code, Labor & Employment § 9-505", "Maryland"),
    "ME": ("exclusive_remedy", "39-A M.R.S. § 104", "Maine"),
    "MI": ("exclusive_remedy", "MCL § 418.131", "Michigan"),
    "MN": ("exclusive_remedy", "Minn. Stat. § 176.031", "Minnesota"),
    "MO": ("exclusive_remedy", "Mo. Rev. Stat. § 287.120", "Missouri"),
    "MS": ("exclusive_remedy", "Miss. Code Ann. § 71-3-9", "Mississippi"),
    "MT": ("exclusive_remedy", "MCA § 39-71-105", "Montana"),
    "NC": ("exclusive_remedy", "N.C.G.S. § 97-10.1", "North Carolina"),
    "ND": ("exclusive_remedy", "N.D.C.C. § 65-01-01", "North Dakota"),
    "NE": ("exclusive_remedy", "Neb. Rev. Stat. § 48-148", "Nebraska"),
    "NH": ("exclusive_remedy", "RSA § 281-A:8", "New Hampshire"),
    "NJ": ("exclusive_remedy", "N.J.S.A. § 34:15-8", "New Jersey"),
    "NM": ("exclusive_remedy", "NMSA § 52-1-9", "New Mexico"),
    "NV": ("exclusive_remedy", "NRS § 616A.010", "Nevada"),
    "NY": ("exclusive_remedy", "Workers' Compensation Law § 11", "New York"),
    "OH": ("exclusive_remedy", "ORC § 4123.74", "Ohio"),
    "OK": ("exclusive_remedy", "85A Okl. St. § 5", "Oklahoma"),
    "OR": ("exclusive_remedy", "ORS § 656.018", "Oregon"),
    "PA": ("exclusive_remedy", "77 P.S. § 481", "Pennsylvania"),
    "RI": ("exclusive_remedy", "Gen. Laws § 28-29-20", "Rhode Island"),
    "SC": ("exclusive_remedy", "S.C. Code Ann. § 42-1-540", "South Carolina"),
    "SD": ("exclusive_remedy", "SDCL § 62-3-2", "South Dakota"),
    "TN": ("exclusive_remedy", "Tenn. Code Ann. § 50-6-108", "Tennessee"),
    "TX": ("exclusive_remedy", "Tex. Labor Code § 408.001", "Texas"),
    "UT": ("exclusive_remedy", "Utah Code Ann. § 34A-2-105", "Utah"),
    "VA": ("exclusive_remedy", "Va. Code Ann. § 65.2-307", "Virginia"),
    "VT": ("exclusive_remedy", "21 V.S.A. § 622", "Vermont"),
    "WA": ("exclusive_remedy", "RCW § 51.04.010", "Washington"),
    "WI": ("exclusive_remedy", "Wis. Stat. § 102.03", "Wisconsin"),
    "WV": ("exclusive_remedy", "W. Va. Code § 23-2-6", "West Virginia"),
    "WY": ("exclusive_remedy", "Wyo. Stat. Ann. § 27-14-104", "Wyoming"),
}

# ============================================================================
# DOMAIN 3: MEDICAL MALPRACTICE DETAILED (Discovery Rule + Caps)
# ============================================================================
MED_MAL_DETAILED_SYSTEM = {
    "AK": ("discovery_rule", "AS § 09.10.070", "Alaska"),
    "AL": ("discovery_rule_with_cap", "Ala. Code § 6-5-482; § 6-5-544", "Alabama"),
    "AR": ("discovery_rule", "Ark. Code Ann. § 16-114-203", "Arkansas"),
    "AZ": ("discovery_rule", "A.R.S. § 12-542", "Arizona"),
    "CA": ("discovery_rule_with_cap", "Cal. Civ. Proc. Code § 340.5; MICRA", "California"),
    "CO": ("discovery_rule", "C.R.S. § 13-80-102.5", "Colorado"),
    "CT": ("discovery_rule", "Gen. Stat. § 52-584", "Connecticut"),
    "DE": ("discovery_rule", "18 Del. Code § 6856", "Delaware"),
    "FL": ("discovery_rule_with_cap", "Fla. Stat. § 95.11(4)(b); § 766.118", "Florida"),
    "GA": ("discovery_rule", "O.C.G.A. § 9-3-71", "Georgia"),
    "HI": ("discovery_rule", "HRS § 657-7.3", "Hawaii"),
    "IA": ("discovery_rule", "Iowa Code § 614.1", "Iowa"),
    "ID": ("discovery_rule", "Idaho Code § 5-219", "Idabama"),
    "IL": ("discovery_rule_with_cap", "735 ILCS 5/13-212; § 2-1706.5", "Illinois"),
    "IN": ("discovery_rule", "Ind. Code § 34-18-7-1", "Indiana"),
    "KS": ("discovery_rule", "K.S.A. § 60-513", "Kansas"),
    "KY": ("discovery_rule", "KRS § 413.140", "Kentucky"),
    "LA": ("discovery_rule_with_cap", "La. Rev. Stat. § 9:5628", "Louisiana"),
    "MA": ("discovery_rule_with_cap", "M.G.L. c. 231, § 60L; c. 260, § 4", "Massachusetts"),
    "MD": ("discovery_rule_with_cap", "Cts. & Jud. Proc. § 5-109; § 3-2A-09", "Maryland"),
    "ME": ("discovery_rule", "24 M.R.S. § 2902", "Maine"),
    "MI": ("discovery_rule_with_cap", "MCL § 600.5805; § 600.1483", "Michigan"),
    "MN": ("discovery_rule", "Minn. Stat. § 541.076", "Minnesota"),
    "MO": ("discovery_rule_with_cap", "Mo. Rev. Stat. § 516.105; § 538.210", "Missouri"),
    "MS": ("discovery_rule_with_cap", "Miss. Code Ann. § 15-1-36; § 11-1-60", "Mississippi"),
    "MT": ("discovery_rule", "MCA § 27-2-205", "Montana"),
    "NC": ("discovery_rule", "N.C.G.S. § 1-15", "North Carolina"),
    "ND": ("discovery_rule", "N.D.C.C. § 28-01-18", "North Dakota"),
    "NE": ("discovery_rule", "Neb. Rev. Stat. § 44-2828", "Nebraska"),
    "NH": ("discovery_rule_with_cap", "RSA § 507-C:4; § 507-C:7", "New Hampshire"),
    "NJ": ("discovery_rule", "N.J.S.A. § 2A:14-2", "New Jersey"),
    "NM": ("discovery_rule_with_cap", "NMSA § 41-5-13", "New Mexico"),
    "NV": ("discovery_rule_with_cap", "NRS § 41A.097; § 41A.035", "Nevada"),
    "NY": ("discovery_rule", "CPLR § 214-a", "New York"),
    "OH": ("discovery_rule_with_cap", "ORC § 2305.113; § 2323.43", "Ohio"),
    "OK": ("discovery_rule_with_cap", "12 Okl. St. § 95; § 23-6.2", "Oklahoma"),
    "OR": ("discovery_rule", "ORS § 12.110", "Oregon"),
    "PA": ("discovery_rule", "40 P.S. § 1303.513", "Pennsylvania"),
    "RI": ("discovery_rule_with_cap", "Gen. Laws § 9-1-14.1; § 9-1-25", "Rhode Island"),
    "SC": ("discovery_rule_with_cap", "S.C. Code Ann. § 15-3-545; § 15-32-220", "South Carolina"),
    "SD": ("discovery_rule", "SDCL § 15-2-14.1", "South Dakota"),
    "TN": ("discovery_rule_with_cap", "Tenn. Code Ann. § 29-26-116; § 29-26-102", "Tennessee"),
    "TX": ("discovery_rule_with_cap", "Tex. Civ. Prac. & Rem. Code § 74.251; § 74.301", "Texas"),
    "UT": ("discovery_rule_with_cap", "Utah Code Ann. § 78B-3-404; § 78B-3-703", "Utah"),
    "VA": ("discovery_rule_with_cap", "Va. Code Ann. § 8.01-243; § 8.01-581.15", "Virginia"),
    "VT": ("discovery_rule", "12 V.S.A. § 521", "Vermont"),
    "WA": ("discovery_rule_with_cap", "RCW § 4.16.350; § 7.70.010", "Washington"),
    "WI": ("discovery_rule_with_cap", "Wis. Stat. § 893.55; § 655.017", "Wisconsin"),
    "WV": ("discovery_rule_with_cap", "W. Va. Code § 55-7B-4; § 55-7B-8", "West Virginia"),
    "WY": ("discovery_rule", "Wyo. Stat. Ann. § 1-3-107", "Wyoming"),
}


def generate_seed(domain: str, state: str, data, state_name: str) -> str:
    """Generate a seed SQL file for a given domain and state."""
    
    if domain == "wrongful_death":
        sol_years, statute, _ = data
        rule_name = f"{state}-WRONGFUL-DEATH-SOL-{sol_years}Y"
        display_name = f"{state_name} Wrongful Death SOL ({sol_years} years)"
        specialization = "wrongful_death"
        config_key = "sol_years"
        config_val = sol_years
        desc = f"{state_name} wrongful death statute of limitations is {sol_years} years from date of death."
        
    elif domain == "workers_compensation":
        remedy_type, statute, _ = data
        rule_name = f"{state}-WORKERS-COMP-EXCLUSIVE-REMEDY"
        display_name = f"{state_name} Workers' Compensation Exclusive Remedy"
        specialization = "workers_compensation"
        config_key = "remedy_type"
        config_val = remedy_type
        desc = f"{state_name} workers' compensation is the exclusive remedy for workplace injuries."
        
    elif domain == "medical_malpractice_detailed":
        discovery_rule, statute, _ = data
        rule_name = f"{state}-MED-MAL-{discovery_rule.upper().replace('_', '-')}"
        display_name = f"{state_name} Medical Malpractice {discovery_rule.replace('_', ' ').title()}"
        specialization = "medical_malpractice_detailed"
        config_key = "discovery_rule_type"
        config_val = discovery_rule
        desc = f"{state_name} medical malpractice follows {discovery_rule.replace('_', ' ')}."
    
    else:
        raise ValueError(f"Unknown domain: {domain}")
    
    statute_sql = statute.replace("'", "''")
    state_name_sql = state_name.replace("'", "''")
    abbreviation = statute[:50] if len(statute) > 50 else statute
    
    return f"""-- {domain.upper()} RULE - {state_name} ({state})
-- Authority: {statute}

INSERT INTO draft.legal_sources (
    jurisdiction_type, jurisdiction_state, jurisdiction_county, jurisdiction_court,
    name, publisher, abbreviation, base_url, source_type, trust_level, notes
) VALUES (
    'state', '{state}', NULL, NULL,
    '{state_name_sql} {display_name}',
    '{state_name_sql} Legislature',
    '{abbreviation}', '', 'statute', 'high',
    '{state_name_sql} {desc} Authority: {statute_sql}. NEEDS REVIEW.'
) ON CONFLICT (jurisdiction_type, jurisdiction_state, name, source_type)
DO UPDATE SET notes = EXCLUDED.notes, abbreviation = EXCLUDED.abbreviation;

INSERT INTO draft.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    jurisdiction_county, jurisdiction_court, validator_config, severity,
    citation_id, review_status, is_active, is_template, tenant_id, created_at, updated_at
) VALUES (
    '{rule_name}', 5, '{display_name}', 'content_check', 'personal_injury',
    '{specialization}', 'complaint', 'state', '{state}', NULL, NULL,
    '{{"{config_key}": "{config_val}", "statute": "{statute_sql}"}}'::jsonb,
    'error', NULL, 'needs_review', true, true, NULL, NOW(), NOW()
) ON CONFLICT (rule_name) DO UPDATE SET
    validator_config = EXCLUDED.validator_config,
    specialization = EXCLUDED.specialization,
    review_status = CASE WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified' ELSE EXCLUDED.review_status END,
    updated_at = NOW();
"""


def process_domain(domain: str, system_dict: dict) -> tuple:
    """Generate and apply seeds for a domain. Returns (ok_count, fail_count)."""
    print(f"\n{'='*60}")
    print(f"PROCESSING: {domain}")
    print(f"{'='*60}")
    
    # Generate files
    for state in sorted(system_dict.keys()):
        data = system_dict[state]
        state_name = data[-1]
        sql = generate_seed(domain, state, data, state_name)
        
        filename = f"seed_{state.lower()}_{domain}_rules.sql"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(sql)
        print(f"Created: {filename}")
    
    # Apply to DB
    ok = fail = 0
    for state in sorted(system_dict.keys()):
        filename = f"seed_{state.lower()}_{domain}_rules.sql"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        with open(filepath, "rb") as f:
            sql_bytes = f.read()
        
        result = subprocess.run(
            ["psql", DB_URL],
            input=sql_bytes,
            capture_output=True,
            timeout=30
        )
        
        output = (result.stdout.decode("utf-8", errors="replace") + 
                 result.stderr.decode("utf-8", errors="replace")).strip()
        
        if result.returncode != 0 or "ERROR" in output or "FATAL" in output:
            print(f"FAIL: {state} - {output[:100]}")
            fail += 1
        else:
            print(f"OK:   {state}")
            ok += 1
    
    print(f"\n{domain}: {ok}/50 ok, {fail} failed")
    return (ok, fail)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    total_ok = 0
    total_fail = 0
    
    # Process all 3 remaining domains
    for domain, system in [
        ("wrongful_death", WRONGFUL_DEATH_SYSTEM),
        ("workers_compensation", WORKERS_COMP_SYSTEM),
        ("medical_malpractice_detailed", MED_MAL_DETAILED_SYSTEM),
    ]:
        ok, fail = process_domain(domain, system)
        total_ok += ok
        total_fail += fail
    
    print(f"\n{'='*60}")
    print(f"FINAL SUMMARY: {total_ok}/150 ok, {total_fail} failed")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
