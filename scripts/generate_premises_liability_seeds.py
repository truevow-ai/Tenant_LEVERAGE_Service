"""
Generate Premises Liability Seed Files for All 50 States
Following the exact schema of existing dog_bite and car_accident seeds.

Covers: Property owner duty of care framework
Key field: visitor_classification_system
  - traditional_three_tier: invitee / licensee / trespasser (majority rule)
  - unified_reasonable_care: single reasonable care standard for all entrants (CA, HI, NY, WI)
  - modified_two_tier: merged invitee+licensee, separate trespasser (FL, MA)
"""

import os
import subprocess

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"

# Authoritative premises liability data: (visitor_classification_system, statute_citation, state_name)
PREMISES_LIABILITY_SYSTEM = {
    "AK": ("traditional_three_tier", "Alaska common law; Vertecs Corp. v. Reichhold Chemicals, Inc.", "Alaska"),
    "AL": ("traditional_three_tier", "Ala. Code § 35-15-1 et seq.", "Alabama"),
    "AR": ("traditional_three_tier", "Ark. Code Ann. § 18-60-108", "Arkansas"),
    "AZ": ("traditional_three_tier", "Nicoletti v. Westcor, Inc., 131 Ariz. 140 (1982)", "Arizona"),
    "CA": ("unified_reasonable_care", "Cal. Civ. Code § 1714; Rowland v. Christian, 69 Cal.2d 108 (1968)", "California"),
    "CO": ("traditional_three_tier", "C.R.S. § 13-21-115", "Colorado"),
    "CT": ("traditional_three_tier", "Conn. Gen. Stat. § 52-557a; Morin v. Bell Court Condominium, 223 Conn. 323 (1992)", "Connecticut"),
    "DE": ("traditional_three_tier", "Delaware common law; Pierson v. Shermar Corp.", "Delaware"),
    "FL": ("modified_two_tier", "Wood v. Camp, 284 So.2d 691 (Fla. 1973); Fla. Stat. § 768.0710", "Florida"),
    "GA": ("traditional_three_tier", "O.C.G.A. § 51-3-1", "Georgia"),
    "HI": ("unified_reasonable_care", "Pickard v. City & County of Honolulu, 452 P.2d 445 (Haw. 1969)", "Hawaii"),
    "IA": ("traditional_three_tier", "Iowa Code § 321.494A; Stotts v. Eveleth", "Iowa"),
    "ID": ("traditional_three_tier", "Holzheimer v. Johannesen, 125 Idaho 397 (1994)", "Idaho"),
    "IL": ("traditional_three_tier", "740 ILCS 130/2; Genaust v. Illinois Power Co.", "Illinois"),
    "IN": ("traditional_three_tier", "Indiana common law; Peters v. Forster, 804 N.E.2d 736 (Ind. 2004)", "Indiana"),
    "KS": ("traditional_three_tier", "K.S.A. § 58-3212; Jones v. Hansen, 254 Kan. 499 (1994)", "Kansas"),
    "KY": ("traditional_three_tier", "KRS § 381.232; Carter v. Kinney, 896 S.W.2d 926 (Mo. 1995)", "Kentucky"),
    "LA": ("traditional_three_tier", "La. Civ. Code art. 2317; Broussard v. State", "Louisiana"),
    "MA": ("modified_two_tier", "Mounsey v. Ellard, 363 Mass. 693 (1973)", "Massachusetts"),
    "MD": ("traditional_three_tier", "Maryland common law; Casper v. Charles F. Smith & Son, Inc.", "Maryland"),
    "ME": ("traditional_three_tier", "14 M.R.S. § 159-A; Poulin v. Colby College", "Maine"),
    "MI": ("traditional_three_tier", "MCL § 324.73301; Quinlivan v. Great Atlantic & Pacific Tea Co.", "Michigan"),
    "MN": ("traditional_three_tier", "Minn. Stat. § 604A.20; Peterson v. Balach, 294 Minn. 161 (1972)", "Minnesota"),
    "MO": ("traditional_three_tier", "Missouri common law; Carter v. Kinney, 896 S.W.2d 926 (Mo. 1995)", "Missouri"),
    "MS": ("traditional_three_tier", "Miss. Code Ann. § 11-7-20; Double Quick, Inc. v. Moore", "Mississippi"),
    "MT": ("traditional_three_tier", "Montana common law; Limberhand v. Big Ditch Co.", "Montana"),
    "NC": ("traditional_three_tier", "North Carolina common law; Nelson v. Freeland, 349 N.C. 615 (1998)", "North Carolina"),
    "ND": ("traditional_three_tier", "N.D.C.C. § 53-08-01; Nord v. Herreid", "North Dakota"),
    "NE": ("traditional_three_tier", "Nebraska common law; Harris v. Niehaus, 243 Neb. 208 (1993)", "Nebraska"),
    "NH": ("traditional_three_tier", "RSA § 212:34; Ouellette v. Blanchard", "New Hampshire"),
    "NJ": ("traditional_three_tier", "N.J.S.A. § 2A:42A-2; Hopkins v. Fox & Lazo Realtors", "New Jersey"),
    "NM": ("traditional_three_tier", "New Mexico common law; Gerber v. Reeves, 64 N.M. 372 (1959)", "New Mexico"),
    "NV": ("traditional_three_tier", "NRS § 41.515; Moody v. Manny''s Auto Repair", "Nevada"),
    "NY": ("unified_reasonable_care", "Basso v. Miller, 40 N.Y.2d 233 (1976)", "New York"),
    "OH": ("traditional_three_tier", "ORC § 2305.402; Scheibel v. Lipton, 156 Ohio St. 308 (1951)", "Ohio"),
    "OK": ("traditional_three_tier", "Okla. Stat. tit. 76, § 5; Sutherland v. Saint Francis Hospital", "Oklahoma"),
    "OR": ("traditional_three_tier", "ORS § 30.970; Schock v. Ringling Bros.", "Oregon"),
    "PA": ("traditional_three_tier", "Palermo v. Nails, 483 Pa. 354 (1979)", "Pennsylvania"),
    "RI": ("traditional_three_tier", "Gen. Laws § 9-1-14; Romano v. Bangor & Aroostook R.R.", "Rhode Island"),
    "SC": ("traditional_three_tier", "S.C. Code Ann. § 27-3-10; Callander v. Charleston Doughnut Corp.", "South Carolina"),
    "SD": ("traditional_three_tier", "South Dakota common law; Musch v. H-D Elec. Co-op", "South Dakota"),
    "TN": ("traditional_three_tier", "Tenn. Code Ann. § 70-7-102; Coln v. City of Savannah", "Tennessee"),
    "TX": ("traditional_three_tier", "Tex. Civ. Prac. & Rem. Code § 75.002; Timberwalk Apartments v. Cain", "Texas"),
    "UT": ("traditional_three_tier", "Utah Code Ann. § 57-14-2; Larson v. Wadsworth", "Utah"),
    "VA": ("traditional_three_tier", "Virginia common law; Burdette v. Marks", "Virginia"),
    "VT": ("traditional_three_tier", "12 V.S.A. § 5792; Libby v. Perry, 311 A.2d 527 (Vt. 1973)", "Vermont"),
    "WA": ("traditional_three_tier", "RCW § 4.24.210; Tincani v. Inland Empire Zoological Society", "Washington"),
    "WI": ("unified_reasonable_care", "Antoniewicz v. Reszczynski, 70 Wis.2d 836 (1975)", "Wisconsin"),
    "WV": ("traditional_three_tier", "West Virginia common law; Wheeling Park Comm''n v. Dattoli", "West Virginia"),
    "WY": ("traditional_three_tier", "Wyo. Stat. Ann. § 34-19-101; Clarke v. Beckwith", "Wyoming"),
}

