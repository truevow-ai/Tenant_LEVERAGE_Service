"""
Generate Criminal Defense domain seeds for all 50 US states.
Covers: felony_classes, misdemeanor_classes, speedy_trial_rights, bail_standards
"""
import os
import subprocess
import json
from datetime import datetime, timezone

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"
OUTPUT_DIR = os.path.join("database", "seeds")

# Felony Classification Systems by State
FELONY_SYSTEM = {
    "AK": ("class_a_b_c", "Alaska Stat. § 11.81.250"),
    "AL": ("class_a_b_c_d", "Ala. Code § 13A-5-6"),
    "AR": ("class_a_b_c_d_y", "Ark. Code Ann. § 5-4-401"),
    "AZ": ("class_1_2_3_4_5_6", "A.R.S. § 13-601"),
    "CA": ("no_classes", "Cal. Penal Code § 17"),  # Uses straight penalties
    "CO": ("class_1_2_3_4_5_6", "C.R.S. § 18-1.3-401"),
    "CT": ("class_a_b_c_d", "Conn. Gen. Stat. § 53a-25"),
    "DE": ("class_a_b_c_d_e_f_g", "11 Del. Code § 4205"),
    "FL": ("capital_life_first_second_third", "Fla. Stat. § 775.081"),
    "GA": ("no_classes", "O.C.G.A. § 16-1-3"),  # Uses straight penalties
    "HI": ("class_a_b_c", "HRS § 706-620"),
    "IA": ("class_a_b_c_d", "Iowa Code § 902.1"),
    "ID": ("no_classes", "Idaho Code § 18-112"),
    "IL": ("class_x_1_2_3_4", "730 ILCS 5/5-4.5-10"),
    "IN": ("class_a_b_c_d", "Ind. Code § 35-50-2-4"),
    "KS": ("severity_level_1_2_3_4_5_6_7_8_9_10", "K.S.A. § 21-6801"),
    "KY": ("class_a_b_c_d", "KRS § 532.020"),
    "LA": ("no_classes", "La. Rev. Stat. § 14:2"),
    "MA": ("no_classes", "Mass. Gen. Laws ch. 274, § 1"),
    "MD": ("no_classes", "Md. Code, Crim. Law § 1-101"),
    "ME": ("class_a_b_c", "17-A M.R.S. § 1252"),
    "MI": ("class_a_b_c_d_e_f_g_h", "MCL 750.7-750.14"),
    "MN": ("no_classes", "Minn. Stat. § 609.02"),
    "MO": ("class_a_b_c_d", "V.A.M.S. § 556.016"),
    "MS": ("no_classes", "Miss. Code Ann. § 97-3-1"),
    "MT": ("no_classes", "MCA § 45-2-101"),
    "NC": ("class_a_b_c_d_e_f_g_h_I", "N.C. Gen. Stat. § 14-2"),
    "ND": ("class_aa_a_b_c", "N.D. Cent. Code § 12.1-32-01"),
    "NE": ("class_i_ii_iii_iiia_iv", "Neb. Rev. Stat. § 28-105"),
    "NH": ("class_a_b", "RSA 625:9"),
    "NJ": ("first_second_third_fourth", "N.J.S.A. 2C:43-1"),
    "NM": ("capital_first_second_third_fourth", "NMSA 1978, § 31-18-15"),
    "NV": ("class_a_b_c_d_e", "NRS 193.130"),
    "NY": ("class_a1_a2_b_c_d_e", "Penal Law § 55.05"),
    "OH": ("first_second_third_fourth_fifth", "Ohio Rev. Code § 2909.13"),
    "OK": ("no_classes", "21 O.S. § 9"),
    "OR": ("class_a_b_c_unclassified", "ORS 161.525"),
    "PA": ("first_second_third", "18 Pa.C.S. § 106"),
    "RI": ("no_classes", "R.I. Gen. Laws § 11-1-2"),
    "SC": ("class_a_b_c_d_e_f", "S.C. Code § 16-1-20"),
    "SD": ("class_a_b_c", "SDCL 22-6-1"),
    "TN": ("class_a_b_c_d_e", "Tenn. Code Ann. § 40-35-111"),
    "TX": ("capital_first_second_third_state_jail", "Tex. Penal Code § 12.04"),
    "UT": ("capital_first_second_third_degree", "Utah Code § 76-3-103"),
    "VA": ("class_1_2_3_4_5_6", "Va. Code § 18.2-9"),
    "VT": ("no_classes", "13 V.S.A. § 1"),
    "WA": ("class_a_b_c", "RCW 9A.20.021"),
    "WI": ("class_a_b_c_d_e_f_g_h_i", "Wis. Stat. § 939.50"),
    "WV": ("no_classes", "W. Va. Code § 61-11-1"),
    "WY": ("no_classes", "Wyo. Stat. § 6-10-101"),
}

