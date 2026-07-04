"""
Generate Family Law domain seeds for all 50 US states.
Creates validation_rules for divorce, child_custody, child_support, spousal_support, property_division.
"""
import os
import subprocess
from datetime import datetime, timezone

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"
OUTPUT_DIR = os.path.join("database", "seeds")

# Divorce: Grounds and waiting periods
DIVORCE_SYSTEM = {
    "AK": ("no_fault", 0, "Alaska Stat. § 25.24.050"),  # No waiting period
    "AL": ("no_fault", 0, "Ala. Code § 30-2-1"),
    "AR": ("no_fault", 0, "Ark. Code Ann. § 9-12-301"),
    "AZ": ("no_fault", 0, "A.R.S. § 25-312"),
    "CA": ("no_fault", 0, "Cal. Fam. Code § 2310"),
    "CO": ("no_fault", 0, "C.R.S. § 14-10-106"),
    "CT": ("no_fault", 0, "Conn. Gen. Stat. § 46b-40"),
    "DE": ("no_fault", 0, "13 Del. Code § 1503"),
    "FL": ("no_fault", 0, "Fla. Stat. § 61.052"),
    "GA": ("no_fault", 0, "O.C.G.A. § 19-5-3"),
    "HI": ("no_fault", 0, "HRS § 580-41"),
    "IA": ("no_fault", 0, "Iowa Code § 598.5"),
    "ID": ("no_fault", 0, "Idaho Code § 32-603"),
    "IL": ("no_fault", 0, "750 ILCS 5/401"),
    "IN": ("no_fault", 0, "Ind. Code § 31-15-2-3"),
    "KS": ("no_fault", 0, "K.S.A. § 23-2701"),
    "KY": ("no_fault", 0, "KRS § 403.140"),
    "LA": ("no_fault", 0, "La. Civ. Code Art. 102/103"),
    "MA": ("no_fault", 0, "Mass. Gen. Laws ch. 208, § 1"),
    "MD": ("no_fault", 0, "Md. Code, Fam. Law § 7-103"),
    "ME": ("no_fault", 0, "19-A M.R.S. § 902"),
    "MI": ("no_fault", 0, "MCL 552.6"),
    "MN": ("no_fault", 0, "Minn. Stat. § 518.06"),
    "MO": ("no_fault", 0, "V.A.M.S. § 452.305"),
    "MS": ("fault_based", 0, "Miss. Code Ann. § 93-5-1"),  # MS requires fault
    "MT": ("no_fault", 0, "MCA § 40-4-104"),
    "NC": ("no_fault", 0, "N.C. Gen. Stat. § 50-5.1"),  # 1 year separation required
    "ND": ("no_fault", 0, "N.D. Cent. Code § 14-05-03"),
    "NE": ("no_fault", 0, "Neb. Rev. Stat. § 42-361"),
    "NH": ("no_fault", 0, "RSA 458:7-a"),
    "NJ": ("no_fault", 0, "N.J.S.A. 2A:34-2"),
    "NM": ("no_fault", 0, "NMSA 1978, § 40-4-1"),
    "NV": ("no_fault", 0, "NRS 125.010"),
    "NY": ("no_fault", 0, "Dom. Rel. Law § 170"),
    "OH": ("no_fault", 0, "Ohio Rev. Code § 3105.01"),
    "OK": ("no_fault", 0, "43 O.S. § 101"),
    "OR": ("no_fault", 0, "ORS 107.025"),
    "PA": ("no_fault", 0, "23 Pa.C.S. § 3301"),
    "RI": ("no_fault", 0, "R.I. Gen. Laws § 15-5-3.1"),
    "SC": ("no_fault", 0, "S.C. Code § 20-3-10"),  # 1 year separation
    "SD": ("no_fault", 0, "SDCL 25-4-2"),
    "TN": ("no_fault", 0, "Tenn. Code Ann. § 36-4-101"),
    "TX": ("no_fault", 0, "Tex. Fam. Code § 6.001"),
    "UT": ("no_fault", 0, "Utah Code § 30-3-1"),
    "VA": ("no_fault", 0, "Va. Code § 20-91"),  # 1 year separation
    "VT": ("no_fault", 0, "15 V.S.A. § 551"),
    "WA": ("no_fault", 0, "RCW 26.09.030"),
    "WI": ("no_fault", 0, "Wis. Stat. § 767.315"),
    "WV": ("no_fault", 0, "W. Va. Code § 48-5-201"),
    "WY": ("no_fault", 0, "Wyo. Stat. § 20-2-104"),
}

