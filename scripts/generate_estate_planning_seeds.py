"""
Generate Estate Planning domain seeds for all 50 US states.
Covers: will_execution, trust_formation, power_of_attorney,
        healthcare_directive, probate

250 rules total (50 states x 5 specializations)
All rules are routing/informational — no SOL timing buckets.
"""
import os
import subprocess
import json
from datetime import datetime, timezone

DB_URL = "postgresql://postgres.flhnyyreaxkmwmexchla:Intakely%40786@aws-1-us-east-1.pooler.supabase.com:5432/postgres"
OUTPUT_DIR = os.path.join("database", "seeds")

STATES = [
    "AK","AL","AR","AZ","CA","CO","CT","DE","FL","GA",
    "HI","IA","ID","IL","IN","KS","KY","LA","MA","MD",
    "ME","MI","MN","MO","MS","MT","NC","ND","NE","NH",
    "NJ","NM","NV","NY","OH","OK","OR","PA","RI","SC",
    "SD","TN","TX","UT","VA","VT","WA","WI","WV","WY",
]

# ── WILL EXECUTION REQUIREMENTS (witnesses + notarization) ────────────────────
# (witnesses_required, notarization_required, statutory_citation)
WILL_EXECUTION_SYSTEM = {
    "AK": (2, False, "Alaska Stat. § 13.12.502"),
    "AL": (2, False, "Ala. Code § 43-8-131"),
    "AR": (2, False, "Ark. Code Ann. § 28-25-101"),
    "AZ": (2, False, "A.R.S. § 14-2502"),
    "CA": (2, False, "Cal. Prob. Code § 6110"),
    "CO": (2, False, "C.R.S. § 15-11-502"),
    "CT": (2, False, "Conn. Gen. Stat. § 45a-251"),
    "DE": (2, False, "12 Del. Code § 202"),
    "FL": (2, False, "Fla. Stat. § 732.502"),
    "GA": (2, False, "O.C.G.A. § 53-4-20"),
    "HI": (2, False, "HRS § 560:2-502"),
    "IA": (2, False, "Iowa Code § 633A.2702"),
    "ID": (2, False, "Idaho Code § 15-2-502"),
    "IL": (2, False, "755 ILCS 5/4-3"),
    "IN": (2, False, "Ind. Code § 29-1-5-3"),
    "KS": (2, False, "K.S.A. § 59-606"),
    "KY": (2, False, "KRS § 394.020"),
    "LA": (2, True,  "La. Civ. Code art. 1577"),  # notarial will requires notary
    "MA": (2, False, "Mass. Gen. Laws ch. 190B, § 2-502"),
    "MD": (2, False, "Md. Code, Est. & Trusts § 4-102"),
    "ME": (2, False, "18-A M.R.S. § 2-502"),
    "MI": (2, False, "MCL 700.2502"),
    "MN": (2, False, "Minn. Stat. § 524.2-502"),
    "MO": (2, False, "V.A.M.S. § 474.320"),
    "MS": (2, False, "Miss. Code Ann. § 91-5-1"),
    "MT": (2, False, "MCA § 72-2-522"),
    "NC": (2, False, "N.C. Gen. Stat. § 31-3.3"),
    "ND": (2, False, "N.D. Cent. Code § 30.1-08-02"),
    "NE": (2, False, "Neb. Rev. Stat. § 30-2327"),
    "NH": (2, False, "RSA 551:2"),
    "NJ": (2, False, "N.J.S.A. 3B:3-2"),
    "NM": (2, False, "NMSA 1978, § 45-2-502"),
    "NV": (2, False, "NRS 133.040"),
    "NY": (2, False, "EPTL § 3-2.1"),
    "OH": (2, False, "Ohio Rev. Code § 2107.03"),
    "OK": (2, False, "84 Okl. St. § 55"),
    "OR": (2, False, "ORS 112.235"),
    "PA": (2, False, "20 Pa.C.S. § 2502"),
    "RI": (2, False, "R.I. Gen. Laws § 33-5-5"),
    "SC": (2, False, "S.C. Code § 62-2-502"),
    "SD": (2, False, "SDCL 29A-2-502"),
    "TN": (2, False, "Tenn. Code Ann. § 32-1-104"),
    "TX": (2, False, "Tex. Est. Code § 251.051"),
    "UT": (2, False, "Utah Code § 75-2-502"),
    "VA": (2, False, "Va. Code § 64.2-403"),
    "VT": (2, False, "14 V.S.A. § 5"),
    "WA": (2, False, "RCW 11.12.020"),
    "WI": (2, False, "Wis. Stat. § 853.03"),
    "WV": (2, False, "W. Va. Code § 41-1-3"),
    "WY": (2, False, "Wyo. Stat. § 2-6-112"),
}