# Speedy Trial Rights (days)
SPEEDY_TRIAL_SYSTEM = {
    "AK": (120, "Alaska R. Crim. P. 45(a)"),
    "AL": (90, "Ala. R. Crim. P. 8.1"),
    "AR": (90, "Ark. R. Crim. P. 28.1"),
    "AZ": (150, "A.R.S. § 13-1492"),
    "CA": (60, "Cal. Penal Code § 1382"),
    "CO": (90, "C.R.S. § 18-1-405"),
    "CT": (30, "Conn. Gen. Stat. § 54-82m"),
    "DE": (120, "Del. Super. Ct. Crim. R. 48"),
    "FL": (90, "Fla. R. Crim. P. 3.191"),
    "GA": (0, "O.C.G.A. § 17-7-170"),  # 2 court terms (variable)
    "HI": (90, "HRS § 806-62"),
    "IA": (90, "Iowa R. Crim. P. 2.18"),
    "ID": (90, "Idaho R. Crim. P. 48"),
    "IL": (120, "725 ILCS 5/103-5"),
    "IN": (90, "Ind. R. Crim. P. 4(B)"),
    "KS": (90, "K.S.A. § 22-3402"),
    "KY": (60, "KRS § 500.110"),
    "LA": (120, "La. Code Crim. Proc. Art. 578"),
    "MA": (0, "Mass. R. Crim. P. 36"),  # 12 months (variable)
    "MD": (180, "Md. R. 4-271"),
    "ME": (90, "M.R. Crim. P. 48A"),
    "MI": (180, "MCL 768.1"),
    "MN": (60, "Minn. R. Crim. P. 11.09"),
    "MO": (180, "Mo. R. Crim. P. 24.01"),
    "MS": (270, "Miss. R. Crim. P. 12.01"),
    "MT": (90, "MCA § 46-13-111"),
    "NC": (90, "N.C. Gen. Stat. § 15A-954"),
    "ND": (90, "N.D. R. Crim. P. 48"),
    "NE": (0, "Neb. Rev. Stat. § 29-1207"),  # 6 months (variable)
    "NH": (60, "RSA 606:1"),
    "NJ": (120, "N.J. R. 3:25"),
    "NM": (180, "NMSA 1978, § 31-8-1"),
    "NV": (60, "NRS 178.556"),
    "NY": (90, "CPL § 30.30"),
    "OH": (90, "Ohio R. Crim. P. 18(B)"),
    "OK": (90, "22 O.S. § 812"),
    "OR": (90, "ORS 135.747"),
    "PA": (180, "Pa. R. Crim. P. 600"),
    "RI": (90, "R.I. Super. R. Crim. P. 48"),
    "SC": (90, "S.C. R. Crim. P. 3"),
    "SD": (90, "SDCL 23A-44-05"),
    "TN": (90, "Tenn. R. Crim. P. 39"),
    "TX": (120, "Tex. Code Crim. Proc. Art. 32A.01"),
    "UT": (90, "Utah R. Crim. P. 17"),
    "VA": (90, "Va. Code § 19.2-243"),
    "VT": (90, "Vt. R. Crim. P. 48"),
    "WA": (90, "CrR 3.3"),
    "WI": (90, "Wis. Stat. § 971.10"),
    "WV": (90, "W. Va. R. Crim. P. 48"),
    "WY": (90, "Wyo. R. Crim. P. 48"),
}