# Child Custody: Standard (best interest vs tender years doctrine)
CHILD_CUSTODY_SYSTEM = {
    "AK": ("best_interest", "Alaska Stat. § 25.24.150"),
    "AL": ("best_interest", "Ala. Code § 30-3-1"),
    "AR": ("best_interest", "Ark. Code Ann. § 9-13-101"),
    "AZ": ("best_interest", "A.R.S. § 25-403"),
    "CA": ("best_interest", "Cal. Fam. Code § 3011"),
    "CO": ("best_interest", "C.R.S. § 14-10-124"),
    "CT": ("best_interest", "Conn. Gen. Stat. § 46b-56"),
    "DE": ("best_interest", "13 Del. Code § 722"),
    "FL": ("best_interest", "Fla. Stat. § 61.13"),
    "GA": ("best_interest", "O.C.G.A. § 19-9-3"),
    "HI": ("best_interest", "HRS § 571-46"),
    "IA": ("best_interest", "Iowa Code § 598.41"),
    "ID": ("best_interest", "Idaho Code § 32-717"),
    "IL": ("best_interest", "750 ILCS 5/602"),
    "IN": ("best_interest", "Ind. Code § 31-17-2-8"),
    "KS": ("best_interest", "K.S.A. § 23-3203"),
    "KY": ("best_interest", "KRS § 403.270"),
    "LA": ("best_interest", "La. Civ. Code Art. 131-134"),
    "MA": ("best_interest", "Mass. Gen. Laws ch. 208, § 31"),
    "MD": ("best_interest", "Md. Code, Fam. Law § 5-203"),
    "ME": ("best_interest", "19-A M.R.S. § 1653"),
    "MI": ("best_interest", "MCL 722.23"),
    "MN": ("best_interest", "Minn. Stat. § 518.17"),
    "MO": ("best_interest", "V.A.M.S. § 452.375"),
    "MS": ("best_interest", "Miss. Code Ann. § 93-5-24"),
    "MT": ("best_interest", "MCA § 40-4-212"),
    "NC": ("best_interest", "N.C. Gen. Stat. § 50-13.2"),
    "ND": ("best_interest", "N.D. Cent. Code § 14-09-06.2"),
    "NE": ("best_interest", "Neb. Rev. Stat. § 42-364"),
    "NH": ("best_interest", "RSA 461-A:6"),
    "NJ": ("best_interest", "N.J.S.A. 9:2-4"),
    "NM": ("best_interest", "NMSA 1978, § 40-4-9"),
    "NV": ("best_interest", "NRS 125C.0035"),
    "NY": ("best_interest", "Dom. Rel. Law § 240"),
    "OH": ("best_interest", "Ohio Rev. Code § 3109.04"),
    "OK": ("best_interest", "43 O.S. § 112"),
    "OR": ("best_interest", "ORS 107.137"),
    "PA": ("best_interest", "23 Pa.C.S. § 5328"),
    "RI": ("best_interest", "R.I. Gen. Laws § 15-14-1"),
    "SC": ("best_interest", "S.C. Code § 63-15-240"),
    "SD": ("best_interest", "SDCL 25-5-7"),
    "TN": ("best_interest", "Tenn. Code Ann. § 36-6-106"),
    "TX": ("best_interest", "Tex. Fam. Code § 153.002"),
    "UT": ("best_interest", "Utah Code § 30-3-10"),
    "VA": ("best_interest", "Va. Code § 20-124.2"),
    "VT": ("best_interest", "15 V.S.A. § 665"),
    "WA": ("best_interest", "RCW 26.09.187"),
    "WI": ("best_interest", "Wis. Stat. § 767.41"),
    "WV": ("best_interest", "W. Va. Code § 48-9-201"),
    "WY": ("best_interest", "Wyo. Stat. § 20-2-201"),
}