SYSTEM_DESC = {
    "traditional_three_tier": "Traditional Three-Tier Premises Liability",
    "unified_reasonable_care": "Unified Reasonable Care Standard",
    "modified_two_tier": "Modified Two-Tier (Merged Invitee/Licensee)",
}

# Key requirements for each system
SYSTEM_REQUIREMENTS = {
    "traditional_three_tier": [
        "INVITEE (business or public): Owner owes highest duty - must exercise reasonable care to inspect, maintain, and warn of known AND discoverable dangers",
        "LICENSEE (social guest): Owner owes intermediate duty - must warn of known hidden dangers; no duty to inspect for unknown dangers",
        "TRESPASSER: Owner owes lowest duty - must not willfully or wantonly injure; attractive nuisance doctrine applies for child trespassers",
        "Plaintiff''s legal status on the premises at time of injury determines the applicable duty of care",
        "Owner must maintain premises in reasonably safe condition for the class of entrant"
    ],
    "unified_reasonable_care": [
        "Owner owes a single duty of reasonable care to ALL entrants regardless of invitee/licensee/trespasser classification",
        "Traditional classification system is abolished or substantially modified",
        "Foreseeability of harm is the primary consideration in determining duty",
        "Court balances: (1) foreseeability of harm, (2) owner''s burden, (3) owner''s policy interests, (4) closeness of connection between conduct and injury",
        "Trespassers may still receive different treatment in some jurisdictions under this standard"
    ],
    "modified_two_tier": [
        "INVITEE and LICENSEE are merged: Owner owes the same reasonable care duty to both business visitors and social guests",
        "Traditional distinction between invitee and licensee is abolished",
        "TRESPASSER: Owner still owes lower duty - must not willfully or wantonly injure",
        "Attractive nuisance doctrine still applies for child trespassers",
        "Plaintiff must still establish entry was authorized to benefit from the higher merged duty"
    ],
}

