"""
Generate Car Accident Seed Files for All 50 States
Following the exact schema of existing dog_bite seeds.
"""

import os

# Authoritative data: (negligence_system, statute_citation)
CAR_ACCIDENT_DATA = {
    "AK": ("pure_comparative", "AS § 09.17.060", "Alaska"),
    "AL": ("contributory", "Alabama common law", "Alabama"),
    "AR": ("modified_comparative_50", "Ark. Code Ann. § 16-64-122", "Arkansas"),
    "AZ": ("pure_comparative", "A.R.S. § 12-2505", "Arizona"),
    "CA": ("pure_comparative", "Li v. Yellow Cab Co., 13 Cal.3d 804 (1975)", "California"),
    "CO": ("modified_comparative_50", "C.R.S. § 13-21-111", "Colorado"),
    "CT": ("modified_comparative_50", "Gen. Stat. § 52-572h", "Connecticut"),
    "DE": ("contributory", "Delaware common law", "Delaware"),
    "FL": ("pure_comparative", "Fla. Stat. § 768.81", "Florida"),
    "GA": ("modified_comparative_50", "O.C.G.A. § 51-12-33", "Georgia"),
    "HI": ("modified_comparative_51", "HRS § 663-31", "Hawaii"),
    "IA": ("modified_comparative_50", "Iowa Code § 668.3(1)", "Iowa"),
    "ID": ("modified_comparative_50", "Idaho Code § 6-801", "Idaho"),
    "IL": ("modified_comparative_50", "735 ILCS 5/2-1116", "Illinois"),
    "IN": ("modified_comparative_51", "Ind. Code § 34-51-2-6", "Indiana"),
    "KS": ("modified_comparative_50", "K.S.A. § 60-258a", "Kansas"),
    "KY": ("pure_comparative", "KRS § 411.182", "Kentucky"),
    "LA": ("pure_comparative", "La. Civ. Code art. 2323", "Louisiana"),
    "MA": ("modified_comparative_51", "M.G.L. c. 231, § 85", "Massachusetts"),
    "MD": ("contributory", "Maryland common law", "Maryland"),
    "ME": ("modified_comparative_50", "14 M.R.S. § 156", "Maine"),
    "MI": ("modified_comparative_50", "MCL § 600.2959", "Michigan"),
    "MN": ("modified_comparative_50", "Minn. Stat. § 604.01", "Minnesota"),
    "MO": ("pure_comparative", "Mo. Rev. Stat. § 537.060", "Missouri"),
    "MS": ("pure_comparative", "Miss. Code Ann. § 11-7-15", "Mississippi"),
    "MT": ("modified_comparative_50", "MCA § 27-1-702", "Montana"),
    "NC": ("contributory", "North Carolina common law", "North Carolina"),
    "ND": ("modified_comparative_50", "N.D.C.C. § 32-03-21", "North Dakota"),
    "NE": ("modified_comparative_50", "Neb. Rev. Stat. § 25-21,185.09", "Nebraska"),
    "NH": ("modified_comparative_51", "RSA § 507:7-d", "New Hampshire"),
    "NJ": ("modified_comparative_50", "N.J.S.A. § 2A:15-5.1", "New Jersey"),
    "NM": ("pure_comparative", "NMSA § 41-3A-1", "New Mexico"),
    "NV": ("modified_comparative_50", "NRS § 41.141", "Nevada"),
    "NY": ("pure_comparative", "CPLR § 1411", "New York"),
    "OH": ("modified_comparative_50", "ORC § 2315.33", "Ohio"),
    "OK": ("modified_comparative_50", "12 Okl. St. § 13-2", "Oklahoma"),
    "OR": ("modified_comparative_50", "ORS § 31.600", "Oregon"),
    "PA": ("modified_comparative_51", "42 Pa.C.S. § 7102", "Pennsylvania"),
    "RI": ("pure_comparative", "Gen. Laws § 9-20-0.1", "Rhode Island"),
    "SC": ("modified_comparative_51", "S.C. Code Ann. § 15-38-20", "South Carolina"),
    "SD": ("modified_comparative_50", "SDCL § 15-1-1", "South Dakota"),
    "TN": ("modified_comparative_50", "Tenn. Code Ann. § 20-1-119", "Tennessee"),
    "TX": ("modified_comparative_51", "Tex. Civ. Prac. & Rem. Code § 33.001", "Texas"),
    "UT": ("modified_comparative_50", "Utah Code Ann. § 78B-5-818", "Utah"),
    "VA": ("contributory", "Virginia common law", "Virginia"),
    "VT": ("modified_comparative_51", "12 V.S.A. § 1079", "Vermont"),
    "WA": ("pure_comparative", "RCW § 4.22.005", "Washington"),
    "WI": ("modified_comparative_51", "Wis. Stat. § 895.045", "Wisconsin"),
    "WV": ("modified_comparative_50", "W. Va. Code § 55-7-13a", "West Virginia"),
    "WY": ("modified_comparative_50", "Wyo. Stat. Ann. § 1-1-109", "Wyoming"),
}