# Child Support: Guideline model (income shares vs percentage of income)
CHILD_SUPPORT_SYSTEM = {
    "AK": ("income_shares", "Alaska Admin. Code tit. 8, § 82"),
    "AL": ("income_shares", "Ala. Rules Jud. Admin., Rule 32"),
    "AR": ("income_shares", "Ark. Admin. Order No. 10"),
    "AZ": ("income_shares", "Ariz. Child Support Guidelines"),
    "CA": ("income_shares", "Cal. Fam. Code § 4050-4076"),
    "CO": ("income_shares", "C.R.S. § 14-10-115"),
    "CT": ("income_shares", "Conn. Child Support Guidelines"),
    "DE": ("income_shares", "Del. Child Support Guidelines"),
    "FL": ("income_shares", "Fla. Stat. § 61.30"),
    "GA": ("income_shares", "O.C.G.A. § 19-6-15"),
    "HI": ("income_shares", "HRS § 576D-7"),
    "IA": ("income_shares", "Iowa Code § 598.21B"),
    "ID": ("income_shares", "Idaho Code § 32-706"),
    "IL": ("income_shares", "750 ILCS 5/505"),
    "IN": ("income_shares", "Ind. Child Support Guidelines"),
    "KS": ("income_shares", "K.S.A. § 23-3001"),
    "KY": ("income_shares", "KRS § 403.212"),
    "LA": ("income_shares", "La. Rev. Stat. § 9:315"),
    "MA": ("income_shares", "Mass. Child Support Guidelines"),
    "MD": ("income_shares", "Md. Code, Fam. Law § 12-201"),
    "ME": ("income_shares", "19-A M.R.S. § 2001"),
    "MI": ("income_shares", "MCL 552.519"),
    "MN": ("income_shares", "Minn. Stat. § 518A.35"),
    "MO": ("income_shares", "V.A.M.S. § 452.340"),
    "MS": ("income_shares", "Miss. Code Ann. § 43-19-101"),
    "MT": ("income_shares", "MCA § 40-5-209"),
    "NC": ("income_shares", "N.C. Gen. Stat. § 50-13.4"),
    "ND": ("income_shares", "N.D. Admin. Code § 75-02-04.1"),
    "NE": ("income_shares", "Neb. Rev. Stat. § 42-364.16"),
    "NH": ("income_shares", "RSA 458-C"),
    "NJ": ("income_shares", "N.J. Rules of Court, Appendix IX"),
    "NM": ("income_shares", "NMSA 1978, § 40-4-11.1"),
    "NV": ("income_shares", "NRS 125B.070"),
    "NY": ("income_shares", "Dom. Rel. Law § 240"),
    "OH": ("income_shares", "Ohio Rev. Code § 3119.02"),
    "OK": ("income_shares", "43 O.S. § 118"),
    "OR": ("income_shares", "ORS 25.275"),
    "PA": ("income_shares", "23 Pa.C.S. § 4322"),
    "RI": ("income_shares", "R.I. Gen. Laws § 15-5-16"),
    "SC": ("income_shares", "S.C. Code § 63-17-470"),
    "SD": ("income_shares", "SDCL 25-7-6.2"),
    "TN": ("income_shares", "Tenn. Code Ann. § 36-5-101"),
    "TX": ("income_shares", "Tex. Fam. Code § 154.001"),
    "UT": ("income_shares", "Utah Code § 78B-12-202"),
    "VA": ("income_shares", "Va. Code § 20-108.2"),
    "VT": ("income_shares", "15 V.S.A. § 658"),
    "WA": ("income_shares", "RCW 26.19.001"),
    "WI": ("income_shares", "Wis. Stat. § 767.511"),
    "WV": ("income_shares", "W. Va. Code § 48-13-101"),
    "WY": ("income_shares", "Wyo. Stat. § 20-2-304"),
}