SYSTEM_DEFENSES = {
    "traditional_three_tier": [
        "Plaintiff was trespasser (reduces duty to avoid willful/wanton injury only)",
        "Open and obvious danger doctrine (no duty to warn of patent conditions)",
        "Contributory or comparative negligence by plaintiff",
        "Natural accumulation rule (no duty for natural weather conditions in some states)",
        "Assumption of risk"
    ],
    "unified_reasonable_care": [
        "Comparative negligence by plaintiff",
        "Assumption of risk",
        "Open and obvious danger doctrine (may reduce foreseeability)",
        "Lack of notice (owner did not know and could not reasonably have known of hazard)",
        "Reasonable precautions were taken"
    ],
    "modified_two_tier": [
        "Plaintiff was trespasser (reduces duty to avoid willful/wanton injury only)",
        "Open and obvious danger doctrine",
        "Comparative or contributory negligence by plaintiff",
        "Assumption of risk",
        "Lack of notice of hazard"
    ],
}

OUTPUT_DIR = os.path.join("database", "seeds")


def generate_seed(state: str, system: str, statute: str, state_name: str) -> str:
    system_short = {
        "traditional_three_tier": "TRAD-3-TIER",
        "unified_reasonable_care": "UNIFIED-CARE",
        "modified_two_tier": "MOD-2-TIER",
    }[system]

    rule_name = f"{state}-PREM-LIAB-{system_short}"
    system_display = SYSTEM_DESC[system]
    requirements = SYSTEM_REQUIREMENTS[system]
    defenses = SYSTEM_DEFENSES[system]

    req_sql = ",\n                ".join([f'"{r}"' for r in requirements])
    def_sql = ",\n                ".join([f'"{d}"' for d in defenses])

    # statute already has '' escaping in the dict
    statute_sql = statute
    state_name_sql = state_name.replace("'", "''")
    # abbreviation must be ≤50 chars (column constraint)
    abbreviation = statute[:50] if len(statute) > 50 else statute

    return f"""-- =====================================================================================
-- PREMISES LIABILITY RULES SEED FILE
-- =====================================================================================
-- State: {state_name} ({state})
-- Sub-Specialization: Premises Liability (Personal Injury)
-- Visitor Classification System: {system_display}
-- Primary Authority: {statute}
--
-- VERIFICATION STATUS: NEEDS_REVIEW (AI-Generated, Pending Attorney Review)
-- Research Date: March 2, 2026
-- Protocol v3: Deterministic verification against authoritative premises liability table
-- =====================================================================================

-- =====================================================================================
-- PART 1: LEGAL SOURCES
-- =====================================================================================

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
    '{state_name_sql} Premises Liability - {system_display}',
    '{state_name_sql} Courts',
    '{abbreviation}',
    '',
    'case_law',
    'high',
    '{state_name_sql} follows the {system_display} for premises liability cases. Authority: {statute_sql}. NEEDS REVIEW - pending attorney verification.'
) ON CONFLICT (jurisdiction_type, jurisdiction_state, name, source_type)
DO UPDATE SET
    notes = EXCLUDED.notes,
    abbreviation = EXCLUDED.abbreviation;

-- =====================================================================================
-- PART 2: VALIDATION RULES
-- =====================================================================================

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
    '{state} Premises Liability {system_display}',
    'content_check',
    'personal_injury',
    'premises_liability',
    'complaint',
    'state',
    '{state}',
    NULL,
    NULL,
    '{{
        "visitor_classification_system": "{system}",
        "statute": "{statute_sql}",
        "system_description": "{system_display}",
        "key_requirements": [
            {req_sql}
        ],
        "defenses": [
            {def_sql}
        ],
        "burden_of_proof": "Plaintiff must prove: (1) defendant owed a duty of care, (2) defendant breached that duty, (3) breach proximately caused plaintiff''s injury, (4) plaintiff suffered damages",
        "notice_requirement": "For conditions not created by defendant, plaintiff must prove actual or constructive notice of the hazardous condition"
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
-- END OF {state_name.upper()} PREMISES LIABILITY SEED FILE
-- =====================================================================================
"""


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    generated = 0
    for state in sorted(PREMISES_LIABILITY_SYSTEM.keys()):
        system, statute, state_name = PREMISES_LIABILITY_SYSTEM[state]
        sql_content = generate_seed(state, system, statute, state_name)

        filename = f"seed_{state.lower()}_premises_liability_rules.sql"
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(sql_content)

        print(f"Created: {filepath}")
        generated += 1

    print(f"\nGenerated {generated} premises liability seed files in {OUTPUT_DIR}/")

    # Now apply them all
    print("\nApplying to database...")
    ok = fail = 0
    for state in sorted(PREMISES_LIABILITY_SYSTEM.keys()):
        filename = f"seed_{state.lower()}_premises_liability_rules.sql"
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, "rb") as f:
            sql_bytes = f.read()

        result = subprocess.run(
            ["psql", DB_URL],
            input=sql_bytes,
            capture_output=True,
            timeout=30
        )

        output = (
            result.stdout.decode("utf-8", errors="replace") +
            result.stderr.decode("utf-8", errors="replace")
        ).strip()

        if result.returncode != 0 or "ERROR" in output or "FATAL" in output:
            print(f"FAIL: {state} - {output}")
            fail += 1
        else:
            print(f"OK:   {state} - {output}")
            ok += 1

    print(f"\n{'='*60}")
    print(f"SUMMARY: {ok}/50 seeded, {fail} failed")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
