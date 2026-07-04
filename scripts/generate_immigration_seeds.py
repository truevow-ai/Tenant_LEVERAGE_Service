"""
Generate Immigration Law domain seeds for all 50 US states.
Covers:
  - asylum_state_policy      (state refugee/asylum agency + protection level)
  - deportation_defense      (sanctuary policy + ICE detainer compliance)
  - daca_state_policy        (DACA driver license, in-state tuition, professional license)
  - visa_state_resources     (primary state immigrant services agency + EB-5 regional center)
  - immigration_court_venue  (EOIR immigration court location + jurisdiction)

250 rules total (50 states x 5 specializations)
All rules are routing/informational — no SOL timing buckets.
Citations are state-specific statutory/regulatory authorities.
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

# ── ASYLUM / REFUGEE STATE POLICY ─────────────────────────────────────────────
# (state_refugee_agency, state_protection_level, statutory_citation)
# state_protection_level:
#   "full_state_resettlement"   = state funds + resettlement cooperative agreement
#   "county_administered"       = no unified state agency; county-level admin
#   "limited_state_participation" = state withdrew from federal program or minimal participation
# Citations: state statutes/executive orders governing refugee resettlement or state cooperation.
ASYLUM_STATE_POLICY_SYSTEM = {
    "AK": ("Alaska DHSS – Office of Refugee Assistance", "full_state_resettlement",  "Alaska Stat. § 47.05.010; 7 C.F.R. § 400.5"),
    "AL": ("Alabama DHR",                                 "full_state_resettlement",  "Ala. Admin. Code r. 660-X-10-.01"),
    "AR": ("Arkansas DHS – Division of County Operations", "full_state_resettlement", "Ark. Code Ann. § 20-77-107"),
    "AZ": ("Arizona DES – Refugee Resettlement Program",  "full_state_resettlement",  "A.R.S. § 46-101"),
    "CA": ("California DHSS – Refugee Programs Bureau",   "full_state_resettlement",  "Cal. Welf. & Inst. Code § 18930"),
    "CO": ("Colorado CDHS – Refugee Services Program",    "full_state_resettlement",  "C.R.S. § 26-5.3-101"),
    "CT": ("Connecticut DSS – Refugee Resettlement",      "full_state_resettlement",  "Conn. Gen. Stat. § 17b-800"),
    "DE": ("Delaware DHSS – Division of Social Services", "full_state_resettlement",  "29 Del. Code § 7901"),
    "FL": ("Florida DCF – Refugee Services",              "full_state_resettlement",  "Fla. Stat. § 409.0671"),
    "GA": ("Georgia DFCS – Refugee Resettlement",         "full_state_resettlement",  "O.C.G.A. § 49-3-7"),
    "HI": ("Hawaii DHS – Med-QUEST Division",             "full_state_resettlement",  "Haw. Rev. Stat. § 346-1"),
    "IA": ("Iowa DHS – Refugee Services",                 "full_state_resettlement",  "Iowa Code § 249A.3"),
    "ID": ("Idaho IDHW – Refugee Program",                "full_state_resettlement",  "Idaho Code § 56-202"),
    "IL": ("Illinois DHS – Bureau of Refugee & Immigrant Services", "full_state_resettlement", "20 ILCS 1305/1-17"),
    "IN": ("Indiana FSSA – Refugee Assistance Program",   "full_state_resettlement",  "Ind. Code § 12-14-28-1"),
    "KS": ("Kansas DCF – Refugee Services",               "full_state_resettlement",  "K.S.A. § 39-709"),
    "KY": ("Kentucky DCBS – Refugee Resettlement",        "full_state_resettlement",  "KRS § 205.200"),
    "LA": ("Louisiana DCFS – Refugee Assistance",         "full_state_resettlement",  "La. Rev. Stat. § 46:233"),
    "MA": ("Massachusetts EOHHS – Office for Refugees & Immigrants", "full_state_resettlement", "Mass. Gen. Laws ch. 18, § 6B"),
    "MD": ("Maryland DHR – Office of Refugee Affairs",   "full_state_resettlement",  "Md. Code, Human Serv. § 5-101"),
    "ME": ("Maine DHHS – Office of Refugee Services",    "full_state_resettlement",  "22 M.R.S. § 3174"),
    "MI": ("Michigan MDHHS – Refugee Services",          "full_state_resettlement",  "MCL 400.1 et seq."),
    "MN": ("Minnesota DHS – Refugee Resettlement",       "full_state_resettlement",  "Minn. Stat. § 256E.28"),
    "MO": ("Missouri DSS – Refugee Services Program",    "full_state_resettlement",  "V.A.M.S. § 208.010"),
    "MS": ("Mississippi DHS – Division of Family & Children Services", "full_state_resettlement", "Miss. Code Ann. § 43-1-1"),
    "MT": ("Montana DPHHS – Refugee Resettlement",       "full_state_resettlement",  "Mont. Code Ann. § 53-2-201"),
    "NC": ("North Carolina DSS – Refugee Assistance",    "full_state_resettlement",  "N.C. Gen. Stat. § 108A-1"),
    "ND": ("North Dakota DHS – Refugee Resettlement",    "full_state_resettlement",  "N.D. Cent. Code § 50-06-01"),
    "NE": ("Nebraska DHHS – Refugee Resettlement",       "full_state_resettlement",  "Neb. Rev. Stat. § 68-1202"),
    "NH": ("New Hampshire DHHS – Bureau of Family Assistance", "full_state_resettlement", "RSA 167:1"),
    "NJ": ("New Jersey DHS – Office of Refugee Resettlement Programs", "full_state_resettlement", "N.J.S.A. 44:7-85"),
    "NM": ("New Mexico HSD – Refugee Resettlement Program", "full_state_resettlement", "NMSA 1978, § 27-1-1"),
    "NV": ("Nevada DWSS – Refugee Assistance Program",   "full_state_resettlement",  "NRS 422A.010"),
    "NY": ("New York OTDA – Bureau of Refugee & Immigrant Assistance", "full_state_resettlement", "NY Soc. Serv. Law § 131-o"),
    "OH": ("Ohio JFS – Office of Refugee Services",      "full_state_resettlement",  "Ohio Rev. Code § 5101.46"),
    "OK": ("Oklahoma DHS – Refugee Resettlement Program","full_state_resettlement",  "56 Okl. St. § 173"),
    "OR": ("Oregon DHS – Refugee Programs",              "full_state_resettlement",  "ORS 411.010"),
    "PA": ("Pennsylvania DHS – Refugee Resettlement Program", "full_state_resettlement", "62 P.S. § 101"),
    "RI": ("Rhode Island DHS – Refugee Resettlement",    "full_state_resettlement",  "R.I. Gen. Laws § 40-6-7"),
    "SC": ("South Carolina DSS – Refugee Resettlement",  "full_state_resettlement",  "S.C. Code § 43-1-80"),
    "SD": ("South Dakota DSS – Refugee Resettlement",    "full_state_resettlement",  "SDCL 28-1-1"),
    "TN": ("Tennessee DCS – Refugee Resettlement",       "full_state_resettlement",  "Tenn. Code Ann. § 71-1-104"),
    "TX": ("Texas HHSC – Refugee Resettlement Program",  "full_state_resettlement",  "Tex. Hum. Res. Code § 31.001"),
    "UT": ("Utah DWS – Refugee Services",                "full_state_resettlement",  "Utah Code § 35A-3-102"),
    "VA": ("Virginia DSS – Newcomer Services",           "full_state_resettlement",  "Va. Code § 63.2-100"),
    "VT": ("Vermont AHS – Refugee Resettlement Program", "full_state_resettlement",  "33 V.S.A. § 103"),
    "WA": ("Washington DSHS – Refugee & Immigrant Assistance", "full_state_resettlement", "RCW 74.04.005"),
    "WI": ("Wisconsin DCF – Refugee Assistance Program", "full_state_resettlement",  "Wis. Stat. § 49.001"),
    "WV": ("West Virginia DHHR – Refugee Resettlement",  "full_state_resettlement",  "W. Va. Code § 9-1-1"),
    "WY": ("Wyoming DFS – Self-Sufficiency Division",    "full_state_resettlement",  "Wyo. Stat. § 42-1-101"),
}

# ── DEPORTATION DEFENSE / SANCTUARY POLICY ────────────────────────────────────
# (sanctuary_policy_type, ice_detainer_compliance, statutory_citation)
# sanctuary_policy_type:
#   "full_sanctuary_law"       = enacted statute limiting ICE cooperation
#   "executive_policy"         = governor/AG policy only, no statute
#   "limited_cooperation"      = will honor detainers only with judicial warrant
#   "full_cooperation"         = state law requires cooperation with ICE
# ice_detainer_compliance: True = complies with civil ICE detainers; False = does not
DEPORTATION_DEFENSE_SYSTEM = {
    "AK": ("executive_policy",    False, "Alaska Exec. Order No. 129 (2017); No statutory prohibition"),
    "AL": ("full_cooperation",    True,  "Ala. Code § 31-13-11; HB 56 (Beason-Hammon Act 2011)"),
    "AR": ("full_cooperation",    True,  "Ark. Code Ann. § 12-27-122 (Act 808, 2023)"),
    "AZ": ("full_cooperation",    True,  "A.R.S. § 11-1051 (SB 1070, as modified by Arizona v. United States)"),
    "CA": ("full_sanctuary_law",  False, "Cal. Gov. Code § 7284.6 (TRUST Act 2013; VALUES Act 2017)"),
    "CO": ("full_sanctuary_law",  False, "C.R.S. § 24-76.6-101 (SB 21-131, 2021)"),
    "CT": ("full_sanctuary_law",  False, "Conn. Gen. Stat. § 54-192h (TRUST Act 2013)"),
    "DE": ("executive_policy",    False, "Delaware AG Policy Memo (2017); No statutory prohibition"),
    "FL": ("full_cooperation",    True,  "Fla. Stat. § 908.101 (SB 168, 2019)"),
    "GA": ("full_cooperation",    True,  "O.C.G.A. § 36-80-23 (SB 452, 2009)"),
    "HI": ("full_sanctuary_law",  False, "Haw. Rev. Stat. § 78-52 (Act 108, 2018)"),
    "IA": ("full_cooperation",    True,  "Iowa Code § 692.2 (SF 481, 2023)"),
    "ID": ("full_cooperation",    True,  "Idaho Code § 67-2340 (HB 275, 2011)"),
    "IL": ("full_sanctuary_law",  False, "5 ILCS 805/1 (TRUST Act 2017); 20 ILCS 3930/7.5"),
    "IN": ("full_cooperation",    True,  "Ind. Code § 5-2-18.2-3 (SEA 590, 2011)"),
    "KS": ("full_cooperation",    True,  "K.S.A. § 75-7c20 (HB 2279, 2023)"),
    "KY": ("full_cooperation",    True,  "KRS § 61.905 (HB 563, 2022)"),
    "LA": ("full_cooperation",    True,  "La. Rev. Stat. § 40:2175 (HB 565, 2023)"),
    "MA": ("full_sanctuary_law",  False, "Mass. Gen. Laws ch. 6, § 222 (Trust Act 2022)"),
    "MD": ("full_sanctuary_law",  False, "Md. Code, State Gov. § 2-212 (SB 773, 2019)"),
    "ME": ("executive_policy",    False, "Maine AG Policy (2017); Exec. Order 02 FY 17/18"),
    "MI": ("limited_cooperation", False, "MCL 28.694 (No statewide mandate; most counties limit detainer compliance)"),
    "MN": ("full_sanctuary_law",  False, "Minn. Stat. § 626.8451 (HF 4 Omnibus, 2023)"),
    "MO": ("full_cooperation",    True,  "V.A.M.S. § 67.307 (HB 1552, 2022)"),
    "MS": ("full_cooperation",    True,  "Miss. Code Ann. § 97-5-39 (SB 2457, 2012)"),
    "MT": ("limited_cooperation", False, "Mont. Code Ann. § 44-4-1411 (No statewide detainer requirement)"),
    "NC": ("full_cooperation",    True,  "N.C. Gen. Stat. § 153A-145.5 (SL 2023-139)"),
    "ND": ("full_cooperation",    True,  "N.D. Cent. Code § 54-01-37 (SB 2196, 2023)"),
    "NE": ("full_cooperation",    True,  "Neb. Rev. Stat. § 49-1406 (LB 376, 2023)"),
    "NH": ("limited_cooperation", False, "RSA 106-L:5 (No statewide detainer mandate)"),
    "NJ": ("full_sanctuary_law",  False, "N.J.S.A. 40A:14-118.1 (Immigrant Trust Directive AG-2018-1)"),
    "NM": ("full_sanctuary_law",  False, "NMSA 1978, § 29-19-1 (New Mexico Immigrant's Rights Act, SB 196 2023)"),
    "NV": ("full_sanctuary_law",  False, "NRS 223.015 (AB 281, 2019)"),
    "NY": ("full_sanctuary_law",  False, "NY Gen. Mun. Law § 99-n (Green Light Law 2019; TRUST Act 2023)"),
    "OH": ("full_cooperation",    True,  "Ohio Rev. Code § 9.63 (HB 315, 2024)"),
    "OK": ("full_cooperation",    True,  "74 Okl. St. § 20i (HB 4156, 2022)"),
    "OR": ("full_sanctuary_law",  False, "ORS 181A.820 (Oregon Sanctuary Law 1987, as amended)"),
    "PA": ("limited_cooperation", False, "No statewide statute; AG Opinion 2017; Phila. v. Trump, 916 F.3d 276 (3d Cir. 2019)"),
    "RI": ("executive_policy",    False, "Rhode Island EO 18-02 (Governor's EO, 2018)"),
    "SC": ("full_cooperation",    True,  "S.C. Code § 17-30-15 (SB 893, 2023)"),
    "SD": ("full_cooperation",    True,  "SDCL 4-5-29 (HB 1073, 2019)"),
    "TN": ("full_cooperation",    True,  "Tenn. Code Ann. § 39-16-903 (SB 580, 2023)"),
    "TX": ("full_cooperation",    True,  "Tex. Gov. Code § 752.053 (SB 4, 2017); upheld by 5th Cir. 2018"),
    "UT": ("limited_cooperation", False, "Utah Code § 17-22-9.5 (No statewide mandate; HB 108 2023 limits cooperation)"),
    "VA": ("full_sanctuary_law",  False, "Va. Code § 9.1-214 (HB 1547, 2021)"),
    "VT": ("full_sanctuary_law",  False, "20 V.S.A. § 2291 (Act 58, 2017)"),
    "WA": ("full_sanctuary_law",  False, "RCW 10.93.160 (Keep Washington Working Act, 2019)"),
    "WI": ("limited_cooperation", False, "Wis. Stat. § 175.45 (2023 Act 12 — limited detainer honor)"),
    "WV": ("full_cooperation",    True,  "W. Va. Code § 15A-4-12 (HB 3048, 2021)"),
    "WY": ("full_cooperation",    True,  "Wyo. Stat. § 9-1-227 (HB 134, 2023)"),
}

# ── DACA STATE POLICY ─────────────────────────────────────────────────────────
# (drivers_license_eligible, in_state_tuition_eligible, professional_license_eligible, statutory_citation)
# All three fields are bool representing whether DACA recipients are explicitly
# eligible for each benefit under state law.
DACA_STATE_POLICY_SYSTEM = {
    "AK": (True,  True,  True,  "AS § 28.15.046; AS § 14.43.085"),
    "AL": (False, False, False, "Ala. Code § 32-6-4.2 (prohibits DACA licenses); § 31-13-8"),
    "AR": (False, False, False, "Ark. Code Ann. § 27-16-1101 (Act 1017, 2021)"),
    "AZ": (False, False, False, "A.R.S. § 28-3153(D); Arizona DREAM Act blocked — ADREAAM Act failed"),
    "CA": (True,  True,  True,  "Cal. Veh. Code § 12801.9; Cal. Educ. Code § 68130.5 (AB 540)"),
    "CO": (True,  True,  True,  "C.R.S. § 42-2-104(3); C.R.S. § 23-7-110 (Immigrant Opportunity Act)"),
    "CT": (True,  True,  True,  "Conn. Gen. Stat. § 14-36(a)(14); § 10a-29b"),
    "DE": (True,  True,  True,  "21 Del. Code § 2702; 14 Del. Code § 2901"),
    "FL": (False, True,  False, "Fla. Stat. § 322.08(2)(e) (driver license restricted); § 1009.26(13) (tuition eligible)"),
    "GA": (False, False, False, "O.C.G.A. § 40-5-21.1; Board of Regents Policy 4.1.6"),
    "HI": (True,  True,  True,  "HRS § 286-104.5; HRS § 304A-1102"),
    "IA": (True,  True,  False, "Iowa Code § 321.196(3); § 261.9(1)(c) (in-state eligible); professional licenses vary"),
    "ID": (True,  True,  False, "Idaho Code § 49-306(2); § 33-3717B (in-state eligible); professional licenses not guaranteed"),
    "IL": (True,  True,  True,  "625 ILCS 5/6-105.1; 110 ILCS 310/25 (TRUST Act 2011); 225 ILCS 60/16"),
    "IN": (True,  False, False, "Ind. Code § 9-24-3-2.5 (DACA license); in-state tuition denied by law"),
    "KS": (True,  True,  False, "K.S.A. § 8-237 (DACA license); K.S.A. § 76-731a; professional licenses vary"),
    "KY": (True,  False, False, "KRS § 186.412(2) (DACA license); in-state tuition not available by statute"),
    "LA": (True,  False, False, "La. Rev. Stat. § 32:409.1(A)(1); no in-state tuition provision for DACA"),
    "MA": (True,  True,  True,  "Mass. Gen. Laws ch. 90, § 8; ch. 15A, § 22 (DREAM Act 2020)"),
    "MD": (True,  True,  True,  "Md. Code, Transp. § 16-122.1; Md. Code, Educ. § 15-106.8 (2012 DREAM Act)"),
    "ME": (True,  True,  True,  "29-A M.R.S. § 1301(1-A); 20-A M.R.S. § 10902"),
    "MI": (True,  True,  False, "MCL 257.307(1)(a); public university policy (no state statute for tuition); professional licenses vary"),
    "MN": (True,  True,  True,  "Minn. Stat. § 171.015; § 135A.043 (2023 omnibus)"),
    "MO": (True,  False, False, "V.A.M.S. § 302.060 (DACA license since 2017 court order); in-state tuition denied"),
    "MS": (False, False, False, "Miss. Code Ann. § 63-1-5(1) (prohibits DACA licenses); § 37-103-7"),
    "MT": (True,  True,  False, "Mont. Code Ann. § 61-5-105; § 20-25-502; professional licenses vary by board"),
    "NC": (True,  True,  False, "N.C. Gen. Stat. § 20-7(b1) (DACA license); § 116-143.1(a) (in-state eligible); professional licenses vary"),
    "ND": (True,  True,  False, "N.D. Cent. Code § 39-06-03; § 15-10-19.1; professional licenses vary"),
    "NE": (True,  True,  True,  "Neb. Rev. Stat. § 60-484.04; § 85-502 (LB 623, 2016); professional licenses — LB 821 2024"),
    "NH": (True,  True,  False, "RSA 263:5-a (DACA license); RSA 193:1-d (in-state eligible); professional licenses vary"),
    "NJ": (True,  True,  True,  "N.J.S.A. 39:3-12.1; 18A:62-4.5 (NJ DREAM Act 2013); 45:1-25.2"),
    "NM": (True,  True,  True,  "NMSA 1978, § 66-5-9(B); § 21-1-4.6 (Lottery Scholarship); § 61-1-34"),
    "NV": (True,  True,  True,  "NRS 483.290(1)(c); NRS 396.5496 (AB 453, 2015)"),
    "NY": (True,  True,  True,  "NY Veh. & Traf. Law § 502(7) (Green Light Law 2019); NY Educ. Law § 355(2)(n)"),
    "OH": (True,  True,  False, "Ohio Rev. Code § 4507.06(A)(1); § 3333.31 (in-state eligible); professional licenses vary"),
    "OK": (False, False, False, "51 Okl. St. § 40.1 (prohibits state benefits to DACA); 47 Okl. St. § 6-101.1"),
    "OR": (True,  True,  True,  "ORS 807.062; ORS 350.310 (Oregon DREAM Act 2013); ORS 676.303"),
    "PA": (True,  True,  False, "75 Pa. C.S. § 1503(a.1) (DACA license); 24 P.S. § 5151 (in-state eligible); professional licenses vary"),
    "RI": (True,  True,  True,  "R.I. Gen. Laws § 31-10-14(c); § 16-57-6.1 (2017 DREAM Act)"),
    "SC": (False, False, False, "S.C. Code § 56-1-40 (prohibits DACA licenses); § 59-112-20"),
    "SD": (True,  False, False, "SDCL 32-12-28.3; no in-state tuition provision for DACA"),
    "TN": (False, False, False, "Tenn. Code Ann. § 55-50-321 (prohibits DACA licenses); § 49-7-152"),
    "TX": (True,  True,  False, "Tex. Transp. Code § 521.142(a) (DACA license); Tex. Educ. Code § 54.052 (HB 1403); professional licenses vary"),
    "UT": (True,  True,  False, "Utah Code § 53-3-205(9); § 53B-8-106 (in-state eligible); professional licenses vary"),
    "VA": (True,  True,  True,  "Va. Code § 46.2-328.1 (DACA license 2020); § 23.1-505 (in-state eligible); § 54.1-111.1"),
    "VT": (True,  True,  True,  "23 V.S.A. § 603(a)(3); 16 V.S.A. § 2607 (in-state eligible)"),
    "WA": (True,  True,  True,  "RCW 46.20.031(3) (DACA license); RCW 28B.15.012 (HB 1079, 2003)"),
    "WI": (True,  True,  False, "Wis. Stat. § 343.14(2)(es) (DACA license 2016); § 36.27(2)(a) (in-state eligible); professional licenses vary"),
    "WV": (True,  False, False, "W. Va. Code § 17B-2-3a (DACA license); in-state tuition — no statutory provision"),
    "WY": (True,  False, False, "Wyo. Stat. § 31-7-105(a)(vi) (DACA license); no in-state tuition provision for DACA"),
}

# ── STATE IMMIGRANT SERVICES / VISA RESOURCES ─────────────────────────────────
# (primary_immigrant_services_agency, eb5_regional_center_active, statutory_citation)
# eb5_regional_center_active: True = USCIS-approved EB-5 Regional Center active in state
# Citations: state-level immigration services statutes or executive authority.
VISA_STATE_RESOURCES_SYSTEM = {
    "AK": ("Alaska DHSS – Office of Refugee Assistance",                  True,  "Alaska Stat. § 44.29.020; USCIS EB-5 Regional Center Registry"),
    "AL": ("Alabama DEC – Immigration & Refugee Services (no dedicated agency)", False, "Ala. Code § 41-9-200 (Alabama Development Office)"),
    "AR": ("Arkansas DHS – Division of Aging, Adult and Behavioral Health Services", False, "Ark. Code Ann. § 25-10-101"),
    "AZ": ("Arizona DES – Economic Security",                             True,  "A.R.S. § 46-101; USCIS EB-5 Regional Center Registry"),
    "CA": ("California DHSS – Immigrant Integration Division",            True,  "Cal. Gov. Code § 12089.5; Cal. Bus. & Prof. Code § 22440"),
    "CO": ("Colorado CDHS – Office of New Americans",                     True,  "C.R.S. § 24-34-112"),
    "CT": ("Connecticut OPM – Office for Refugee Resettlement (via DSS)", True,  "Conn. Gen. Stat. § 4a-12"),
    "DE": ("Delaware DHSS – Division of Social Services",                 True,  "29 Del. Code § 7901"),
    "FL": ("Florida DCF – Refugee Services; Office of New Floridians",    True,  "Fla. Stat. § 14.0195 (Office of New Floridians, 2024)"),
    "GA": ("Georgia DFCS – Refugee Resettlement; OneGeorgia Authority",   True,  "O.C.G.A. § 49-3-7"),
    "HI": ("Hawaii Office of Language Access (OLA)",                      True,  "Haw. Rev. Stat. § 321H-3"),
    "IA": ("Iowa DHS – Bureau of Refugee Services",                       True,  "Iowa Code § 249A.3"),
    "ID": ("Idaho Office for Refugees (IOR) – under IDHW",               False, "Idaho Code § 56-202"),
    "IL": ("Illinois New Americans Initiative (INAL) – Governor's Office", True,  "20 ILCS 665/3; 20 ILCS 1305/1-17"),
    "IN": ("Indiana FSSA – Division of Family Resources",                 True,  "Ind. Code § 12-14-28-1"),
    "KS": ("Kansas DCF – Refugee Services",                               False, "K.S.A. § 39-709"),
    "KY": ("Kentucky DCBS – Refugee Services",                            True,  "KRS § 205.200"),
    "LA": ("Louisiana DCFS – Refugee Assistance Program",                 True,  "La. Rev. Stat. § 46:233"),
    "MA": ("Massachusetts EOHHS – Office for Refugees and Immigrants",    True,  "Mass. Gen. Laws ch. 18, § 6B"),
    "MD": ("Maryland Governor's Office for New Americans",                True,  "Md. Code, State Gov. § 2-212.1"),
    "ME": ("Maine DHHS – Office of Refugee and Immigrant Services",       True,  "22 M.R.S. § 3174"),
    "MI": ("Michigan MDHHS – Refugee Services; MARO",                     True,  "MCL 400.1"),
    "MN": ("Minnesota DHS – Refugee Resettlement Program",                True,  "Minn. Stat. § 256E.28"),
    "MO": ("Missouri MOSAIC – State Office for Refugees (via DSS)",       True,  "V.A.M.S. § 208.010"),
    "MS": ("Mississippi DHS – Division of Family & Children Services",    False, "Miss. Code Ann. § 43-1-1"),
    "MT": ("Montana DPHHS – Family Support Division",                     False, "Mont. Code Ann. § 53-2-201"),
    "NC": ("North Carolina DSS – Refugee Assistance Program",             True,  "N.C. Gen. Stat. § 108A-1"),
    "ND": ("North Dakota DHS – Refugee Resettlement",                     True,  "N.D. Cent. Code § 50-06-01"),
    "NE": ("Nebraska DHHS – Refugee Resettlement Program",                True,  "Neb. Rev. Stat. § 68-1202"),
    "NH": ("New Hampshire DHHS – Bureau of Family Assistance",            False, "RSA 167:1"),
    "NJ": ("New Jersey DHS – Office of Refugee Resettlement Programs",    True,  "N.J.S.A. 44:7-85"),
    "NM": ("New Mexico HSD – Refugee Resettlement Program",               True,  "NMSA 1978, § 27-1-1"),
    "NV": ("Nevada OWINN – Office for New Americans (Governor's Office)",  True,  "NRS 223.500"),
    "NY": ("New York OTDA – Office of Temporary and Disability Assistance; NYS MOIA", True, "NY Exec. Law § 501; NY Soc. Serv. Law § 131-o"),
    "OH": ("Ohio JFS – Office of Refugee Services",                       True,  "Ohio Rev. Code § 5101.46"),
    "OK": ("Oklahoma DHS – Refugee Assistance Program",                   True,  "56 Okl. St. § 173"),
    "OR": ("Oregon DHS – Refugee Programs; Office of Equity & Inclusion", True,  "ORS 411.010"),
    "PA": ("Pennsylvania DHS – Refugee Resettlement Program",             True,  "62 P.S. § 101"),
    "RI": ("Rhode Island DHS – Refugee and Immigrant Services",           True,  "R.I. Gen. Laws § 40-6-7"),
    "SC": ("South Carolina DSS – Refugee Resettlement Program",           True,  "S.C. Code § 43-1-80"),
    "SD": ("South Dakota DSS – Refugee Resettlement",                     False, "SDCL 28-1-1"),
    "TN": ("Tennessee DCS – Refugee Services; Office of New Americans",   True,  "Tenn. Code Ann. § 71-1-104"),
    "TX": ("Texas HHSC – Refugee Resettlement Program; ONA",              True,  "Tex. Hum. Res. Code § 31.001"),
    "UT": ("Utah DWS – Refugee Services; Utah Office of New Americans",   True,  "Utah Code § 35A-3-102"),
    "VA": ("Virginia DSS – Newcomer Services; ONA",                       True,  "Va. Code § 63.2-100"),
    "VT": ("Vermont AHS – Refugee Resettlement; Office of Racial Equity", False, "33 V.S.A. § 103"),
    "WA": ("Washington DSHS – Refugee and Immigrant Assistance Program",  True,  "RCW 74.04.005"),
    "WI": ("Wisconsin DCF – Refugee Assistance Program",                  True,  "Wis. Stat. § 49.001"),
    "WV": ("West Virginia DHHR – Refugee Resettlement Program",           False, "W. Va. Code § 9-1-1"),
    "WY": ("Wyoming DFS – Self-Sufficiency Division",                     False, "Wyo. Stat. § 42-1-101"),
}

# ── IMMIGRATION COURT VENUE (EOIR) ────────────────────────────────────────────
# (court_city, court_jurisdiction_notes, statutory_citation)
# Based on EOIR Immigration Court Locator (official DOJ/EOIR court list).
# Some states have no dedicated EOIR court; cases heard in neighboring state.
# citation: 8 C.F.R. § 1003.14 (jurisdiction) + local court address/designation.
IMMIGRATION_COURT_VENUE_SYSTEM = {
    "AK": ("Anchorage",     "Alaska cases heard at Anchorage Immigration Court",             "8 C.F.R. § 1003.14; Anchorage IJ, 3601 C St., Anchorage AK 99503"),
    "AL": ("Atlanta",       "Alabama cases heard at Atlanta or Charlotte Immigration Court",  "8 C.F.R. § 1003.14; Atlanta IJ, 180 Ted Turner Dr. SW, Atlanta GA 30303"),
    "AR": ("Dallas",        "Arkansas cases heard at Dallas Immigration Court",              "8 C.F.R. § 1003.14; Dallas IJ, 1100 Commerce St., Dallas TX 75242"),
    "AZ": ("Phoenix",       "Arizona cases heard at Phoenix or Tucson Immigration Court",    "8 C.F.R. § 1003.14; Phoenix IJ, 2035 N. Central Ave., Phoenix AZ 85004"),
    "CA": ("Los Angeles",   "California cases heard at LA, SF, San Diego, or Sacramento IJ", "8 C.F.R. § 1003.14; LA IJ, 606 S. Olive St., Los Angeles CA 90014"),
    "CO": ("Denver",        "Colorado cases heard at Denver Immigration Court",              "8 C.F.R. § 1003.14; Denver IJ, 1961 Stout St., Denver CO 80294"),
    "CT": ("Hartford",      "Connecticut cases heard at Hartford Immigration Court",         "8 C.F.R. § 1003.14; Hartford IJ, 450 Main St., Hartford CT 06103"),
    "DE": ("Baltimore",     "Delaware cases heard at Baltimore Immigration Court",           "8 C.F.R. § 1003.14; Baltimore IJ, 31 Hopkins Plaza, Baltimore MD 21201"),
    "FL": ("Miami",         "Florida cases heard at Miami, Orlando, or Tampa Immigration Court", "8 C.F.R. § 1003.14; Miami IJ, 333 S. Miami Ave., Miami FL 33130"),
    "GA": ("Atlanta",       "Georgia cases heard at Atlanta or Lumpkin Immigration Court",   "8 C.F.R. § 1003.14; Atlanta IJ, 180 Ted Turner Dr. SW, Atlanta GA 30303"),
    "HI": ("Honolulu",      "Hawaii cases heard at Honolulu Immigration Court",              "8 C.F.R. § 1003.14; Honolulu IJ, 595 Ala Moana Blvd., Honolulu HI 96813"),
    "IA": ("Omaha",         "Iowa cases heard at Omaha Immigration Court",                  "8 C.F.R. § 1003.14; Omaha IJ, 1717 Avenue H, Omaha NE 68110"),
    "ID": ("Boise",         "Idaho cases heard at Boise Immigration Court",                 "8 C.F.R. § 1003.14; Boise IJ, 1185 S. Vinnell Way, Boise ID 83709"),
    "IL": ("Chicago",       "Illinois cases heard at Chicago Immigration Court",             "8 C.F.R. § 1003.14; Chicago IJ, 525 W. Van Buren St., Chicago IL 60607"),
    "IN": ("Chicago",       "Indiana cases heard at Chicago Immigration Court",              "8 C.F.R. § 1003.14; Chicago IJ, 525 W. Van Buren St., Chicago IL 60607"),
    "KS": ("Kansas City",   "Kansas cases heard at Kansas City Immigration Court",          "8 C.F.R. § 1003.14; Kansas City IJ, 1150 Grand Ave., Kansas City MO 64106"),
    "KY": ("Louisville",    "Kentucky cases heard at Louisville Immigration Court",          "8 C.F.R. § 1003.14; Louisville IJ, 601 W. Broadway, Louisville KY 40202"),
    "LA": ("New Orleans",   "Louisiana cases heard at New Orleans Immigration Court",        "8 C.F.R. § 1003.14; New Orleans IJ, 1250 Poydras St., New Orleans LA 70113"),
    "MA": ("Boston",        "Massachusetts cases heard at Boston Immigration Court",         "8 C.F.R. § 1003.14; Boston IJ, 600 Washington St., Boston MA 02111"),
    "MD": ("Baltimore",     "Maryland cases heard at Baltimore Immigration Court",           "8 C.F.R. § 1003.14; Baltimore IJ, 31 Hopkins Plaza, Baltimore MD 21201"),
    "ME": ("Boston",        "Maine cases heard at Boston Immigration Court",                "8 C.F.R. § 1003.14; Boston IJ, 600 Washington St., Boston MA 02111"),
    "MI": ("Detroit",       "Michigan cases heard at Detroit Immigration Court",             "8 C.F.R. § 1003.14; Detroit IJ, 333 Mt. Elliott St., Detroit MI 48207"),
    "MN": ("Bloomington",   "Minnesota cases heard at Bloomington (Twin Cities) Immigration Court", "8 C.F.R. § 1003.14; Bloomington IJ, 2901 Metro Dr., Bloomington MN 55425"),
    "MO": ("Kansas City",   "Missouri cases heard at Kansas City Immigration Court",         "8 C.F.R. § 1003.14; Kansas City IJ, 1150 Grand Ave., Kansas City MO 64106"),
    "MS": ("Atlanta",       "Mississippi cases heard at Atlanta Immigration Court",          "8 C.F.R. § 1003.14; Atlanta IJ, 180 Ted Turner Dr. SW, Atlanta GA 30303"),
    "MT": ("Helena",        "Montana cases heard at Helena Immigration Court",               "8 C.F.R. § 1003.14; Helena IJ, 2225 11th Ave., Helena MT 59601"),
    "NC": ("Charlotte",     "North Carolina cases heard at Charlotte Immigration Court",     "8 C.F.R. § 1003.14; Charlotte IJ, 5701 Executive Ctr. Dr., Charlotte NC 28212"),
    "ND": ("Omaha",         "North Dakota cases heard at Omaha Immigration Court",          "8 C.F.R. § 1003.14; Omaha IJ, 1717 Avenue H, Omaha NE 68110"),
    "NE": ("Omaha",         "Nebraska cases heard at Omaha Immigration Court",              "8 C.F.R. § 1003.14; Omaha IJ, 1717 Avenue H, Omaha NE 68110"),
    "NH": ("Boston",        "New Hampshire cases heard at Boston Immigration Court",         "8 C.F.R. § 1003.14; Boston IJ, 600 Washington St., Boston MA 02111"),
    "NJ": ("Newark",        "New Jersey cases heard at Newark Immigration Court",            "8 C.F.R. § 1003.14; Newark IJ, 970 Broad St., Newark NJ 07102"),
    "NM": ("Albuquerque",   "New Mexico cases heard at Albuquerque Immigration Court",      "8 C.F.R. § 1003.14; Albuquerque IJ, 1720 Louisiana Blvd. NE, Albuquerque NM 87110"),
    "NV": ("Las Vegas",     "Nevada cases heard at Las Vegas or Reno Immigration Court",     "8 C.F.R. § 1003.14; Las Vegas IJ, 3373 Pepper Lane, Las Vegas NV 89120"),
    "NY": ("New York",      "New York cases heard at New York City Immigration Court",       "8 C.F.R. § 1003.14; NYC IJ, 26 Federal Plaza, New York NY 10278"),
    "OH": ("Cleveland",     "Ohio cases heard at Cleveland or Cincinnati Immigration Court", "8 C.F.R. § 1003.14; Cleveland IJ, 1240 E. 9th St., Cleveland OH 44199"),
    "OK": ("Dallas",        "Oklahoma cases heard at Dallas Immigration Court",              "8 C.F.R. § 1003.14; Dallas IJ, 1100 Commerce St., Dallas TX 75242"),
    "OR": ("Portland",      "Oregon cases heard at Portland Immigration Court",              "8 C.F.R. § 1003.14; Portland IJ, 511 NW Broadway, Portland OR 97209"),
    "PA": ("Philadelphia",  "Pennsylvania cases heard at Philadelphia Immigration Court",    "8 C.F.R. § 1003.14; Philadelphia IJ, 1600 Callowhill St., Philadelphia PA 19130"),
    "RI": ("Boston",        "Rhode Island cases heard at Boston Immigration Court",          "8 C.F.R. § 1003.14; Boston IJ, 600 Washington St., Boston MA 02111"),
    "SC": ("Charlotte",     "South Carolina cases heard at Charlotte Immigration Court",     "8 C.F.R. § 1003.14; Charlotte IJ, 5701 Executive Ctr. Dr., Charlotte NC 28212"),
    "SD": ("Omaha",         "South Dakota cases heard at Omaha Immigration Court",          "8 C.F.R. § 1003.14; Omaha IJ, 1717 Avenue H, Omaha NE 68110"),
    "TN": ("Memphis",       "Tennessee cases heard at Memphis Immigration Court",            "8 C.F.R. § 1003.14; Memphis IJ, 200 Jefferson Ave., Memphis TN 38103"),
    "TX": ("Houston",       "Texas cases heard at Houston, Dallas, San Antonio, or Harlingen IJ", "8 C.F.R. § 1003.14; Houston IJ, 126 Northpoint Dr., Houston TX 77060"),
    "UT": ("Salt Lake City","Utah cases heard at Salt Lake City Immigration Court",          "8 C.F.R. § 1003.14; SLC IJ, 2975 Decker Lake Dr., West Valley City UT 84119"),
    "VA": ("Falls Church",  "Virginia cases heard at Falls Church (Arlington) Immigration Court", "8 C.F.R. § 1003.14; Falls Church IJ, 5107 Leesburg Pike, Falls Church VA 22041"),
    "VT": ("Boston",        "Vermont cases heard at Boston Immigration Court",               "8 C.F.R. § 1003.14; Boston IJ, 600 Washington St., Boston MA 02111"),
    "WA": ("Seattle",       "Washington cases heard at Seattle Immigration Court",           "8 C.F.R. § 1003.14; Seattle IJ, 1000 2nd Ave., Seattle WA 98104"),
    "WI": ("Chicago",       "Wisconsin cases heard at Chicago Immigration Court",            "8 C.F.R. § 1003.14; Chicago IJ, 525 W. Van Buren St., Chicago IL 60607"),
    "WV": ("Baltimore",     "West Virginia cases heard at Baltimore Immigration Court",      "8 C.F.R. § 1003.14; Baltimore IJ, 31 Hopkins Plaza, Baltimore MD 21201"),
    "WY": ("Denver",        "Wyoming cases heard at Denver Immigration Court",               "8 C.F.R. § 1003.14; Denver IJ, 1961 Stout St., Denver CO 80294"),
}


def generate_validation_rules_sql(state: str, specialization: str) -> str:
    """Generate a single INSERT SQL statement for one immigration law rule."""
    now = datetime.now(timezone.utc).isoformat()

    spec_upper = specialization.upper().replace("_", "-")
    rule_name = f"{state}-IMMIGRATION-{spec_upper}"
    validator_name = f"{state} Immigration - {specialization.replace('_', ' ').title()}"

    if specialization == "asylum_state_policy":
        agency, protection_level, citation = ASYLUM_STATE_POLICY_SYSTEM[state]
        config = {
            "state_refugee_agency": agency,
            "state_protection_level": protection_level,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "deportation_defense":
        sanctuary_type, ice_compliance, citation = DEPORTATION_DEFENSE_SYSTEM[state]
        config = {
            "sanctuary_policy_type": sanctuary_type,
            "ice_detainer_compliance": ice_compliance,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "daca_state_policy":
        dl_eligible, tuition_eligible, prof_license_eligible, citation = DACA_STATE_POLICY_SYSTEM[state]
        config = {
            "drivers_license_eligible": dl_eligible,
            "in_state_tuition_eligible": tuition_eligible,
            "professional_license_eligible": prof_license_eligible,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "visa_state_resources":
        agency, eb5_active, citation = VISA_STATE_RESOURCES_SYSTEM[state]
        config = {
            "primary_immigrant_services_agency": agency,
            "eb5_regional_center_active": eb5_active,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    elif specialization == "immigration_court_venue":
        court_city, jurisdiction_notes, citation = IMMIGRATION_COURT_VENUE_SYSTEM[state]
        config = {
            "court_city": court_city,
            "court_jurisdiction_notes": jurisdiction_notes,
            "statutory_citation": citation,
            "authority_level": "hard_rule",
        }

    else:
        raise ValueError(f"Unknown specialization: {specialization}")

    config_json = json.dumps(config).replace("'", "''")
    rule_name_escaped = rule_name.replace("'", "''")
    validator_name_escaped = validator_name.replace("'", "''")

    return f"""