# Human-readable system descriptions
SYSTEM_DESC = {
    "pure_comparative": "Pure Comparative Negligence",
    "modified_comparative_50": "Modified Comparative Negligence (50% Bar Rule)",
    "modified_comparative_51": "Modified Comparative Negligence (51% Bar Rule)",
    "contributory": "Contributory Negligence",
}

# Key legal requirements for each negligence system
# NOTE: Use '' (two single quotes) for any apostrophes since these go inside SQL single-quoted strings
SYSTEM_REQUIREMENTS = {
    "pure_comparative": [
        "Plaintiff can recover even if 99% at fault, but damages are reduced by plaintiff''s percentage of fault",
        "Damages are apportioned based on each party''s degree of fault",
        "No bar to recovery regardless of plaintiff''s percentage of fault",
        "Jury must allocate fault among all parties including plaintiff",
        "Net damages = total damages multiplied by (1 - plaintiff''s fault percentage)"
    ],
    "modified_comparative_50": [
        "Plaintiff can recover only if plaintiff''s fault is 50% or less",
        "If plaintiff is MORE than 50% at fault, plaintiff is completely barred from recovery",
        "If plaintiff is exactly 50% at fault, plaintiff may still recover in most states",
        "Damages reduced by plaintiff''s percentage of fault",
        "Jury must allocate fault; plaintiff''s recovery is zero if fault exceeds 50%"
    ],
    "modified_comparative_51": [
        "Plaintiff can recover only if plaintiff''s fault is 50% or less (i.e., less than defendant''s)",
        "If plaintiff is 51% or more at fault, plaintiff is completely barred from recovery",
        "Plaintiff must be less than 51% at fault to recover",
        "Damages reduced by plaintiff''s percentage of fault",
        "Jury must allocate fault; plaintiff barred if at or above 51% fault"
    ],
    "contributory": [
        "If plaintiff contributed ANY negligence to the accident, plaintiff is completely barred from recovery",
        "Even 1% fault by plaintiff bars all recovery",
        "Pure contributory negligence is one of the harshest standards in tort law",
        "Last clear chance doctrine may provide exception in some states",
        "Plaintiff must prove defendant''s negligence was the sole proximate cause"
    ],
}

# System-specific defenses
# NOTE: Use '' (two single quotes) for any apostrophes since these go inside SQL single-quoted strings
SYSTEM_DEFENSES = {
    "pure_comparative": [
        "Plaintiff''s own negligence (reduces damages proportionally)",
        "Assumption of risk",
        "Intervening/superseding cause",
        "Plaintiff violated traffic laws"
    ],
    "modified_comparative_50": [
        "Plaintiff''s comparative fault exceeding 50% (complete bar)",
        "Assumption of risk",
        "Intervening/superseding cause",
        "Plaintiff violated traffic laws"
    ],
    "modified_comparative_51": [
        "Plaintiff''s comparative fault at 51% or more (complete bar)",
        "Assumption of risk",
        "Intervening/superseding cause",
        "Plaintiff violated traffic laws"
    ],
    "contributory": [
        "Plaintiff''s any contributory negligence (complete bar)",
        "Assumption of risk",
        "Last clear chance (plaintiff counterargument)",
        "Intervening/superseding cause",
        "Plaintiff violated traffic laws"
    ],
}

OUTPUT_DIR = os.path.join("database", "seeds")


