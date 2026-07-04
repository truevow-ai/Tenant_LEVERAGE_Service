"""
Generate Employment Law domain seeds for all 50 US states.
Covers:
  - employment_discrimination  (protected classes + agency)
  - wrongful_termination       (at-will exceptions recognized)
  - wage_theft                 (min wage + overtime statute)
  - workers_comp_employment    (workers comp system type)
  - fmla_state                 (state FMLA/leave expansion)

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

# ── EMPLOYMENT DISCRIMINATION ─────────────────────────────────────────────────
# (state_agency, state_law_name, statutory_citation)
# All states enforce Title VII + ADA + ADEA at federal level;
# this captures the primary state-level enforcement agency and statute.
EMPLOYMENT_DISCRIMINATION_SYSTEM = {
    "AK": ("ASCHR", "Alaska Human Rights Law", "AS § 18.80.220"),
    "AL": ("EEOC_only", "No State FEPA", "42 U.S.C. § 2000e (federal only)"),
    "AR": ("ACRC", "Arkansas Civil Rights Act", "Ark. Code Ann. § 16-123-107"),
    "AZ": ("ACRD", "Arizona Civil Rights Act", "A.R.S. § 41-1463"),
    "CA": ("DFEH", "FEHA", "Cal. Gov. Code § 12940"),
    "CO": ("CCRD", "Colorado Anti-Discrimination Act", "C.R.S. § 24-34-402"),
    "CT": ("CHRO", "Connecticut Fair Employment Practices Act", "Conn. Gen. Stat. § 46a-60"),
    "DE": ("DDOL", "Delaware Discrimination in Employment Act", "19 Del. Code § 711"),
    "FL": ("FCHR", "Florida Civil Rights Act", "Fla. Stat. § 760.10"),
    "GA": ("EEOC_only", "No State FEPA (limited)", "42 U.S.C. § 2000e (federal only)"),
    "HI": ("HCRC", "Hawaii Employment Practices Act", "HRS § 378-2"),
    "IA": ("ICRC", "Iowa Civil Rights Act", "Iowa Code § 216.6"),
    "ID": ("IHRC", "Idaho Human Rights Act", "Idaho Code § 67-5909"),
    "IL": ("IDHR", "Illinois Human Rights Act", "775 ILCS 5/2-102"),
    "IN": ("ICRC", "Indiana Civil Rights Law", "Ind. Code § 22-9-1-2"),
    "KS": ("KHRC", "Kansas Act Against Discrimination", "K.S.A. § 44-1009"),
    "KY": ("KCHR", "Kentucky Civil Rights Act", "KRS § 344.040"),
    "LA": ("LCHR", "Louisiana Employment Discrimination Law", "La. Rev. Stat. § 23:332"),
    "MA": ("MCAD", "Massachusetts Anti-Discrimination Law", "Mass. Gen. Laws ch. 151B, § 4"),
    "MD": ("MCCR", "Maryland Fair Employment Practices Act", "Md. Code, State Gov. § 20-606"),
    "ME": ("MHRC", "Maine Human Rights Act", "5 M.R.S. § 4572"),
    "MI": ("MDCR", "Michigan Elliott-Larsen Civil Rights Act", "MCL 37.2202"),
    "MN": ("MDHR", "Minnesota Human Rights Act", "Minn. Stat. § 363A.08"),
    "MO": ("MCHR", "Missouri Human Rights Act", "V.A.M.S. § 213.055"),
    "MS": ("EEOC_only", "No State FEPA", "42 U.S.C. § 2000e (federal only)"),
    "MT": ("MHRC", "Montana Human Rights Act", "MCA § 49-2-303"),
    "NC": ("NCDES", "North Carolina Equal Employment Practices Act", "N.C. Gen. Stat. § 143-422.2"),
    "ND": ("NDHRD", "North Dakota Human Rights Act", "N.D. Cent. Code § 14-02.4-03"),
    "NE": ("NEOC", "Nebraska Fair Employment Practice Act", "Neb. Rev. Stat. § 48-1104"),
    "NH": ("NHCHR", "New Hampshire Law Against Discrimination", "RSA 354-A:7"),
    "NJ": ("NJDCR", "New Jersey Law Against Discrimination", "N.J.S.A. 10:5-12"),
    "NM": ("NMHRD", "New Mexico Human Rights Act", "NMSA 1978, § 28-1-7"),
    "NV": ("NERC", "Nevada Equal Rights Commission Law", "NRS 613.330"),
    "NY": ("NYSDHR", "New York State Human Rights Law", "NY Exec. Law § 296"),
    "OH": ("OCRC", "Ohio Civil Rights Act", "Ohio Rev. Code § 4112.02"),
    "OK": ("OHRC", "Oklahoma Anti-Discrimination Act", "25 Okl. St. § 1302"),
    "OR": ("BOLI", "Oregon Unlawful Employment Practices", "ORS 659A.030"),
    "PA": ("PHRC", "Pennsylvania Human Relations Act", "43 P.S. § 955"),
    "RI": ("RICHR", "Rhode Island Fair Employment Practices Act", "R.I. Gen. Laws § 28-5-7"),
    "SC": ("SCHAC", "South Carolina Human Affairs Law", "S.C. Code § 1-13-80"),
    "SD": ("SDDLR", "South Dakota Human Relations Act", "SDCL 20-13-10"),
    "TN": ("THRC", "Tennessee Human Rights Act", "Tenn. Code Ann. § 4-21-401"),
    "TX": ("TWC", "Texas Commission on Human Rights Act", "Tex. Lab. Code § 21.051"),
    "UT": ("UALD", "Utah Antidiscrimination Act", "Utah Code § 34A-5-106"),
    "VA": ("DOLI", "Virginia Human Rights Act", "Va. Code § 2.2-3905"),
    "VT": ("VHRC", "Vermont Fair Employment Practices Act", "21 V.S.A. § 495"),
    "WA": ("WSHRC", "Washington Law Against Discrimination", "RCW 49.60.180"),
    "WI": ("WERD", "Wisconsin Fair Employment Act", "Wis. Stat. § 111.322"),
    "WV": ("WVHRC", "West Virginia Human Rights Act", "W. Va. Code § 5-11-9"),
    "WY": ("WYHRCA", "Wyoming Fair Employment Practices Act", "Wyo. Stat. § 27-9-105"),
}

# ── WRONGFUL TERMINATION ──────────────────────────────────────────────────────
# (at_will_rule, public_policy_exception, implied_contract_exception, statutory_citation)
# All US states are at-will by default; these track which common-law exceptions are recognized.
WRONGFUL_TERMINATION_SYSTEM = {
    "AK": ("at_will", True,  True,  "Hansen v. City of Anchorage, 797 P.2d 577 (Alaska 1990)"),
    "AL": ("at_will", True,  False, "Hoffman-La Roche v. Campbell, 512 So.2d 725 (Ala. 1987)"),
    "AR": ("at_will", True,  True,  "Sterling Drug v. Oxford, 294 Ark. 239 (1988)"),
    "AZ": ("at_will", True,  True,  "Wagenseller v. Scottsdale Memorial Hosp., 710 P.2d 1025 (Ariz. 1985)"),
    "CA": ("at_will", True,  True,  "Cal. Lab. Code § 2922; Tameny v. Atlantic Richfield, 27 Cal.3d 167 (1980)"),
    "CO": ("at_will", True,  True,  "Martin Marietta Corp. v. Lorenz, 823 P.2d 100 (Colo. 1992)"),
    "CT": ("at_will", True,  True,  "Conn. Gen. Stat. § 31-51m; Sheets v. Teddy's Frosted Foods, 179 Conn. 471 (1980)"),
    "DE": ("at_will", True,  True,  "Heller v. Dover Warehouse Market, 515 A.2d 178 (Del. Super. 1986)"),
    "FL": ("at_will", True,  False, "Fla. Stat. § 448.101; Smith v. Piezo Technology, 427 So.2d 182 (Fla. 1983)"),
    "GA": ("at_will", True,  False, "O.C.G.A. § 34-7-1; Borden v. Johnson, 196 Ga. App. 288 (1990)"),
    "HI": ("at_will", True,  True,  "Parnar v. Americana Hotels, 652 P.2d 625 (Haw. 1982)"),
    "IA": ("at_will", True,  True,  "Fogel v. Trs. of Iowa College, 446 N.W.2d 451 (Iowa 1989)"),
    "ID": ("at_will", True,  True,  "Harkness v. City of Burley, 110 Idaho 353 (1986)"),
    "IL": ("at_will", True,  True,  "Palmateer v. Int'l Harvester, 85 Ill.2d 124 (1981)"),
    "IN": ("at_will", True,  False, "Frampton v. Central Indiana Gas, 260 Ind. 249 (1973)"),
    "KS": ("at_will", True,  True,  "Murphy v. City of Topeka, 6 Kan. App.2d 488 (1981)"),
    "KY": ("at_will", True,  True,  "Firestone Textile Co. v. Meadows, 666 S.W.2d 730 (Ky. 1983)"),
    "LA": ("at_will", True,  False, "La. Rev. Stat. § 23:921; Thibodaux v. McFarlain, 558 So.2d 664 (La. App. 1990)"),
    "MA": ("at_will", True,  True,  "DeRose v. Putnam Mgmt., 398 Mass. 205 (1986)"),
    "MD": ("at_will", True,  False, "Adler v. American Standard, 291 Md. 31 (1981)"),
    "ME": ("at_will", True,  True,  "Larochelle v. Canteen Corp., 500 A.2d 128 (Me. 1985)"),
    "MI": ("at_will", True,  True,  "Toussaint v. Blue Cross, 408 Mich. 579 (1980)"),
    "MN": ("at_will", True,  True,  "Phipps v. Clark Oil & Refining, 408 N.W.2d 569 (Minn. 1987)"),
    "MO": ("at_will", True,  True,  "Boyle v. Vista Eyewear, 700 S.W.2d 859 (Mo. App. 1985)"),
    "MS": ("at_will", True,  False, "McArn v. Allied Bruce-Terminix, 626 So.2d 603 (Miss. 1993)"),
    "MT": ("statutory", True, True, "MCA § 39-2-904 (Wrongful Discharge from Employment Act — unique statutory protection)"),
    "NC": ("at_will", True,  False, "Coman v. Thomas Mfg., 325 N.C. 172 (1989)"),
    "ND": ("at_will", True,  True,  "Krein v. Marian Manor Nursing Home, 415 N.W.2d 793 (N.D. 1987)"),
    "NE": ("at_will", True,  False, "Wendeln v. Beatrice Manor, 271 Neb. 373 (2006)"),
    "NH": ("at_will", True,  True,  "Howard v. Dorr Woolen, 120 N.H. 295 (1980)"),
    "NJ": ("at_will", True,  True,  "Pierce v. Ortho Pharmaceutical, 84 N.J. 58 (1980)"),
    "NM": ("at_will", True,  True,  "Vigil v. Arzola, 102 N.M. 682 (App. 1984)"),
    "NV": ("at_will", True,  True,  "Hansen v. Harrah's, 100 Nev. 60 (1984)"),
    "NY": ("at_will", True,  False, "Murphy v. American Home Products, 58 N.Y.2d 293 (1983)"),
    "OH": ("at_will", True,  True,  "Greeley v. Miami Valley Maintenance, 49 Ohio St.3d 228 (1990)"),
    "OK": ("at_will", True,  False, "Burk v. K-Mart, 770 P.2d 24 (Okla. 1989)"),
    "OR": ("at_will", True,  True,  "ORS 659A.199; Nees v. Hocks, 272 Or. 210 (1975)"),
    "PA": ("at_will", True,  False, "Geary v. U.S. Steel, 456 Pa. 171 (1974)"),
    "RI": ("at_will", True,  True,  "Centredale Manor v. Plant Constr., 482 F.3d 34 (1st Cir. 2007)"),
    "SC": ("at_will", True,  True,  "Ludwick v. This Minute of Carolina, 337 S.E.2d 213 (S.C. 1985)"),
    "SD": ("at_will", True,  False, "Johnson v. Kreiser's, 433 N.W.2d 225 (S.D. 1988)"),
    "TN": ("at_will", True,  False, "Chism v. Mid-South Milling, 762 S.W.2d 552 (Tenn. 1988)"),
    "TX": ("at_will", True,  False, "Tex. Lab. Code § 451.001; Sabine Pilot Serv. v. Hauck, 687 S.W.2d 733 (Tex. 1985)"),
    "UT": ("at_will", True,  True,  "Berube v. Fashion Centre, 771 P.2d 1033 (Utah 1989)"),
    "VA": ("at_will", True,  False, "Bowman v. State Bank of Keysville, 229 Va. 534 (1985)"),
    "VT": ("at_will", True,  True,  "Payne v. Rozendaal, 147 Vt. 488 (1986)"),
    "WA": ("at_will", True,  True,  "Thompson v. St. Regis Paper, 102 Wash.2d 219 (1984)"),
    "WI": ("at_will", True,  True,  "Brockmeyer v. Dun & Bradstreet, 113 Wis.2d 561 (1983)"),
    "WV": ("at_will", True,  True,  "Harless v. First Nat'l Bank, 162 W. Va. 116 (1978)"),
    "WY": ("at_will", True,  False, "Allen v. Safeway Stores, 699 P.2d 277 (Wyo. 1985)"),
}

# ── WAGE THEFT / MINIMUM WAGE ─────────────────────────────────────────────────
# (state_min_wage_usd, overtime_statute, statutory_citation)
# Federal min wage $7.25/hr; states listed where higher or equal.
WAGE_THEFT_SYSTEM = {
    "AK": (11.73, "AS § 23.10.060",    "AS § 23.10.065"),
    "AL": (7.25,  "29 U.S.C. § 207",   "Ala. Code § 25-7-30 (no state OT law)"),
    "AR": (11.00, "29 U.S.C. § 207",   "Ark. Code Ann. § 11-4-210"),
    "AZ": (14.35, "A.R.S. § 23-363",   "A.R.S. § 23-363"),
    "CA": (17.00, "Cal. Lab. Code § 510", "Cal. Lab. Code § 1182.12"),
    "CO": (14.42, "C.R.S. § 8-6-104",  "C.R.S. § 8-6-109"),
    "CT": (16.35, "Conn. Gen. Stat. § 31-76c", "Conn. Gen. Stat. § 31-58"),
    "DE": (13.25, "29 U.S.C. § 207",   "19 Del. Code § 902"),
    "FL": (13.00, "29 U.S.C. § 207",   "Fla. Const. Art. X, § 24"),
    "GA": (7.25,  "29 U.S.C. § 207",   "O.C.G.A. § 34-4-3"),
    "HI": (14.00, "HRS § 387-3",       "HRS § 387-2"),
    "IA": (7.25,  "29 U.S.C. § 207",   "Iowa Code § 91D.1"),
    "ID": (7.25,  "29 U.S.C. § 207",   "Idaho Code § 44-1502"),
    "IL": (15.00, "820 ILCS 105/4a",   "820 ILCS 105/4"),
    "IN": (7.25,  "IC § 22-2-2-4",     "IC § 22-2-2-4"),
    "KS": (7.25,  "29 U.S.C. § 207",   "K.S.A. § 44-1203"),
    "KY": (7.25,  "KRS § 337.285",     "KRS § 337.275"),
    "LA": (7.25,  "29 U.S.C. § 207",   "La. Rev. Stat. § 23:631 (no state min wage)"),
    "MA": (15.00, "Mass. Gen. Laws ch. 151, § 1A", "Mass. Gen. Laws ch. 151, § 1"),
    "MD": (15.00, "Md. Code, Lab. & Empl. § 3-415", "Md. Code, Lab. & Empl. § 3-413"),
    "ME": (14.65, "26 M.R.S. § 664",   "26 M.R.S. § 664"),
    "MI": (10.33, "MCL 408.934a",      "MCL 408.934"),
    "MN": (10.85, "Minn. Stat. § 177.25", "Minn. Stat. § 177.24"),
    "MO": (12.30, "V.A.M.S. § 290.500", "V.A.M.S. § 290.502"),
    "MS": (7.25,  "29 U.S.C. § 207",   "Miss. Code Ann. (no state min wage)"),
    "MT": (10.55, "MCA § 39-3-405",    "MCA § 39-3-409"),
    "NC": (7.25,  "N.C. Gen. Stat. § 95-25.4", "N.C. Gen. Stat. § 95-25.3"),
    "ND": (7.25,  "N.D. Cent. Code § 34-06-03", "N.D. Cent. Code § 34-06-22"),
    "NE": (12.00, "Neb. Rev. Stat. § 48-1203", "Neb. Rev. Stat. § 48-1203"),
    "NH": (7.25,  "RSA 279:21",        "RSA 279:21"),
    "NJ": (15.49, "N.J.S.A. 34:11-56a4", "N.J.S.A. 34:11-56a4"),
    "NM": (12.00, "NMSA 1978, § 50-4-22", "NMSA 1978, § 50-4-22"),
    "NV": (12.00, "NRS 608.018",       "NRS 608.250"),
    "NY": (16.00, "NY Lab. Law § 160", "NY Lab. Law § 652"),
    "OH": (10.45, "Ohio Rev. Code § 4111.03", "Ohio Rev. Code § 4111.02"),
    "OK": (7.25,  "29 U.S.C. § 207",   "40 Okl. St. § 197.2"),
    "OR": (14.70, "ORS 652.020",       "ORS 653.025"),
    "PA": (7.25,  "43 P.S. § 333.104", "43 P.S. § 333.104"),
    "RI": (15.00, "R.I. Gen. Laws § 28-12-4.1", "R.I. Gen. Laws § 28-12-3"),
    "SC": (7.25,  "29 U.S.C. § 207",   "S.C. Code § 41-10-10 (no state min wage)"),
    "SD": (11.50, "29 U.S.C. § 207",   "SDCL 60-11-3"),
    "TN": (7.25,  "29 U.S.C. § 207",   "Tenn. Code Ann. § 50-2-102 (no state min wage)"),
    "TX": (7.25,  "29 U.S.C. § 207",   "Tex. Lab. Code § 62.051"),
    "UT": (7.25,  "Utah Code § 34-40-103", "Utah Code § 34-40-103"),
    "VA": (12.41, "Va. Code § 40.1-28.10", "Va. Code § 40.1-28.10"),
    "VT": (14.01, "21 V.S.A. § 384",   "21 V.S.A. § 384"),
    "WA": (16.66, "RCW 49.46.130",     "RCW 49.46.020"),
    "WI": (7.25,  "Wis. Stat. § 103.02", "Wis. Stat. § 104.02"),
    "WV": (8.75,  "W. Va. Code § 21-5C-3", "W. Va. Code § 21-5C-2"),
    "WY": (5.15,  "29 U.S.C. § 207",   "Wyo. Stat. § 27-4-202 (below federal — federal controls)"),
}

# ── WORKERS COMPENSATION (EMPLOYMENT CONTEXT) ─────────────────────────────────
# (wc_system_type, exclusive_remedy, statutory_citation)
# exclusive_remedy = True means workers comp bars most tort suits
WORKERS_COMP_EMPLOYMENT_SYSTEM = {
    "AK": ("state_fund_private", True,  "AS § 23.30.055"),
    "AL": ("private_only",       True,  "Ala. Code § 25-5-53"),
    "AR": ("private_only",       True,  "Ark. Code Ann. § 11-9-105"),
    "AZ": ("private_only",       True,  "A.R.S. § 23-1022"),
    "CA": ("private_only",       True,  "Cal. Lab. Code § 3600"),
    "CO": ("state_fund_private", True,  "C.R.S. § 8-41-102"),
    "CT": ("private_only",       True,  "Conn. Gen. Stat. § 31-284"),
    "DE": ("private_only",       True,  "19 Del. Code § 2304"),
    "FL": ("private_only",       True,  "Fla. Stat. § 440.11"),
    "GA": ("private_only",       True,  "O.C.G.A. § 34-9-11"),
    "HI": ("state_fund_private", True,  "HRS § 386-5"),
    "IA": ("private_only",       True,  "Iowa Code § 85.20"),
    "ID": ("state_fund_private", True,  "Idaho Code § 72-209"),
    "IL": ("private_only",       True,  "820 ILCS 305/5(a)"),
    "IN": ("private_only",       True,  "Ind. Code § 22-3-2-2"),
    "KS": ("private_only",       True,  "K.S.A. § 44-501b"),
    "KY": ("state_fund_private", True,  "KRS § 342.690"),
    "LA": ("private_only",       True,  "La. Rev. Stat. § 23:1032"),
    "MA": ("private_only",       True,  "Mass. Gen. Laws ch. 152, § 23"),
    "MD": ("state_fund_private", True,  "Md. Code, Lab. & Empl. § 9-509"),
    "ME": ("private_only",       True,  "39-A M.R.S. § 104"),
    "MI": ("private_only",       True,  "MCL 418.131"),
    "MN": ("private_only",       True,  "Minn. Stat. § 176.031"),
    "MO": ("state_fund_private", True,  "V.A.M.S. § 287.120"),
    "MS": ("private_only",       True,  "Miss. Code Ann. § 71-3-9"),
    "MT": ("state_fund_private", True,  "MCA § 39-71-411"),
    "NC": ("private_only",       True,  "N.C. Gen. Stat. § 97-10.1"),
    "ND": ("monopoly_state_fund",True,  "N.D. Cent. Code § 65-01-01"),
    "NE": ("private_only",       True,  "Neb. Rev. Stat. § 48-148"),
    "NH": ("private_only",       True,  "RSA 281-A:8"),
    "NJ": ("private_only",       True,  "N.J.S.A. 34:15-8"),
    "NM": ("private_only",       True,  "NMSA 1978, § 52-1-9"),
    "NV": ("private_only",       True,  "NRS 616A.020"),
    "NY": ("private_only",       True,  "NY Workers' Comp. Law § 29(6)"),
    "OH": ("monopoly_state_fund",True,  "Ohio Rev. Code § 4123.74"),
    "OK": ("private_only",       True,  "85A Okl. St. § 5"),
    "OR": ("state_fund_private", True,  "ORS 656.018"),
    "PA": ("state_fund_private", True,  "77 P.S. § 481"),
    "RI": ("private_only",       True,  "R.I. Gen. Laws § 28-29-20"),
    "SC": ("private_only",       True,  "S.C. Code § 42-1-540"),
    "SD": ("private_only",       True,  "SDCL 62-3-2"),
    "TN": ("private_only",       True,  "Tenn. Code Ann. § 50-6-108"),
    "TX": ("private_optional",   False, "Tex. Lab. Code § 406.034 (non-subscriber system — unique)"),
    "UT": ("private_only",       True,  "Utah Code § 34A-2-105"),
    "VA": ("private_only",       True,  "Va. Code § 65.2-307"),
    "VT": ("private_only",       True,  "21 V.S.A. § 622"),
    "WA": ("monopoly_state_fund",True,  "RCW 51.04.010"),
    "WI": ("private_only",       True,  "Wis. Stat. § 102.03"),
    "WV": ("monopoly_state_fund",True,  "W. Va. Code § 23-2-6"),
    "WY": ("monopoly_state_fund",True,  "Wyo. Stat. § 27-14-104"),
}

# ── STATE FMLA / PAID LEAVE EXPANSION ─────────────────────────────────────────
# (leave_law_name, paid_leave_available, max_weeks, statutory_citation)
FMLA_STATE_SYSTEM = {
    "AK": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "AL": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "AR": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "AZ": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "CA": ("CFRA + PFL",         True,  12,  "Cal. Gov. Code § 12945.2; UI Code § 3301"),
    "CO": ("FAMLI",              True,  12,  "C.R.S. § 8-13.3-503"),
    "CT": ("CTFMLA + PFML",      True,  12,  "Conn. Gen. Stat. § 31-51ll; § 31-49e"),
    "DE": ("PFML",               True,  12,  "19 Del. Code § 3701"),
    "FL": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "GA": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "HI": ("TDI + HFLL",         True,  4,   "HRS § 398-3"),
    "IA": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "ID": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "IL": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "IN": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "KS": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "KY": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "LA": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "MA": ("PFML",               True,  20,  "Mass. Gen. Laws ch. 175M, § 2"),
    "MD": ("FAMLI",              True,  12,  "Md. Code, Lab. & Empl. § 8.3-401"),
    "ME": ("PFML",               True,  12,  "26 M.R.S. § 848"),
    "MI": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "MN": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "MO": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "MS": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "MT": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "NC": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "ND": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "NE": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "NH": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "NJ": ("NJFLA + TDI/FLI",    True,  12,  "N.J.S.A. 34:11B-3; 43:21-25"),
    "NM": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "NV": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "NY": ("NYPFL",              True,  12,  "NY Workers' Comp. Law § 204"),
    "OH": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "OK": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "OR": ("OFLA + PFMLI",       True,  12,  "ORS 659A.150; ORS 657B.010"),
    "PA": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "RI": ("TCI + RIPFML",       True,  6,   "R.I. Gen. Laws § 28-48-2; § 28-41-35"),
    "SC": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "SD": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "TN": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "TX": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "UT": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "VA": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "VT": ("VPFML",              True,  12,  "21 V.S.A. § 472a"),
    "WA": ("PFML",               True,  12,  "RCW 50A.05.010"),
    "WI": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "WV": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
    "WY": ("No state expansion", False, 0,   "29 U.S.C. § 2601 (federal FMLA only)"),
}


def generate_validation_rules_sql(state: str, specialization: str) -> str:
    """Generate a single INSERT SQL statement for one employment law rule."""
    now = datetime.now(timezone.utc).isoformat()

    spec_upper = specialization.upper().replace("_", "-")
    rule_name = f"{state}-EMPLOYMENT-{spec_upper}"
    validator_name = f"{state} Employment - {specialization.replace('_', ' ').title()}"

    if specialization == "employment_discrimination":
        agency, law_name, citation = EMPLOYMENT_DISCRIMINATION_SYSTEM[state]
        config = {
            "state_agency": agency,
            "state_law_name": law_name,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "wrongful_termination":
        at_will, pub_policy, implied_contract, citation = WRONGFUL_TERMINATION_SYSTEM[state]
        config = {
            "at_will_rule": at_will,
            "public_policy_exception": pub_policy,
            "implied_contract_exception": implied_contract,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "wage_theft":
        min_wage, ot_statute, citation = WAGE_THEFT_SYSTEM[state]
        config = {
            "state_min_wage_usd": min_wage,
            "overtime_statute": ot_statute,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "workers_comp_employment":
        wc_system, exclusive_remedy, citation = WORKERS_COMP_EMPLOYMENT_SYSTEM[state]
        config = {
            "wc_system_type": wc_system,
            "exclusive_remedy": exclusive_remedy,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "fmla_state":
        leave_law, paid_avail, max_weeks, citation = FMLA_STATE_SYSTEM[state]
        config = {
            "leave_law_name": leave_law,
            "paid_leave_available": paid_avail,
            "max_weeks": max_weeks,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    else:
        raise ValueError(f"Unknown specialization: {specialization}")

    config_json = json.dumps(config).replace("'", "''")
    rule_name_escaped = rule_name.replace("'", "''")
    validator_name_escaped = validator_name.replace("'", "''")

    return f"""