# ── TRUST FORMATION REQUIREMENTS ────────────────────────────────────────────
# (trust_act, requires_written_instrument, statutory_citation)
TRUST_FORMATION_SYSTEM = {
    "AK": ("UTC", True,  "Alaska Stat. § 13.36.225"),
    "AL": ("UTC", True,  "Ala. Code § 19-3B-402"),
    "AR": ("UTC", True,  "Ark. Code Ann. § 28-73-402"),
    "AZ": ("UTC", True,  "A.R.S. § 14-10402"),
    "CA": ("CA_Prob", True, "Cal. Prob. Code § 15200"),
    "CO": ("UTC", True,  "C.R.S. § 15-16-402"),
    "CT": ("UTC", True,  "Conn. Gen. Stat. § 45a-499n"),
    "DE": ("DE_Trust", True, "12 Del. Code § 3501"),
    "FL": ("FL_Trust", True, "Fla. Stat. § 736.0402"),
    "GA": ("UTC", True,  "O.C.G.A. § 53-12-22"),
    "HI": ("UTC", True,  "HRS § 560:7-402"),
    "IA": ("UTC", True,  "Iowa Code § 633A.2402"),
    "ID": ("UTC", True,  "Idaho Code § 15-7-402"),
    "IL": ("UTC", True,  "760 ILCS 3/402"),
    "IN": ("UTC", True,  "Ind. Code § 30-4-2-1"),
    "KS": ("UTC", True,  "K.S.A. § 58a-402"),
    "KY": ("UTC", True,  "KRS § 386B.4-020"),
    "LA": ("LA_Trust", True, "La. Rev. Stat. § 9:1736"),
    "MA": ("UTC", True,  "Mass. Gen. Laws ch. 203E, § 402"),
    "MD": ("UTC", True,  "Md. Code, Est. & Trusts § 14.5-402"),
    "ME": ("UTC", True,  "18-B M.R.S. § 402"),
    "MI": ("UTC", True,  "MCL 700.7402"),
    "MN": ("UTC", True,  "Minn. Stat. § 501C.0402"),
    "MO": ("UTC", True,  "V.A.M.S. § 456.4-402"),
    "MS": ("UTC", True,  "Miss. Code Ann. § 91-8-402"),
    "MT": ("UTC", True,  "MCA § 72-38-402"),
    "NC": ("UTC", True,  "N.C. Gen. Stat. § 36C-4-402"),
    "ND": ("UTC", True,  "N.D. Cent. Code § 59-09-02"),
    "NE": ("UTC", True,  "Neb. Rev. Stat. § 30-3822"),
    "NH": ("UTC", True,  "RSA 564-B:4-402"),
    "NJ": ("UTC", True,  "N.J.S.A. 3B:31-18"),
    "NM": ("UTC", True,  "NMSA 1978, § 46A-4-402"),
    "NV": ("NV_Trust", True, "NRS 163.006"),
    "NY": ("NY_Trust", True, "EPTL § 7-1.1"),
    "OH": ("UTC", True,  "Ohio Rev. Code § 5804.02"),
    "OK": ("UTC", True,  "60 Okl. St. § 175.6a"),
    "OR": ("UTC", True,  "ORS 130.185"),
    "PA": ("UTC", True,  "20 Pa.C.S. § 7732"),
    "RI": ("UTC", True,  "R.I. Gen. Laws § 18-9.1-402"),
    "SC": ("UTC", True,  "S.C. Code § 62-7-402"),
    "SD": ("SD_Trust", True, "SDCL 55-2-1"),
    "TN": ("UTC", True,  "Tenn. Code Ann. § 35-15-402"),
    "TX": ("TX_Trust", True, "Tex. Prop. Code § 112.001"),
    "UT": ("UTC", True,  "Utah Code § 75-7-402"),
    "VA": ("UTC", True,  "Va. Code § 64.2-718"),
    "VT": ("UTC", True,  "14A V.S.A. § 402"),
    "WA": ("UTC", True,  "RCW 11.98.009"),
    "WI": ("UTC", True,  "Wis. Stat. § 701.0402"),
    "WV": ("UTC", True,  "W. Va. Code § 44D-4-402"),
    "WY": ("WY_Trust", True, "Wyo. Stat. § 4-10-402"),
}

