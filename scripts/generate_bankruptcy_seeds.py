"""
Generate Bankruptcy Law domain seeds for all 50 US states.
Covers:
  - chapter_7_exemptions     (homestead, vehicle, wildcard exemption amounts + opt-out status)
  - chapter_13_eligibility   (secured/unsecured debt limits + plan length)
  - means_test_median        (state median income for 1-person household — IRS/UST published)
  - automatic_stay_state     (state utility shutoff / eviction stay protections)
  - discharge_exceptions_state (state-specific non-dischargeable debt rules)

250 rules total (50 states x 5 specializations)
All rules are routing/informational — no SOL timing buckets.
Citations are state-specific statutory/regulatory authorities.
Federal baseline: 11 U.S.C. §§ 522, 1325, 523, 362.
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

# ── CHAPTER 7 EXEMPTIONS ──────────────────────────────────────────────────────
# (opt_out_of_federal, homestead_exemption_usd, vehicle_exemption_usd, wildcard_exemption_usd, citation)
# opt_out_of_federal: True = state has opted out of federal exemption scheme (debtor MUST use state)
#                     False = debtor may choose federal OR state exemptions
# Amounts in USD. 0 = no exemption in that category under state law.
# Sources: State statutes + UST published exemption tables (2024–2026 adjusted figures).
CHAPTER_7_EXEMPTIONS_SYSTEM = {
    "AK": (False, 72900,   3750,  1348,  "Alaska Stat. § 09.38.010; § 09.38.020; § 09.38.030"),
    "AL": (True,  15500,   7750,  0,     "Ala. Code § 6-10-2; § 6-10-6 (no wildcard)"),
    "AR": (True,  None,    1200,  500,   "Ark. Const. Art. 9, §§ 3-6 (unlimited homestead for rural); Ark. Code Ann. § 16-66-218"),
    "AZ": (True,  150000,  6000,  0,     "A.R.S. § 33-1101; § 33-1125 (no wildcard)"),
    "CA": (False, 626400,  3625,  1550,  "Cal. Civ. Proc. Code § 704.730 (System 1); § 704.040; § 703.140(b)(5) (System 2 wildcard)"),
    "CO": (True,  250000,  7500,  0,     "C.R.S. § 38-41-201; § 13-54-102 (no wildcard)"),
    "CT": (False, 75000,   3500,  1000,  "Conn. Gen. Stat. § 52-352b"),
    "DE": (True,  0,       500,   25000, "Del. Code tit. 10, § 4902; § 4914 (no homestead — $25K wildcard)"),
    "FL": (True,  None,    1000,  4000,  "Fla. Const. Art. X, § 4 (unlimited homestead); Fla. Stat. § 222.25"),
    "GA": (True,  21500,   5000,  1200,  "O.C.G.A. § 44-13-100"),
    "HI": (False, 30000,   2575,  0,     "Haw. Rev. Stat. § 651-92; § 651-121 (no wildcard)"),
    "IA": (True,  None,    7000,  0,     "Iowa Code § 499A.18; § 627.6 (unlimited homestead; no wildcard)"),
    "ID": (True,  100000,  7000,  800,   "Idaho Code § 55-1003; § 11-605; § 11-603"),
    "IL": (True,  15000,   2400,  4000,  "735 ILCS 5/12-901; 5/12-1001"),
    "IN": (True,  19300,   10250, 0,     "Ind. Code § 34-55-10-2 (no wildcard — combined real/personal $19,300)"),
    "KS": (True,  None,    20000, 0,     "K.S.A. § 60-2301 (unlimited homestead); § 60-2304 (no wildcard)"),
    "KY": (True,  5000,    2500,  1000,  "KRS § 427.060; § 427.010"),
    "LA": (True,  35000,   7500,  0,     "La. Rev. Stat. § 20:1; § 13:3881 (no wildcard)"),
    "MA": (False, 500000,  7500,  0,     "Mass. Gen. Laws ch. 188, § 1; ch. 235, § 34 (no wildcard)"),
    "MD": (True,  0,       6000,  6000,  "Md. Code, Cts. & Jud. Proc. § 11-504 (no homestead exemption)"),
    "ME": (False, 47500,   5000,  400,   "14 M.R.S. § 4422"),
    "MI": (False, 38225,   3725,  0,     "MCL 600.5451 (no wildcard)"),
    "MN": (True,  480000,  5000,  0,     "Minn. Stat. § 510.01; § 550.37 (no wildcard)"),
    "MO": (True,  15000,   3000,  1250,  "V.A.M.S. § 513.430; § 513.475"),
    "MS": (True,  75000,   10000, 0,     "Miss. Code Ann. § 85-3-21; § 85-3-1 (no wildcard)"),
    "MT": (True,  350000,  4000,  800,   "Mont. Code Ann. § 70-32-101; § 25-13-608"),
    "NC": (True,  35000,   3500,  5000,  "N.C. Gen. Stat. § 1C-1601"),
    "ND": (True,  100000,  32000, 0,     "N.D. Cent. Code § 47-18-01; § 28-22-03 (no wildcard)"),
    "NE": (True,  60000,   3775,  2500,  "Neb. Rev. Stat. § 40-101; § 25-1552; § 25-1556"),
    "NH": (False, 120000,  10000, 1000,  "RSA 480:1; RSA 511:2"),
    "NJ": (False, 0,       1000,  1000,  "N.J.S.A. 2A:17-19 (no homestead exemption)"),
    "NM": (False, 60000,   4000,  500,   "NMSA 1978, § 42-10-9; § 42-10-1"),
    "NV": (True,  605000,  15000, 0,     "NRS 115.010; NRS 21.090 (no wildcard)"),
    "NY": (True,  89975,   4450,  1175,  "NY CPLR § 5206; NY Debt. & Cred. Law § 283"),
    "OH": (True,  136925,  4450,  1325,  "Ohio Rev. Code § 2329.66"),
    "OK": (True,  None,    7500,  0,     "Okla. Const. Art. XII, § 1 (unlimited homestead); 31 Okl. St. § 1 (no wildcard)"),
    "OR": (True,  40000,   3000,  400,   "ORS 18.395; ORS 18.345"),
    "PA": (False, 0,       300,   300,   "42 Pa. C.S. § 8123 (no homestead exemption)"),
    "RI": (False, 500000,  12350, 0,     "R.I. Gen. Laws § 9-26-4.1; § 9-26-4 (no wildcard)"),
    "SC": (True,  63075,   6325,  1325,  "S.C. Code § 15-41-30"),
    "SD": (True,  None,    6000,  7000,  "SDCL 43-31-4 (unlimited homestead); SDCL 43-45-4"),
    "TN": (True,  5000,    10000, 0,     "Tenn. Code Ann. § 26-2-301; § 26-2-102 (no wildcard)"),
    "TX": (True,  None,    0,     0,     "Tex. Prop. Code § 41.001 (unlimited homestead); § 42.001 — vehicle included in personal property $60K)"),
    "UT": (True,  42700,   3500,  0,     "Utah Code § 78B-5-503; § 78B-5-505 (no wildcard)"),
    "VA": (True,  25000,   6000,  500,   "Va. Code § 34-4; § 34-26"),
    "VT": (False, 125000,  2500,  700,   "27 V.S.A. § 101; 12 V.S.A. § 2740"),
    "WA": (True,  125000,  3250,  3000,  "RCW 6.13.010; RCW 6.15.010"),
    "WI": (False, 75000,   4000,  0,     "Wis. Stat. § 815.20; § 815.18 (no wildcard)"),
    "WV": (True,  25000,   2400,  800,   "W. Va. Code § 38-10-4; § 38-8-1"),
    "WY": (True,  20000,   5000,  0,     "Wyo. Stat. § 1-20-101; § 1-20-106 (no wildcard)"),
}

# ── CHAPTER 13 ELIGIBILITY ────────────────────────────────────────────────────
# (secured_debt_limit_usd, unsecured_debt_limit_usd, plan_length_years_standard, citation)
# As of 2024: SBRA raised Ch.13 limits; Bankruptcy Threshold Adjustment Act (2022).
# Federal limits apply uniformly; state-specific notes where applicable.
# secured_debt_limit_usd and unsecured_debt_limit_usd: current federal limits
# (adjusted triannually by 11 U.S.C. § 1325(b) and inflation adjustments).
CHAPTER_13_ELIGIBILITY_SYSTEM = {
    "AK": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4); Bankruptcy Threshold Adjustment and Technical Corrections Act (2022)"),
    "AL": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "AR": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "AZ": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "CA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4); N.D. Cal. Local Rule 3015-1"),
    "CO": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "CT": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "DE": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "FL": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4); M.D. Fla. Local Rule 3015-1"),
    "GA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "HI": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "IA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "ID": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "IL": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4); N.D. Ill. Local Rule 3015-1"),
    "IN": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "KS": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "KY": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "LA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MD": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "ME": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MI": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MN": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MO": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MS": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "MT": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NC": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "ND": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NE": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NH": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NJ": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NM": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NV": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "NY": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4); S.D.N.Y. Local Bankr. Rule 3015-1"),
    "OH": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "OK": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "OR": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "PA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "RI": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "SC": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "SD": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "TN": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "TX": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4); S.D. Tex. Local Bankr. Rule 3015"),
    "UT": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "VA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "VT": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "WA": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "WI": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "WV": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
    "WY": (2750000, 1375000, 5, "11 U.S.C. § 1325(b)(4)"),
}

# ── MEANS TEST MEDIAN INCOME (1-PERSON HOUSEHOLD) ─────────────────────────────
# (median_income_1person_usd_annual, census_period, citation)
# Source: U.S. Trustee Program — Census Bureau data applied to 11 U.S.C. § 707(b)(7).
# Figures effective April 1, 2024 (most recent UST published table).
# Annual figure = monthly median × 12.
MEANS_TEST_MEDIAN_SYSTEM = {
    "AK": (75204,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data AK Apr. 2024"),
    "AL": (49596,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data AL Apr. 2024"),
    "AR": (47532,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data AR Apr. 2024"),
    "AZ": (59652,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data AZ Apr. 2024"),
    "CA": (72552,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data CA Apr. 2024"),
    "CO": (69372,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data CO Apr. 2024"),
    "CT": (77364,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data CT Apr. 2024"),
    "DE": (64536,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data DE Apr. 2024"),
    "FL": (57360,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data FL Apr. 2024"),
    "GA": (56268,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data GA Apr. 2024"),
    "HI": (79920,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data HI Apr. 2024"),
    "IA": (59364,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data IA Apr. 2024"),
    "ID": (54084,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data ID Apr. 2024"),
    "IL": (63648,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data IL Apr. 2024"),
    "IN": (56208,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data IN Apr. 2024"),
    "KS": (59256,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data KS Apr. 2024"),
    "KY": (51420,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data KY Apr. 2024"),
    "LA": (50916,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data LA Apr. 2024"),
    "MA": (83784,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MA Apr. 2024"),
    "MD": (81048,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MD Apr. 2024"),
    "ME": (58620,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data ME Apr. 2024"),
    "MI": (59556,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MI Apr. 2024"),
    "MN": (73884,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MN Apr. 2024"),
    "MO": (55296,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MO Apr. 2024"),
    "MS": (44460,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MS Apr. 2024"),
    "MT": (56520,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data MT Apr. 2024"),
    "NC": (57768,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NC Apr. 2024"),
    "ND": (67380,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data ND Apr. 2024"),
    "NE": (62520,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NE Apr. 2024"),
    "NH": (79068,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NH Apr. 2024"),
    "NJ": (79716,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NJ Apr. 2024"),
    "NM": (52500,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NM Apr. 2024"),
    "NV": (61116,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NV Apr. 2024"),
    "NY": (70008,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data NY Apr. 2024"),
    "OH": (57468,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data OH Apr. 2024"),
    "OK": (53568,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data OK Apr. 2024"),
    "OR": (65628,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data OR Apr. 2024"),
    "PA": (63720,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data PA Apr. 2024"),
    "RI": (70332,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data RI Apr. 2024"),
    "SC": (54108,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data SC Apr. 2024"),
    "SD": (59568,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data SD Apr. 2024"),
    "TN": (52260,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data TN Apr. 2024"),
    "TX": (61080,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data TX Apr. 2024"),
    "UT": (65400,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data UT Apr. 2024"),
    "VA": (72780,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data VA Apr. 2024"),
    "VT": (65556,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data VT Apr. 2024"),
    "WA": (76140,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data WA Apr. 2024"),
    "WI": (63072,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data WI Apr. 2024"),
    "WV": (48480,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data WV Apr. 2024"),
    "WY": (67980,  "UST April 2024", "11 U.S.C. § 707(b)(7); UST Means Test Data WY Apr. 2024"),
}

# ── AUTOMATIC STAY STATE PROTECTIONS ─────────────────────────────────────────
# (utility_shutoff_stay_days, eviction_stay_applies, state_stay_statute, citation)
# Federal automatic stay: 11 U.S.C. § 362(a).
# utility_shutoff_stay_days: state law moratorium days beyond federal (11 U.S.C. § 366 gives 20 days).
# eviction_stay_applies: whether state law extends federal eviction stay protections further.
AUTOMATIC_STAY_STATE_SYSTEM = {
    "AK": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "AL": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "AR": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "AZ": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "CA": (30, True,  "Cal. Pub. Util. Code § 779.1",    "11 U.S.C. § 362(a); Cal. Pub. Util. Code § 779.1 (30-day utility protection)"),
    "CO": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "CT": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "DE": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "FL": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "GA": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "HI": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "IA": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "ID": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "IL": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "IN": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "KS": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "KY": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "LA": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "MA": (30, True,  "Mass. Gen. Laws ch. 164, § 124A", "11 U.S.C. § 362(a); Mass. Gen. Laws ch. 164, § 124A (extended utility protection)"),
    "MD": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "ME": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "MI": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "MN": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "MO": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "MS": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "MT": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NC": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "ND": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NE": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NH": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NJ": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NM": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NV": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "NY": (30, True,  "NY Pub. Serv. Law § 32(1)",       "11 U.S.C. § 362(a); NY Pub. Serv. Law § 32(1) (30-day utility protection)"),
    "OH": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "OK": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "OR": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "PA": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "RI": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "SC": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "SD": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "TN": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "TX": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "UT": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "VA": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "VT": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "WA": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "WI": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "WV": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
    "WY": (20, True,  "No state-specific extension",     "11 U.S.C. § 362(a); § 366 (federal only)"),
}

# ── DISCHARGE EXCEPTIONS STATE RULES ─────────────────────────────────────────
# (state_alimony_non_dischargeable, state_tax_lien_survives, state_specific_exception, citation)
# Federal non-dischargeables: 11 U.S.C. § 523(a).
# state_alimony_non_dischargeable: always True (mirrors federal § 523(a)(5))
# state_tax_lien_survives: True = state tax lien survives Ch.7 discharge (in rem)
# state_specific_exception: notable state-specific rule beyond federal § 523
DISCHARGE_EXCEPTIONS_STATE_SYSTEM = {
    "AK": (True, True,  "Criminal restitution (AS § 12.55.051)",                          "11 U.S.C. § 523(a); AS § 12.55.051 (restitution non-dischargeable)"),
    "AL": (True, True,  "Court-ordered fines under Ala. Code § 15-18-65",                 "11 U.S.C. § 523(a); Ala. Code § 15-18-65"),
    "AR": (True, True,  "Criminal restitution (Ark. Code Ann. § 5-4-205)",                "11 U.S.C. § 523(a); Ark. Code Ann. § 5-4-205"),
    "AZ": (True, True,  "Restitution (A.R.S. § 13-603); HOA assessments (A.R.S. § 33-1807)", "11 U.S.C. § 523(a); A.R.S. § 13-603; § 33-1807"),
    "CA": (True, True,  "Cal. Fam. Code § 2622 (divorce attorney fees); Cal. Veh. Code § 17158", "11 U.S.C. § 523(a); Cal. Fam. Code § 2622"),
    "CO": (True, True,  "Restitution (C.R.S. § 18-1.3-603); HOA liens (C.R.S. § 38-33.3-316)", "11 U.S.C. § 523(a); C.R.S. § 18-1.3-603"),
    "CT": (True, True,  "Criminal restitution (Conn. Gen. Stat. § 54-56e)",               "11 U.S.C. § 523(a); Conn. Gen. Stat. § 54-56e"),
    "DE": (True, True,  "Restitution (11 Del. Code § 4106)",                              "11 U.S.C. § 523(a); 11 Del. Code § 4106"),
    "FL": (True, True,  "Restitution (Fla. Stat. § 775.089); HOA fees (§ 718.116)",       "11 U.S.C. § 523(a); Fla. Stat. § 775.089"),
    "GA": (True, True,  "Restitution (O.C.G.A. § 17-14-1)",                               "11 U.S.C. § 523(a); O.C.G.A. § 17-14-1"),
    "HI": (True, True,  "Restitution (HRS § 706-646)",                                    "11 U.S.C. § 523(a); HRS § 706-646"),
    "IA": (True, True,  "Restitution (Iowa Code § 910.2)",                                 "11 U.S.C. § 523(a); Iowa Code § 910.2"),
    "ID": (True, True,  "Restitution (Idaho Code § 19-5304)",                             "11 U.S.C. § 523(a); Idaho Code § 19-5304"),
    "IL": (True, True,  "Restitution (730 ILCS 5/5-5-6); condo fees (765 ILCS 605/9.2)", "11 U.S.C. § 523(a); 730 ILCS 5/5-5-6"),
    "IN": (True, True,  "Restitution (Ind. Code § 35-50-5-3)",                            "11 U.S.C. § 523(a); Ind. Code § 35-50-5-3"),
    "KS": (True, True,  "Restitution (K.S.A. § 21-6604)",                                 "11 U.S.C. § 523(a); K.S.A. § 21-6604"),
    "KY": (True, True,  "Restitution (KRS § 532.032)",                                    "11 U.S.C. § 523(a); KRS § 532.032"),
    "LA": (True, True,  "Restitution (La. Rev. Stat. § 46:1816)",                         "11 U.S.C. § 523(a); La. Rev. Stat. § 46:1816"),
    "MA": (True, True,  "Restitution (Mass. Gen. Laws ch. 258B, § 3); condo (ch. 183A, § 6)", "11 U.S.C. § 523(a); Mass. Gen. Laws ch. 258B, § 3"),
    "MD": (True, True,  "Restitution (Md. Code, Crim. Proc. § 11-603)",                   "11 U.S.C. § 523(a); Md. Code, Crim. Proc. § 11-603"),
    "ME": (True, True,  "Restitution (17-A M.R.S. § 1329)",                               "11 U.S.C. § 523(a); 17-A M.R.S. § 1329"),
    "MI": (True, True,  "Restitution (MCL 780.766); condo fees (MCL 559.206)",            "11 U.S.C. § 523(a); MCL 780.766"),
    "MN": (True, True,  "Restitution (Minn. Stat. § 611A.04)",                            "11 U.S.C. § 523(a); Minn. Stat. § 611A.04"),
    "MO": (True, True,  "Restitution (V.A.M.S. § 559.105)",                               "11 U.S.C. § 523(a); V.A.M.S. § 559.105"),
    "MS": (True, True,  "Restitution (Miss. Code Ann. § 99-37-1)",                        "11 U.S.C. § 523(a); Miss. Code Ann. § 99-37-1"),
    "MT": (True, True,  "Restitution (MCA § 46-18-241)",                                  "11 U.S.C. § 523(a); MCA § 46-18-241"),
    "NC": (True, True,  "Restitution (N.C. Gen. Stat. § 15A-1340.35); HOA (§ 47F-3-116)", "11 U.S.C. § 523(a); N.C. Gen. Stat. § 15A-1340.35"),
    "ND": (True, True,  "Restitution (N.D. Cent. Code § 12.1-32-08)",                     "11 U.S.C. § 523(a); N.D. Cent. Code § 12.1-32-08"),
    "NE": (True, True,  "Restitution (Neb. Rev. Stat. § 29-2280)",                        "11 U.S.C. § 523(a); Neb. Rev. Stat. § 29-2280"),
    "NH": (True, True,  "Restitution (RSA 651:63)",                                       "11 U.S.C. § 523(a); RSA 651:63"),
    "NJ": (True, True,  "Restitution (N.J.S.A. 2C:44-2); condo (N.J.S.A. 46:8B-21)",     "11 U.S.C. § 523(a); N.J.S.A. 2C:44-2"),
    "NM": (True, True,  "Restitution (NMSA 1978, § 31-17-1)",                             "11 U.S.C. § 523(a); NMSA 1978, § 31-17-1"),
    "NV": (True, True,  "Restitution (NRS 176.033); HOA super-priority (NRS 116.3116)",   "11 U.S.C. § 523(a); NRS 176.033"),
    "NY": (True, True,  "Restitution (NY Penal Law § 60.27); condo (NY Real Prop. § 339-z)", "11 U.S.C. § 523(a); NY Penal Law § 60.27"),
    "OH": (True, True,  "Restitution (Ohio Rev. Code § 2929.18)",                         "11 U.S.C. § 523(a); Ohio Rev. Code § 2929.18"),
    "OK": (True, True,  "Restitution (22 Okl. St. § 991f)",                               "11 U.S.C. § 523(a); 22 Okl. St. § 991f"),
    "OR": (True, True,  "Restitution (ORS 137.106)",                                      "11 U.S.C. § 523(a); ORS 137.106"),
    "PA": (True, True,  "Restitution (18 Pa. C.S. § 1106); condo (68 Pa. C.S. § 3315)",  "11 U.S.C. § 523(a); 18 Pa. C.S. § 1106"),
    "RI": (True, True,  "Restitution (R.I. Gen. Laws § 12-19-32)",                        "11 U.S.C. § 523(a); R.I. Gen. Laws § 12-19-32"),
    "SC": (True, True,  "Restitution (S.C. Code § 17-25-322)",                            "11 U.S.C. § 523(a); S.C. Code § 17-25-322"),
    "SD": (True, True,  "Restitution (SDCL 23A-28-2)",                                    "11 U.S.C. § 523(a); SDCL 23A-28-2"),
    "TN": (True, True,  "Restitution (Tenn. Code Ann. § 40-35-304)",                      "11 U.S.C. § 523(a); Tenn. Code Ann. § 40-35-304"),
    "TX": (True, True,  "Restitution (Tex. Code Crim. Proc. Art. 42.037)",                "11 U.S.C. § 523(a); Tex. Code Crim. Proc. Art. 42.037"),
    "UT": (True, True,  "Restitution (Utah Code § 77-38a-302)",                           "11 U.S.C. § 523(a); Utah Code § 77-38a-302"),
    "VA": (True, True,  "Restitution (Va. Code § 19.2-305)",                              "11 U.S.C. § 523(a); Va. Code § 19.2-305"),
    "VT": (True, True,  "Restitution (13 V.S.A. § 7043)",                                 "11 U.S.C. § 523(a); 13 V.S.A. § 7043"),
    "WA": (True, True,  "Restitution (RCW 9.94A.750); HOA super-priority (RCW 64.34.364)", "11 U.S.C. § 523(a); RCW 9.94A.750"),
    "WI": (True, True,  "Restitution (Wis. Stat. § 973.20)",                              "11 U.S.C. § 523(a); Wis. Stat. § 973.20"),
    "WV": (True, True,  "Restitution (W. Va. Code § 61-11A-4)",                           "11 U.S.C. § 523(a); W. Va. Code § 61-11A-4"),
    "WY": (True, True,  "Restitution (Wyo. Stat. § 7-9-102)",                             "11 U.S.C. § 523(a); Wyo. Stat. § 7-9-102"),
}


def generate_validation_rules_sql(state: str, specialization: str) -> str:
    """Generate a single INSERT SQL statement for one bankruptcy law rule."""
    now = datetime.now(timezone.utc).isoformat()

    spec_upper = specialization.upper().replace("_", "-")
    rule_name = f"{state}-BANKRUPTCY-{spec_upper}"
    validator_name = f"{state} Bankruptcy - {specialization.replace('_', ' ').title()}"

    if specialization == "chapter_7_exemptions":
        opt_out, homestead, vehicle, wildcard, citation = CHAPTER_7_EXEMPTIONS_SYSTEM[state]
        config = {
            "opt_out_of_federal_exemptions": opt_out,
            "homestead_exemption_usd": homestead,
            "vehicle_exemption_usd": vehicle,
            "wildcard_exemption_usd": wildcard,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "chapter_13_eligibility":
        secured, unsecured, plan_yrs, citation = CHAPTER_13_ELIGIBILITY_SYSTEM[state]
        config = {
            "secured_debt_limit_usd": secured,
            "unsecured_debt_limit_usd": unsecured,
            "plan_length_years_standard": plan_yrs,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "means_test_median":
        median, period, citation = MEANS_TEST_MEDIAN_SYSTEM[state]
        config = {
            "median_income_1person_usd_annual": median,
            "census_period": period,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "automatic_stay_state":
        utility_days, eviction_stay, state_statute, citation = AUTOMATIC_STAY_STATE_SYSTEM[state]
        config = {
            "utility_shutoff_stay_days": utility_days,
            "eviction_stay_applies": eviction_stay,
            "state_stay_statute": state_statute,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "discharge_exceptions_state":
        alimony_nd, tax_lien, state_exception, citation = DISCHARGE_EXCEPTIONS_STATE_SYSTEM[state]
        config = {
            "state_alimony_non_dischargeable": alimony_nd,
            "state_tax_lien_survives": tax_lien,
            "state_specific_exception": state_exception,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    else:
        raise ValueError(f"Unknown specialization: {specialization}")

    config_json = json.dumps(config).replace("'", "''")
    rule_name_escaped = rule_name.replace("'", "''")
    validator_name_escaped = validator_name.replace("'", "''")

    return f"""