def generate_seed(state: str, system: str, statute: str, state_name: str) -> str:
    """Generate a complete seed SQL file for a state's car accident rules."""
    
    # Build the rule name
    system_short = {
        "pure_comparative": "PURE-COMP",
        "modified_comparative_50": "MOD-COMP-50",
        "modified_comparative_51": "MOD-COMP-51",
        "contributory": "CONTRIBUTORY",
    }[system]
    
    rule_name = f"{state}-PI-CAR-ACCDT-{system_short}"
    system_display = SYSTEM_DESC[system]
    requirements = SYSTEM_REQUIREMENTS[system]
    defenses = SYSTEM_DEFENSES[system]
    
    # Format requirements as SQL array
    req_sql = ",\n                ".join([f'"{r}"' for r in requirements])
    def_sql = ",\n                ".join([f'"{d}"' for d in defenses])
    
    # Escape single quotes for SQL
    statute_sql = statute.replace("'", "''")
    state_name_sql = state_name.replace("'", "''")
    
    return f"""-- =====================================================================================
-- CAR ACCIDENT NEGLIGENCE RULES SEED FILE
-- =====================================================================================
-- State: {state_name} ({state})
-- Sub-Specialization: Car Accident (Personal Injury)
-- Negligence System: {system_display}
-- Primary Authority: {statute}
-- 
-- VERIFICATION STATUS: NEEDS_REVIEW (AI-Generated, Pending Attorney Review)
-- Research Date: March 2, 2026
-- Protocol v3: Deterministic verification against authoritative negligence table
-- =====================================================================================

-- =====================================================================================
-- PART 1: LEGAL SOURCES
-- =====================================================================================

-- Source: {state_name} Negligence System for Auto Accidents
INSERT INTO draft.legal_sources (
    jurisdiction_type,
    jurisdiction_state,
    jurisdiction_county,
    jurisdiction_court,
    name,
    publisher,
    abbreviation,
    base_url,
    source_type,
    trust_level,
    notes
) VALUES (
    'state',
    '{state}',
    NULL,
    NULL,
    '{state_name_sql} Car Accident Negligence System - {system_display}',
    '{state_name_sql} Legislature',
    '{statute_sql}',
    '',
    'statute',
    'high',
    '{state_name_sql} follows the {system_display} system for determining fault in car accident cases. Citation: {statute_sql}. NEEDS REVIEW.'
) ON CONFLICT (jurisdiction_type, jurisdiction_state, name, source_type)
DO UPDATE SET
    notes = EXCLUDED.notes,
    abbreviation = EXCLUDED.abbreviation;

-- =====================================================================================
-- PART 2: VALIDATION RULES
-- =====================================================================================

-- Rule: {state_name} Car Accident Negligence System
INSERT INTO draft.validation_rules (
    rule_name,
    validator_level,
    validator_name,
    validator_type,
    practice_area,
    specialization,
    document_type,
    jurisdiction_scope,
    jurisdiction_state,
    jurisdiction_county,
    jurisdiction_court,
    validator_config,
    severity,
    citation_id,
    review_status,
    is_active,
    is_template,
    tenant_id,
    created_at,
    updated_at
) VALUES (
    '{rule_name}',
    5,
    '{state} Car Accident {system_display}',
    'content_check',
    'personal_injury',
    'car_accident',
    'complaint',
    'state',
    '{state}',
    NULL,
    NULL,
    '{{
        "negligence_system": "{system}",
        "statute": "{statute_sql}",
        "system_description": "{system_display}",
        "key_requirements": [
            {req_sql}
        ],
        "defenses": [
            {def_sql}
        ],
        "burden_of_proof": "Plaintiff must prove defendant''s negligence proximately caused damages",
        "damages": "Economic (medical bills, lost wages, property damage) + Non-economic (pain and suffering) + Punitive (in egregious cases)"
    }}'::jsonb,
    'error',
    NULL,
    'needs_review',
    true,
    true,
    NULL,
    NOW(),
    NOW()
) ON CONFLICT (rule_name) DO UPDATE SET
    validator_config = EXCLUDED.validator_config,
    specialization = EXCLUDED.specialization,
    review_status = CASE
        WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified'
        ELSE EXCLUDED.review_status
    END,
    updated_at = NOW();

-- =====================================================================================
-- END OF {state_name.upper()} CAR ACCIDENT RULES SEED FILE
-- =====================================================================================
"""


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    generated = 0
    for state in sorted(CAR_ACCIDENT_DATA.keys()):
        system, statute, state_name = CAR_ACCIDENT_DATA[state]
        
        sql_content = generate_seed(state, system, statute, state_name)
        
        # Use lowercase state code for filename (matches dog_bite convention)
        filename = f"seed_{state.lower()}_car_accident_rules.sql"
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(sql_content)
        
        print(f"Created: {filepath}")
        generated += 1
    
    print(f"\nGenerated {generated} car accident seed files in {OUTPUT_DIR}/")


if __name__ == "__main__":
    main()