# ── POWER OF ATTORNEY REQUIREMENTS ───────────────────────────────────────────
# (poa_act, requires_notarization, statutory_citation)
POWER_OF_ATTORNEY_SYSTEM = {
    "AK": ("UPOAA", True,  "Alaska Stat. § 13.26.332"),
    "AL": ("UPOAA", True,  "Ala. Code § 26-1A-105"),
    "AR": ("UPOAA", True,  "Ark. Code Ann. § 28-68-105"),
    "AZ": ("UPOAA", True,  "A.R.S. § 14-5501"),
    "CA": ("CA_POA", True,  "Cal. Prob. Code § 4121"),
    "CO": ("UPOAA", True,  "C.R.S. § 15-14-705"),
    "CT": ("UPOAA", True,  "Conn. Gen. Stat. § 1-350d"),
    "DE": ("UPOAA", True,  "12 Del. Code § 49A-105"),
    "FL": ("FL_POA", True,  "Fla. Stat. § 709.2105"),
    "GA": ("UPOAA", True,  "O.C.G.A. § 10-6B-5"),
    "HI": ("UPOAA", True,  "HRS § 551E-3"),
    "IA": ("UPOAA", True,  "Iowa Code § 633B.105"),
    "ID": ("UPOAA", True,  "Idaho Code § 15-12-105"),
    "IL": ("IL_POA", True,  "755 ILCS 45/2-3"),
    "IN": ("UPOAA", True,  "Ind. Code § 30-5-4-1"),
    "KS": ("UPOAA", True,  "K.S.A. § 58-650"),
    "KY": ("UPOAA", True,  "KRS § 457.050"),
    "LA": ("LA_POA", True,  "La. Rev. Stat. § 9:3890"),
    "MA": ("UPOAA", True,  "Mass. Gen. Laws ch. 190B, § 5-501"),
    "MD": ("UPOAA", True,  "Md. Code, Est. & Trusts § 17-101"),
    "ME": ("UPOAA", True,  "18-A M.R.S. § 5-501"),
    "MI": ("UPOAA", True,  "MCL 700.5501"),
    "MN": ("UPOAA", True,  "Minn. Stat. § 523.01"),
    "MO": ("UPOAA", True,  "V.A.M.S. § 404.700"),
    "MS": ("UPOAA", True,  "Miss. Code Ann. § 87-3-101"),
    "MT": ("UPOAA", True,  "MCA § 72-31-305"),
    "NC": ("UPOAA", True,  "N.C. Gen. Stat. § 32C-1-105"),
    "ND": ("UPOAA", True,  "N.D. Cent. Code § 30.1-30-05"),
    "NE": ("UPOAA", True,  "Neb. Rev. Stat. § 30-4005"),
    "NH": ("UPOAA", True,  "RSA 564-E:105"),
    "NJ": ("NJ_POA", True,  "N.J.S.A. 46:2B-8.9"),
    "NM": ("UPOAA", True,  "NMSA 1978, § 45-5B-105"),
    "NV": ("UPOAA", True,  "NRS 162A.200"),
    "NY": ("NY_POA", True,  "NY GOL § 5-1501B"),
    "OH": ("UPOAA", True,  "Ohio Rev. Code § 1337.25"),
    "OK": ("UPOAA", True,  "58 Okl. St. § 3002"),
    "OR": ("UPOAA", True,  "ORS 127.005"),
    "PA": ("PA_POA", True,  "20 Pa.C.S. § 5601"),
    "RI": ("UPOAA", True,  "R.I. Gen. Laws § 18-16-4"),
    "SC": ("UPOAA", True,  "S.C. Code § 62-8-105"),
    "SD": ("UPOAA", True,  "SDCL 59-7-2"),
    "TN": ("UPOAA", True,  "Tenn. Code Ann. § 34-6-109"),
    "TX": ("TX_POA", True,  "Tex. Est. Code § 751.0021"),
    "UT": ("UPOAA", True,  "Utah Code § 75-9-105"),
    "VA": ("UPOAA", True,  "Va. Code § 64.2-1603"),
    "VT": ("UPOAA", True,  "14 V.S.A. § 3503"),
    "WA": ("WA_POA", True,  "RCW 11.125.050"),
    "WI": ("UPOAA", True,  "Wis. Stat. § 244.05"),
    "WV": ("UPOAA", True,  "W. Va. Code § 39B-1-105"),
    "WY": ("UPOAA", True,  "Wyo. Stat. § 3-9-105"),
}