-- Employment {specialization} rule for {state}
-- Generated: {now}

INSERT INTO draft.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, created_at, updated_at
) VALUES (
    '{rule_name_escaped}', 5, '{validator_name_escaped}', 'content_check', 'employment',
    '{specialization}', 'general', 'state', '{state}',
    '{config_json}'::jsonb, 'error', 'needs_review', true, false, NOW(), NOW()
)
ON CONFLICT (rule_name) DO UPDATE SET
    validator_config   = EXCLUDED.validator_config,
    review_status      = CASE WHEN draft.validation_rules.review_status = 'document_verified' THEN 'document_verified' ELSE EXCLUDED.review_status END,
    updated_at         = NOW();
"""


def generate_all_seeds() -> int:
    """Generate seed SQL files for all 50 states x 5 specializations."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    specializations = [
        "employment_discrimination",
        "wrongful_termination",
        "wage_theft",
        "workers_comp_employment",
        "fmla_state",
    ]
    generated = 0
    for state in STATES:
        for spec in specializations:
            sql = generate_validation_rules_sql(state, spec)
            filename = f"employment_{state.lower()}_{spec}.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(sql)
            generated += 1
    print(f"Generated {generated} seed files in {OUTPUT_DIR}/")
    return generated


def apply_seeds() -> tuple:
    """Apply all employment seed files to the database."""
    specializations = [
        "employment_discrimination",
        "wrongful_termination",
        "wage_theft",
        "workers_comp_employment",
        "fmla_state",
    ]
    ok_count = 0
    fail_count = 0

    for state in STATES:
        for spec in specializations:
            filename = f"employment_{state.lower()}_{spec}.sql"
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
    print("=== Employment Law Seed Generator ===")
    print(f"States: {len(STATES)}, Specializations: 5, Total rules: {len(STATES) * 5}")
    print()
    print("Step 1: Generating SQL seed files...")
    generate_all_seeds()
    print("\nStep 2: Applying seeds to database...")
    apply_seeds()