# Spousal Support: Standard (rehabilitative vs permanent)
SPOUSAL_SUPPORT_SYSTEM = {
    "AK": ("rehabilitative", "Alaska Stat. § 25.24.160"),
    "AL": ("rehabilitative", "Ala. Code § 30-2-51"),
    "AR": ("rehabilitative", "Ark. Code Ann. § 9-12-312"),
    "AZ": ("rehabilitative", "A.R.S. § 25-319"),
    "CA": ("rehabilitative", "Cal. Fam. Code § 4320"),
    "CO": ("rehabilitative", "C.R.S. § 14-10-114"),
    "CT": ("rehabilitative", "Conn. Gen. Stat. § 46b-82"),
    "DE": ("rehabilitative", "13 Del. Code § 1512"),
    "FL": ("rehabilitative", "Fla. Stat. § 61.08"),
    "GA": ("rehabilitative", "O.C.G.A. § 19-6-1"),
    "HI": ("rehabilitative", "HRS § 580-47"),
    "IA": ("rehabilitative", "Iowa Code § 598.21A"),
    "ID": ("rehabilitative", "Idaho Code § 32-705"),
    "IL": ("rehabilitative", "750 ILCS 5/504"),
    "IN": ("rehabilitative", "Ind. Code § 31-15-7-2"),
    "KS": ("rehabilitative", "K.S.A. § 23-2902"),
    "KY": ("rehabilitative", "KRS § 403.200"),
    "LA": ("rehabilitative", "La. Civ. Code Art. 111"),
    "MA": ("rehabilitative", "Mass. Gen. Laws ch. 208, § 34"),
    "MD": ("rehabilitative", "Md. Code, Fam. Law § 11-106"),
    "ME": ("rehabilitative", "19-A M.R.S. § 951"),
    "MI": ("rehabilitative", "MCL 552.23"),
    "MN": ("rehabilitative", "Minn. Stat. § 518.552"),
    "MO": ("rehabilitative", "V.A.M.S. § 452.335"),
    "MS": ("rehabilitative", "Miss. Code Ann. § 93-5-23"),
    "MT": ("rehabilitative", "MCA § 40-4-203"),
    "NC": ("rehabilitative", "N.C. Gen. Stat. § 50-16.3A"),
    "ND": ("rehabilitative", "N.D. Cent. Code § 14-05-24.1"),
    "NE": ("rehabilitative", "Neb. Rev. Stat. § 42-365"),
    "NH": ("rehabilitative", "RSA 458:19"),
    "NJ": ("rehabilitative", "N.J.S.A. 2A:34-23"),
    "NM": ("rehabilitative", "NMSA 1978, § 40-4-7"),
    "NV": ("rehabilitative", "NRS 125.150"),
    "NY": ("rehabilitative", "Dom. Rel. Law § 236"),
    "OH": ("rehabilitative", "Ohio Rev. Code § 3105.18"),
    "OK": ("rehabilitative", "43 O.S. § 134"),
    "OR": ("rehabilitative", "ORS 107.105"),
    "PA": ("rehabilitative", "23 Pa.C.S. § 3701"),
    "RI": ("rehabilitative", "R.I. Gen. Laws § 15-5-16"),
    "SC": ("rehabilitative", "S.C. Code § 20-3-130"),
    "SD": ("rehabilitative", "SDCL 25-4-41"),
    "TN": ("rehabilitative", "Tenn. Code Ann. § 36-5-121"),
    "TX": ("rehabilitative", "Tex. Fam. Code § 8.001"),
    "UT": ("rehabilitative", "Utah Code § 30-3-5"),
    "VA": ("rehabilitative", "Va. Code § 20-107.1"),
    "VT": ("rehabilitative", "15 V.S.A. § 752"),
    "WA": ("rehabilitative", "RCW 26.09.090"),
    "WI": ("rehabilitative", "Wis. Stat. § 767.56"),
    "WV": ("rehabilitative", "W. Va. Code § 48-8-101"),
    "WY": ("rehabilitative", "Wyo. Stat. § 20-2-114"),
}