# ── HEALTHCARE DIRECTIVE REQUIREMENTS ────────────────────────────────────────
# (directive_type, witnesses_required, statutory_citation)
HEALTHCARE_DIRECTIVE_SYSTEM = {
    "AK": ("advance_directive", 2, "Alaska Stat. § 13.52.010"),
    "AL": ("advance_directive", 2, "Ala. Code § 22-8A-4"),
    "AR": ("advance_directive", 2, "Ark. Code Ann. § 20-13-104"),
    "AZ": ("advance_directive", 2, "A.R.S. § 36-3221"),
    "CA": ("advance_directive", 2, "Cal. Prob. Code § 4674"),
    "CO": ("advance_directive", 2, "C.R.S. § 15-18-104"),
    "CT": ("advance_directive", 2, "Conn. Gen. Stat. § 19a-575"),
    "DE": ("advance_directive", 2, "16 Del. Code § 2503"),
    "FL": ("advance_directive", 2, "Fla. Stat. § 765.302"),
    "GA": ("advance_directive", 2, "O.C.G.A. § 31-32-5"),
    "HI": ("advance_directive", 2, "HRS § 327E-3"),
    "IA": ("advance_directive", 2, "Iowa Code § 144A.3"),
    "ID": ("advance_directive", 2, "Idaho Code § 39-4505"),
    "IL": ("advance_directive", 2, "755 ILCS 35/2"),
    "IN": ("advance_directive", 2, "Ind. Code § 16-36-1-7"),
    "KS": ("advance_directive", 2, "K.S.A. § 65-28,103"),
    "KY": ("advance_directive", 2, "KRS § 311.625"),
    "LA": ("advance_directive", 2, "La. Rev. Stat. § 40:1151.3"),
    "MA": ("healthcare_proxy", 2, "Mass. Gen. Laws ch. 201D, § 2"),
    "MD": ("advance_directive", 2, "Md. Code, Health-Gen. § 5-602"),
    "ME": ("advance_directive", 2, "18-A M.R.S. § 5-803"),
    "MI": ("patient_advocate", 2, "MCL 700.5506"),
    "MN": ("advance_directive", 2, "Minn. Stat. § 145C.03"),
    "MO": ("advance_directive", 2, "V.A.M.S. § 459.015"),
    "MS": ("advance_directive", 2, "Miss. Code Ann. § 41-41-209"),
    "MT": ("advance_directive", 2, "MCA § 50-9-103"),
    "NC": ("advance_directive", 2, "N.C. Gen. Stat. § 32A-16"),
    "ND": ("advance_directive", 2, "N.D. Cent. Code § 23-06.5-03"),
    "NE": ("advance_directive", 2, "Neb. Rev. Stat. § 30-3401"),
    "NH": ("advance_directive", 2, "RSA 137-J:14"),
    "NJ": ("advance_directive", 2, "N.J.S.A. 26:2H-56"),
    "NM": ("advance_directive", 2, "NMSA 1978, § 24-7A-3"),
    "NV": ("advance_directive", 2, "NRS 162A.790"),
    "NY": ("healthcare_proxy", 2, "NY PHL § 2981"),
    "OH": ("advance_directive", 2, "Ohio Rev. Code § 1337.12"),
    "OK": ("advance_directive", 2, "63 Okl. St. § 3101.4"),
    "OR": ("advance_directive", 2, "ORS 127.531"),
    "PA": ("advance_directive", 2, "20 Pa.C.S. § 5404"),
    "RI": ("advance_directive", 2, "R.I. Gen. Laws § 23-4.11-3"),
    "SC": ("advance_directive", 2, "S.C. Code § 44-77-50"),
    "SD": ("advance_directive", 2, "SDCL 34-12D-3"),
    "TN": ("advance_directive", 2, "Tenn. Code Ann. § 68-11-1803"),
    "TX": ("advance_directive", 2, "Tex. Health & Safety Code § 166.032"),
    "UT": ("advance_directive", 2, "Utah Code § 75-2a-107"),
    "VA": ("advance_directive", 2, "Va. Code § 54.1-2983"),
    "VT": ("advance_directive", 2, "18 V.S.A. § 9703"),
    "WA": ("advance_directive", 2, "RCW 70.122.030"),
    "WI": ("advance_directive", 2, "Wis. Stat. § 154.03"),
    "WV": ("advance_directive", 2, "W. Va. Code § 16-30-4"),
    "WY": ("advance_directive", 2, "Wyo. Stat. § 35-22-403"),
}