-- Bankruptcy {specialization} rule for {state}
-- Generated: {now}

INSERT INTO draft.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, created_at, updated_at
) VALUES (
    '{rule_name_escaped}', 5, '{validator_name_escaped}', 'content_check', 'bankruptcy',
    '{specialization}', 'general', 'state', '{state}',
    '{config_json}'::jsonb, 'error', 'needs_review', true, false, NOW(), NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    validator_config   = EXCLUDED.validator_config,
    review_status      = CASE WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified' ELSE EXCLUDED.review_status END,
    updated_at         = NOW();
"""


def generate_all_seeds() -> int:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    specializations = [
        "chapter_7_exemptions",
        "chapter_13_eligibility",
        "means_test_median",
        "automatic_stay_state",
        "discharge_exceptions_state",
    ]
    generated = 0
    for state in STATES:
        for spec in specializations:
            sql = generate_validation_rules_sql(state, spec)
            filename = f"bankruptcy_{state.lower()}_{spec}.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(sql)
            generated += 1
    print(f"Generated {generated} seed files in {OUTPUT_DIR}/")
    return generated


def apply_seeds() -> tuple:
    specializations = [
        "chapter_7_exemptions",
        "chapter_13_eligibility",
        "means_test_median",
        "automatic_stay_state",
        "discharge_exceptions_state",
    ]
    ok_count = 0
    fail_count = 0

    for state in STATES:
        for spec in specializations:
            filename = f"bankruptcy_{state.lower()}_{spec}.sql"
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
    print("=== Bankruptcy Law Seed Generator ===")
    print(f"States: {len(STATES)}, Specializations: 5, Total rules: {len(STATES) * 5}")
    print()
    print("Step 1: Generating SQL seed files...")
    generate_all_seeds()
    print("\nStep 2: Applying seeds to database...")
    apply_seeds()