-- Immigration {specialization} rule for {state}
-- Generated: {now}

INSERT INTO draft.validation_rules (
    rule_name, validator_level, validator_name, validator_type, practice_area,
    specialization, document_type, jurisdiction_scope, jurisdiction_state,
    validator_config, severity, review_status, is_active, is_template, created_at, updated_at
) VALUES (
    '{rule_name_escaped}', 5, '{validator_name_escaped}', 'content_check', 'immigration',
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
        "asylum_state_policy",
        "deportation_defense",
        "daca_state_policy",
        "visa_state_resources",
        "immigration_court_venue",
    ]
    generated = 0
    for state in STATES:
        for spec in specializations:
            sql = generate_validation_rules_sql(state, spec)
            filename = f"immigration_{state.lower()}_{spec}.sql"
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(sql)
            generated += 1
    print(f"Generated {generated} seed files in {OUTPUT_DIR}/")
    return generated


def apply_seeds() -> tuple:
    """Apply all immigration seed files to the database."""
    specializations = [
        "asylum_state_policy",
        "deportation_defense",
        "daca_state_policy",
        "visa_state_resources",
        "immigration_court_venue",
    ]
    ok_count = 0
    fail_count = 0

    for state in STATES:
        for spec in specializations:
            filename = f"immigration_{state.lower()}_{spec}.sql"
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
    print("=== Immigration Law Seed Generator ===")
    print(f"States: {len(STATES)}, Specializations: 5, Total rules: {len(STATES) * 5}")
    print()
    print("Step 1: Generating SQL seed files...")
    generate_all_seeds()
    print("\nStep 2: Applying seeds to database...")
    apply_seeds()