# ── PROBATE REQUIREMENTS ──────────────────────────────────────────────────────
# (probate_code, small_estate_threshold_usd, statutory_citation)
PROBATE_SYSTEM = {
    "AK": ("UPC",    50000,  "Alaska Stat. § 13.16.020"),
    "AL": ("non_UPC", 25000, "Ala. Code § 43-2-690"),
    "AR": ("non_UPC", 100000,"Ark. Code Ann. § 28-41-101"),
    "AZ": ("UPC",    75000,  "A.R.S. § 14-3971"),
    "CA": ("non_UPC", 184500,"Cal. Prob. Code § 13100"),
    "CO": ("UPC",    80000,  "C.R.S. § 15-12-1201"),
    "CT": ("non_UPC", 40000, "Conn. Gen. Stat. § 45a-273"),
    "DE": ("non_UPC", 30000, "12 Del. Code § 2306"),
    "FL": ("non_UPC", 75000, "Fla. Stat. § 735.201"),
    "GA": ("non_UPC", 10000, "O.C.G.A. § 53-2-40"),
    "HI": ("UPC",    100000, "HRS § 560:3-1201"),
    "IA": ("UPC",    100000, "Iowa Code § 633A.3302"),
    "ID": ("UPC",    100000, "Idaho Code § 15-3-1201"),
    "IL": ("non_UPC", 100000,"755 ILCS 5/25-1"),
    "IN": ("non_UPC", 50000, "Ind. Code § 29-1-8-1"),
    "KS": ("non_UPC", 40000, "K.S.A. § 59-1101"),
    "KY": ("non_UPC", 15000, "KRS § 395.455"),
    "LA": ("non_UPC", 125000,"La. Code Civ. Proc. art. 3431"),
    "MA": ("non_UPC", 25000, "Mass. Gen. Laws ch. 190B, § 3-1201"),
    "MD": ("non_UPC", 50000, "Md. Code, Est. & Trusts § 5-601"),
    "ME": ("UPC",    40000,  "18-A M.R.S. § 3-1201"),
    "MI": ("non_UPC", 15000, "MCL 700.3982"),
    "MN": ("UPC",    75000,  "Minn. Stat. § 524.3-1201"),
    "MO": ("non_UPC", 40000, "V.A.M.S. § 473.097"),
    "MS": ("non_UPC", 500,   "Miss. Code Ann. § 91-7-321"),
    "MT": ("UPC",    50000,  "MCA § 72-3-1101"),
    "NC": ("non_UPC", 20000, "N.C. Gen. Stat. § 28A-25-1"),
    "ND": ("UPC",    50000,  "N.D. Cent. Code § 30.1-23-01"),
    "NE": ("UPC",    50000,  "Neb. Rev. Stat. § 30-24,129"),
    "NH": ("non_UPC", 10000, "RSA 553:32"),
    "NJ": ("non_UPC", 20000, "N.J.S.A. 3B:10-3"),
    "NM": ("UPC",    50000,  "NMSA 1978, § 45-3-1201"),
    "NV": ("non_UPC", 25000, "NRS 146.070"),
    "NY": ("non_UPC", 50000, "SCPA § 1301"),
    "OH": ("non_UPC", 35000, "Ohio Rev. Code § 2113.03"),
    "OK": ("non_UPC", 50000, "58 Okl. St. § 393"),
    "OR": ("non_UPC", 275000,"ORS 114.515"),
    "PA": ("non_UPC", 50000, "20 Pa.C.S. § 3101"),
    "RI": ("non_UPC", 15000, "R.I. Gen. Laws § 33-24-1"),
    "SC": ("non_UPC", 25000, "S.C. Code § 62-3-1201"),
    "SD": ("UPC",    50000,  "SDCL 29A-3-1201"),
    "TN": ("non_UPC", 50000, "Tenn. Code Ann. § 30-4-102"),
    "TX": ("non_UPC", 75000, "Tex. Est. Code § 205.001"),
    "UT": ("UPC",    100000, "Utah Code § 75-3-1201"),
    "VA": ("non_UPC", 50000, "Va. Code § 64.2-601"),
    "VT": ("non_UPC", 45000, "14 V.S.A. § 1902"),
    "WA": ("non_UPC", 100000,"RCW 11.62.010"),
    "WI": ("non_UPC", 50000, "Wis. Stat. § 867.03"),
    "WV": ("non_UPC", 50000, "W. Va. Code § 44-1A-2"),
    "WY": ("UPC",    200000, "Wyo. Stat. § 2-1-201"),
}