# Bail Standards
BAIL_SYSTEM = {
    "AK": ("constitutional_right", "Alaska Const. Art. I, § 11"),
    "AL": ("constitutional_right", "Ala. Const. Art. I, § 16"),
    "AR": ("constitutional_right", "Ark. Const. Art. II, § 8"),
    "AZ": ("constitutional_right", "Ariz. Const. Art. II, § 22"),
    "CA": ("constitutional_right", "Cal. Const. Art. I, § 12"),
    "CO": ("constitutional_right", "Colo. Const. Art. II, § 19"),
    "CT": ("constitutional_right", "Conn. Const. Art. I, § 8"),
    "DE": ("constitutional_right", "Del. Const. Art. I, § 12"),
    "FL": ("constitutional_right", "Fla. Const. Art. I, § 14"),
    "GA": ("constitutional_right", "Ga. Const. Art. I, § I, Para. XVII"),
    "HI": ("constitutional_right", "Haw. Const. Art. I, § 12"),
    "IA": ("constitutional_right", "Iowa Const. Art. I, § 12"),
    "ID": ("constitutional_right", "Idaho Const. Art. I, § 6"),
    "IL": ("constitutional_right", "Ill. Const. Art. I, § 9"),
    "IN": ("constitutional_right", "Ind. Const. Art. I, § 17"),
    "KS": ("constitutional_right", "Kan. Const. Bill of Rights, § 9"),
    "KY": ("constitutional_right", "Ky. Const. § 16"),
    "LA": ("constitutional_right", "La. Const. Art. I, § 18"),
    "MA": ("constitutional_right", "Mass. Decl. of Rights, Art. XIV"),
    "MD": ("constitutional_right", "Md. Decl. of Rights, Art. 25"),
    "ME": ("constitutional_right", "Me. Const. Art. I, § 3"),
    "MI": ("constitutional_right", "Mich. Const. Art. I, § 15"),
    "MN": ("constitutional_right", "Minn. Const. Art. I, § 7"),
    "MO": ("constitutional_right", "Mo. Const. Art. I, § 20"),
    "MS": ("constitutional_right", "Miss. Const. Art. 3, § 29"),
    "MT": ("constitutional_right", "Mont. Const. Art. II, § 21"),
    "NC": ("constitutional_right", "N.C. Const. Art. I, § 27"),
    "ND": ("constitutional_right", "N.D. Const. Art. I, § 11"),
    "NE": ("constitutional_right", "Neb. Const. Art. I, § 9"),
    "NH": ("constitutional_right", "N.H. Const. Part I, Art. 14"),
    "NJ": ("constitutional_right", "N.J. Const. Art. I, Para. 11"),
    "NM": ("constitutional_right", "N.M. Const. Art. II, § 13"),
    "NV": ("constitutional_right", "Nev. Const. Art. 1, § 7"),
    "NY": ("constitutional_right", "N.Y. Const. Art. I, § 5"),
    "OH": ("constitutional_right", "Ohio Const. Art. I, § 9"),
    "OK": ("constitutional_right", "Okla. Const. Art. II, § 8"),
    "OR": ("constitutional_right", "Or. Const. Art. I, § 14"),
    "PA": ("constitutional_right", "Pa. Const. Art. I, § 14"),
    "RI": ("constitutional_right", "R.I. Const. Art. I, § 9"),
    "SC": ("constitutional_right", "S.C. Const. Art. I, § 15"),
    "SD": ("constitutional_right", "S.D. Const. Art. VI, § 8"),
    "TN": ("constitutional_right", "Tenn. Const. Art. I, § 15"),
    "TX": ("constitutional_right", "Tex. Const. Art. I, § 11"),
    "UT": ("constitutional_right", "Utah Const. Art. I, § 8"),
    "VA": ("constitutional_right", "Va. Const. Art. I, § 8A"),
    "VT": ("constitutional_right", "Vt. Const. Ch. I, Art. 11"),
    "WA": ("constitutional_right", "Wash. Const. Art. I, § 20"),
    "WI": ("constitutional_right", "Wis. Const. Art. I, § 8"),
    "WV": ("constitutional_right", "W. Va. Const. Art. III, § 14"),
    "WY": ("constitutional_right", "Wyo. Const. Art. 1, § 14"),
}


def generate_validation_rules_sql(state_code, domain, config):
    """Generate validation_rules INSERT SQL for criminal defense."""
    state_name = config.get("state_name", state_code)
    
    if domain == "felony_classes":
        system, statute = config["felony"]
        rule_name = f"{state_code}-CRIMINAL-FELONY-CLASSIFICATION"
        validator_name = f"{state_name} Felony Classification"
        validator_config = {
            "classification_system": system,
            "statute": statute,
            "authority_level": "hard_rule"
        }
    elif domain == "speedy_trial":
        days, statute = config["speedy_trial"]
        rule_name = f"{state_code}-CRIMINAL-SPEEDY-TRIAL"
        validator_name = f"{state_name} Speedy Trial Right"
        validator_config = {
            "speedy_trial_days": days if isinstance(days, int) else str(days),
            "statute": statute,
            "authority_level": "hard_rule"
        }
    elif domain == "bail_standards":
        standard, statute = config["bail"]
        rule_name = f"{state_code}-CRIMINAL-BAIL-RIGHT"
        validator_name = f"{state_name} Bail Standards"
        validator_config = {
            "bail_standard": standard,
            "statute": statute,
            "authority_level": "constitutional_right"
        }
    else:
        return ""
    
    validator_name_sql = validator_name.replace("'", "''")
    
    return f"""INSERT INTO draft.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, created_at, updated_at
) VALUES (
    '{rule_name}', 5, '{validator_name_sql}', 'content_check', 'criminal_defense',
    '{domain}', 'motion', 'state', '{state_code}',
    '{json.dumps(validator_config)}'::jsonb, 'error', 'needs_review', true, false, NOW(), NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    validator_config = EXCLUDED.validator_config,
    review_status = CASE WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified' ELSE EXCLUDED.review_status END,
    updated_at = NOW();"""