# Property Division: System (equitable distribution vs community property)
PROPERTY_DIVISION_SYSTEM = {
    "AK": ("equitable_distribution", "Alaska Stat. § 25.24.160"),
    "AL": ("equitable_distribution", "Ala. Code § 30-2-51"),
    "AR": ("equitable_distribution", "Ark. Code Ann. § 9-12-315"),
    "AZ": ("community_property", "A.R.S. § 25-318"),
    "CA": ("community_property", "Cal. Fam. Code § 2550"),
    "CO": ("equitable_distribution", "C.R.S. § 14-10-113"),
    "CT": ("equitable_distribution", "Conn. Gen. Stat. § 46b-81"),
    "DE": ("equitable_distribution", "13 Del. Code § 1513"),
    "FL": ("equitable_distribution", "Fla. Stat. § 61.075"),
    "GA": ("equitable_distribution", "O.C.G.A. § 19-5-13"),
    "HI": ("equitable_distribution", "HRS § 580-47"),
    "IA": ("equitable_distribution", "Iowa Code § 598.21"),
    "ID": ("community_property", "Idaho Code § 32-712"),
    "IL": ("equitable_distribution", "750 ILCS 5/503"),
    "IN": ("equitable_distribution", "Ind. Code § 31-15-7-4"),
    "KS": ("equitable_distribution", "K.S.A. § 23-2801"),
    "KY": ("equitable_distribution", "KRS § 403.190"),
    "LA": ("community_property", "La. Civ. Code Art. 2336"),
    "MA": ("equitable_distribution", "Mass. Gen. Laws ch. 208, § 34"),
    "MD": ("equitable_distribution", "Md. Code, Fam. Law § 8-201"),
    "ME": ("equitable_distribution", "19-A M.R.S. § 953"),
    "MI": ("equitable_distribution", "MCL 552.19"),
    "MN": ("equitable_distribution", "Minn. Stat. § 518.58"),
    "MO": ("equitable_distribution", "V.A.M.S. § 452.330"),
    "MS": ("equitable_distribution", "Miss. Code Ann. § 93-5-23"),
    "MT": ("equitable_distribution", "MCA § 40-4-202"),
    "NC": ("equitable_distribution", "N.C. Gen. Stat. § 50-20"),
    "ND": ("equitable_distribution", "N.D. Cent. Code § 14-05-24"),
    "NE": ("equitable_distribution", "Neb. Rev. Stat. § 42-365"),
    "NH": ("equitable_distribution", "RSA 458:16-a"),
    "NJ": ("equitable_distribution", "N.J.S.A. 2A:34-23.1"),
    "NM": ("community_property", "NMSA 1978, § 40-4-7"),
    "NV": ("community_property", "NRS 125.150"),
    "NY": ("equitable_distribution", "Dom. Rel. Law § 236"),
    "OH": ("equitable_distribution", "Ohio Rev. Code § 3105.171"),
    "OK": ("equitable_distribution", "43 O.S. § 121"),
    "OR": ("equitable_distribution", "ORS 107.105"),
    "PA": ("equitable_distribution", "23 Pa.C.S. § 3502"),
    "RI": ("equitable_distribution", "R.I. Gen. Laws § 15-5-16.1"),
    "SC": ("equitable_distribution", "S.C. Code § 20-7-472"),
    "SD": ("equitable_distribution", "SDCL 25-4-44"),
    "TN": ("equitable_distribution", "Tenn. Code Ann. § 36-4-121"),
    "TX": ("community_property", "Tex. Fam. Code § 7.001"),
    "UT": ("equitable_distribution", "Utah Code § 30-3-5"),
    "VA": ("equitable_distribution", "Va. Code § 20-107.3"),
    "VT": ("equitable_distribution", "15 V.S.A. § 751"),
    "WA": ("community_property", "RCW 26.09.080"),
    "WI": ("community_property", "Wis. Stat. § 767.61"),
    "WV": ("equitable_distribution", "W. Va. Code § 48-8-101"),
    "WY": ("equitable_distribution", "Wyo. Stat. § 20-2-114"),
}