def generate_validation_rules_sql(state: str, specialization: str) -> str:
    """Generate a single INSERT SQL statement for one estate planning rule."""
    now = datetime.now(timezone.utc).isoformat()

    # Rule name mirrors criminal_defense pattern: STATE-PRACTICE-SPEC
    spec_upper = specialization.upper().replace("_", "-")
    rule_name = f"{state}-ESTATE-PLANNING-{spec_upper}"
    validator_name = f"{state} Estate Planning - {specialization.replace('_', ' ').title()}"

    if specialization == "will_execution":
        witnesses, notarization, citation = WILL_EXECUTION_SYSTEM[state]
        config = {
            "witnesses_required": witnesses,
            "notarization_required": notarization,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "trust_formation":
        trust_act, req_written, citation = TRUST_FORMATION_SYSTEM[state]
        config = {
            "trust_act": trust_act,
            "requires_written_instrument": req_written,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "power_of_attorney":
        poa_act, req_notary, citation = POWER_OF_ATTORNEY_SYSTEM[state]
        config = {
            "poa_act": poa_act,
            "requires_notarization": req_notary,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "healthcare_directive":
        directive_type, witnesses, citation = HEALTHCARE_DIRECTIVE_SYSTEM[state]
        config = {
            "directive_type": directive_type,
            "witnesses_required": witnesses,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "probate":
        probate_code, threshold, citation = PROBATE_SYSTEM[state]
        config = {
            "probate_code": probate_code,
            "small_estate_threshold_usd": threshold,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    else:
        raise ValueError(f"Unknown specialization: {specialization}")

    config_json = json.dumps(config).replace("'", "''")
    rule_name_escaped = rule_name.replace("'", "''")
    validator_name_escaped = validator_name.replace("'", "''")

    return f"""
-- Estate Planning {specialization} rule for {state}
-- Generated: {now}

INSERT INTO draft.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, created_at, updated_at
) VALUES (
    '{rule_name_escaped}', 5, '{validator_name_escaped}', 'content_check', 'estate_planning',
    '{specialization}', 'general', 'state', '{state}',
    '{config_json}'::jsonb, 'error', 'needs_review', true, false, NOW(), NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    validator_config   = EXCLUDED.validator_config,
    review_status      = CASE WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified' ELSE EXCLUDED.review_status END,
    updated_at         = NOW();
"""


def generate_all_seeds() -> None:
    """Generate seed SQL files for all 50 states x 5 specializations."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    specializations = [
        "will_execution",
        "trust_formation",
        "power_of_attorney",
        "healthcare_directive",
        "probate",
    ]

    generated = 0
    for state in STATES:
        for spec in specializations:
            sql = generate_validation_rules_sql(state, spec)
            filename = f"estate_planning_{state.lower()}_{spec}.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(sql)
            generated += 1

    print(f"Generated {generated} seed files in {OUTPUT_DIR}/")
    return generated


def apply_seeds() -> None:
    """Apply all estate planning seed files to the database."""
    specializations = [
        "will_execution",
        "trust_formation",
        "power_of_attorney",
        "healthcare_directive",
        "probate",
    ]

    ok_count = 0
    fail_count = 0

    for state in STATES:
        for spec in specializations:
            filename = f"estate_planning_{state.lower()}_{spec}.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)

            if not os.path.exists(filepath):
                print(f"  MISSING: {filename}")
                fail_count += 1
                continue

            try:
                with open(filepath, "rb") as f:
                    sql_bytes = f.read()

                result = subprocess.run(
                    ["psql", DB_URL, "-v", "ON_ERROR_STOP=1"],
                    input=sql_bytes,
                    capture_output=True,
                    timeout=30,
                )

                if result.returncode == 0:
                    ok_count += 1
                    print(f"  OK: {state} {spec}")
                else:
                    fail_count += 1
                    err = result.stderr.decode("utf-8", errors="replace")[:200]
                    print(f"  FAIL: {state} {spec} — {err}")

            except Exception as e:
                fail_count += 1
                print(f"  ERROR: {state} {spec} — {e}")

    print(f"\nResults: {ok_count} OK, {fail_count} FAIL")
    return ok_count, fail_count


if __name__ == "__main__":
    print("=== Estate Planning Seed Generator ===")
    print(f"States: {len(STATES)}, Specializations: 5, Total rules: {len(STATES) * 5}")
    print()

    print("Step 1: Generating SQL seed files...")
    generate_all_seeds()

    print("\nStep 2: Applying seeds to database...")
    apply_seeds()