def generate_all_seeds():
    """Generate seed files for all criminal defense domains."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    domains = {
        "felony_classes": FELONY_SYSTEM,
        "speedy_trial": SPEEDY_TRIAL_SYSTEM,
        "bail_standards": BAIL_SYSTEM,
    }
    
    state_names = {
        "AK": "Alaska", "AL": "Alabama", "AR": "Arkansas", "AZ": "Arizona",
        "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
        "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "IA": "Iowa",
        "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "KS": "Kansas",
        "KY": "Kentucky", "LA": "Louisiana", "MA": "Massachusetts", "MD": "Maryland",
        "ME": "Maine", "MI": "Michigan", "MN": "Minnesota", "MO": "Missouri",
        "MS": "Mississippi", "MT": "Montana", "NC": "North Carolina", "ND": "North Dakota",
        "NE": "Nebraska", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
        "NV": "Nevada", "NY": "New York", "OH": "Ohio", "OK": "Oklahoma",
        "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
        "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah",
        "VA": "Virginia", "VT": "Vermont", "WA": "Washington", "WI": "Wisconsin",
        "WV": "West Virginia", "WY": "Wyoming",
    }
    
    for domain, system in domains.items():
        print(f"\nGenerating {domain} seeds...")
        
        for state_code in system:
            config = {"state_name": state_names.get(state_code, state_code)}
            
            if domain == "felony_classes":
                config["felony"] = system[state_code]
            elif domain == "speedy_trial":
                config["speedy_trial"] = system[state_code]
            elif domain == "bail_standards":
                config["bail"] = system[state_code]
            
            sql = generate_validation_rules_sql(state_code, domain, config)
            
            filename = f"seed_{state_code.lower()}_{domain}_rules.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"-- Criminal Defense {domain.replace('_', ' ').title()} Rules for {state_names.get(state_code, state_code)}\n")
                f.write(f"-- Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
                f.write(sql)
                f.write("\n")
            
            print(f"  Created: {filename}")


def apply_seeds():
    """Apply all generated seed files to the database."""
    domains = ["felony_classes", "speedy_trial", "bail_standards"]
    state_codes = ["AK", "AL", "AR", "AZ", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "IA", "ID", "IL", "IN", "KS", "KY", "LA", "MA", "MD", "ME", "MI", "MN", "MO", "MS", "MT", "NC", "ND", "NE", "NH", "NJ", "NM", "NV", "NY", "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VA", "VT", "WA", "WI", "WV", "WY"]
    
    total_ok = 0
    total_fail = 0
    
    for domain in domains:
        print(f"\nApplying {domain} seeds...")
        domain_ok = 0
        domain_fail = 0
        
        for state_code in state_codes:
            filename = f"seed_{state_code.lower()}_{domain}_rules.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            if not os.path.exists(filepath):
                print(f"  SKIP: {filename} not found")
                domain_fail += 1
                continue
            
            with open(filepath, "rb") as f:
                sql_bytes = f.read()
            
            result = subprocess.run(
                ["psql", DB_URL],
                input=sql_bytes,
                capture_output=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print(f"  OK: {filename}")
                domain_ok += 1
            else:
                err = result.stderr.decode("utf-8", errors="replace")[:200]
                print(f"  FAIL: {filename} - {err}")
                domain_fail += 1
        
        print(f"  {domain}: {domain_ok} OK, {domain_fail} FAIL")
        total_ok += domain_ok
        total_fail += domain_fail
    
    print(f"\n{'='*60}")
    print(f"TOTAL: {total_ok} OK, {total_fail} FAIL")
    return total_ok, total_fail


if __name__ == "__main__":
    print("="*60)
    print("Criminal Defense Seed Generator")
    print("="*60)
    
    generate_all_seeds()
    
    print("\n" + "="*60)
    print("Applying seeds to database...")
    print("="*60)
    ok, fail = apply_seeds()
    
    if fail == 0:
        print("\n✓ All criminal defense seeds applied successfully!")
    else:
        print(f"\n✗ {fail} seeds failed to apply")