def generate_validation_rules_sql(state_code, domain, config):
    """Generate validation_rules INSERT SQL for a family law domain."""
    state_name = config.get("state_name", state_code)
    
    if domain == "divorce":
        grounds, waiting_months, statute = config["divorce"]
        rule_name = f"{state_code}-FAMILY-DIVORCE-GROUNDS"
        validator_name = f"{state_name} Divorce Grounds"
        validator_config = {
            "grounds_type": grounds,
            "waiting_period_months": waiting_months,
            "statute": statute,
            "authority_level": "hard_rule"
        }
    elif domain == "child_custody":
        standard, statute = config["child_custody"]
        rule_name = f"{state_code}-FAMILY-CUSTODY-STANDARD"
        validator_name = f"{state_name} Child Custody Standard"
        validator_config = {
            "custody_standard": standard,
            "statute": statute,
            "authority_level": "hard_rule"
        }
    elif domain == "child_support":
        model, statute = config["child_support"]
        rule_name = f"{state_code}-FAMILY-SUPPORT-GUIDELINE"
        validator_name = f"{state_name} Child Support Guidelines"
        validator_config = {
            "guideline_model": model,
            "statute": statute,
            "authority_level": "hard_rule"
        }
    elif domain == "spousal_support":
        standard, statute = config["spousal_support"]
        rule_name = f"{state_code}-FAMILY-ALIMONY-STANDARD"
        validator_name = f"{state_name} Spousal Support Standard"
        validator_config = {
            "alimony_standard": standard,
            "statute": statute,
            "authority_level": "hard_rule"
        }
    elif domain == "property_division":
        system, statute = config["property_division"]
        rule_name = f"{state_code}-FAMILY-PROPERTY-SYSTEM"
        validator_name = f"{state_name} Property Division System"
        validator_config = {
            "division_system": system,
            "statute": statute,
            "authority_level": "hard_rule"
        }
    else:
        return ""
    
    # Escape single quotes for SQL
    validator_name_sql = validator_name.replace("'", "''")
    
    return f"""INSERT INTO draft.validation_rules (
    rule_name,
    validator_level,
    validator_name,
    validator_type,
    practice_area,
    specialization,
    document_type,
    jurisdiction_scope,
    jurisdiction_state,
    validator_config,
    severity,
    review_status,
    is_active,
    is_template,
    created_at,
    updated_at
) VALUES (
    '{rule_name}',
    5,
    '{validator_name_sql}',
    'content_check',
    'family_law',
    '{domain}',
    'petition',
    'state',
    '{state_code}',
    '{json.dumps(validator_config)}'::jsonb,
    'error',
    'needs_review',
    true,
    false,
    NOW(),
    NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    validator_config = EXCLUDED.validator_config,
    review_status = CASE WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified' ELSE EXCLUDED.review_status END,
    updated_at = NOW();"""


def generate_all_seeds():
    """Generate seed files for all family law domains."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    domains = {
        "divorce": DIVORCE_SYSTEM,
        "child_custody": CHILD_CUSTODY_SYSTEM,
        "child_support": CHILD_SUPPORT_SYSTEM,
        "spousal_support": SPOUSAL_SUPPORT_SYSTEM,
        "property_division": PROPERTY_DIVISION_SYSTEM,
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
            config = {
                "state_name": state_names.get(state_code, state_code),
            }
            
            if domain == "divorce":
                config["divorce"] = system[state_code]
            elif domain == "child_custody":
                config["child_custody"] = system[state_code]
            elif domain == "child_support":
                config["child_support"] = system[state_code]
            elif domain == "spousal_support":
                config["spousal_support"] = system[state_code]
            elif domain == "property_division":
                config["property_division"] = system[state_code]
            
            sql = generate_validation_rules_sql(state_code, domain, config)
            
            filename = f"seed_{state_code.lower()}_{domain}_rules.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"-- Family Law {domain.replace('_', ' ').title()} Rules for {state_names.get(state_code, state_code)}\n")
                f.write(f"-- Generated: {datetime.now(timezone.utc).isoformat()}\n\n")
                f.write(sql)
                f.write("\n")
            
            print(f"  Created: {filename}")


def apply_seeds():
    """Apply all generated seed files to the database."""
    domains = ["divorce", "child_custody", "child_support", "spousal_support", "property_division"]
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
    import json
    import json
    
    print("="*60)
    print("Family Law Seed Generator")
    print("="*60)
    
    # Generate seed files
    generate_all_seeds()
    
    # Apply to database
    print("\n" + "="*60)
    print("Applying seeds to database...")
    print("="*60)
    ok, fail = apply_seeds()
    
    if fail == 0:
        print("\n✓ All family law seeds applied successfully!")
    else:
        print(f"\n✗ {fail} seeds failed to apply")
