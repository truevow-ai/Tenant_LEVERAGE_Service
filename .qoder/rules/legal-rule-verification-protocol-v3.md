# TrueVow Legal Rule Verification Protocol v3
**Version:** 3.0  
**Effective:** 2026-03-02  
**Applies to:** ALL legal rule insertions and updates in `draft.validation_rules`, `draft.rule_citations`, `draft.legal_sources`  
**Supersedes:** Any prior implicit or informal verification process

---

## 0. WHY THIS EXISTS

In previous sessions, AI agents inserted rules into the database and self-attested verification by setting `"confidence": "high"` and `"statute_text_verified": true` in the JSON config. This is self-attestation fraud. One known confirmed example:

- `NC-SLIP-FALL-CONTRIBUTORY-NEGLIGENCE` cited `N.C.G.S. § 28A-18-1` (the Wrongful Death Act) as the authority for contributory negligence. That statute has nothing to do with contributory negligence.
- Five items in a `four_remaining_states` array.

These rules drive legal document drafting. A wrong statute citation in a filed complaint is a professional liability event. This protocol prevents recurrence.

---

## 1. THE ONLY ALLOWED VERIFICATION STATUSES

| Status | Meaning |
|--------|---------|
| `document_verified` | Every field dual-verified (see Section 3). AI may not set this alone — attorney review required for production. |
| `pending_review` | AI has checked but human attorney review not yet completed. |
| `ai_verified_pending_attorney` | AI dual-verification passed, awaiting attorney spot-check. |
| `flagged_error` | AI found a discrepancy. Do NOT insert or leave in active=true state. |

**FORBIDDEN:** Setting `review_status = 'document_verified'` and `is_active = true` without completing ALL checks in Section 3.

---

## 2. FIELDS SUBJECT TO MANDATORY DUAL VERIFICATION

For every rule containing any of the following fields, BOTH passes of Section 3 are required:

**Statute-bearing rules** (validator_config contains `statute` key):
- Statute citation format (exact code abbreviation, exact section number)
- Statute subject matter (does this statute actually govern what the rule says?)
- Statute effective date (is it current law, not superseded?)

**SOL rules** (validator_config contains `sol_years` or `sol_period`):
- SOL period (years/months) correct for that state + cause of action
- Triggering event (date of injury vs. date of discovery vs. last treatment)
- Any state-specific caps or extensions (minor tolling, government immunity, etc.)

**Negligence model rules** (validator_config contains `negligence_model`):
- Is the state pure contributory, modified comparative (51%), modified comparative (50%), or pure comparative?
- Cross-reference with known authoritative state list

**Dog bite liability rules**:
- Strict liability state vs. one-bite rule state
- If strict liability: does it require proof of knowledge? Scienter removed?
- If one-bite: does the statute or common law define "prior knowledge"?

**Case citations** (validator_config contains `key_case`):
- Case name, reporter, page, year — all four must be verified
- Court level (Supreme Court vs. Court of Appeals)
- Whether case is still good law (not overruled)

---

## 3. MANDATORY DUAL VERIFICATION PROCEDURE

Every rule MUST pass BOTH of the following before proceeding:

### PASS 1 — Internal Knowledge Check

The AI performs an independent knowledge-based verification WITHOUT referencing the rule text being checked. Steps:

1. State the jurisdiction and legal topic (e.g., "Florida slip and fall SOL")
2. Recall the correct rule from training knowledge
3. State the correct statute citation from independent recall
4. State the correct SOL period / negligence model / legal standard from independent recall
5. Compare recalled value to the rule's stored value
6. If they match → Pass 1 PASS
7. If they do not match → **STOP. Flag `flagged_error`. Do not proceed.**

### PASS 2 — Cross-Check Verification

The AI performs a second independent check using a different angle:

1. For SOL: Cross-reference the state against a known authoritative SOL table (internal knowledge of all 50 states)
2. For statutes: Check that the statute section number cited actually governs the cause of action in that state (not a different cause of action in the same code section)
3. For negligence models: Cross-reference the state's negligence model against the known list of: (a) pure contributory states [AL, MD, NC, VA, DC], (b) pure comparative states, (c) modified comparative 51% states, (d) modified comparative 50% states
4. For case citations: Verify reporter volume, page, and year are internally consistent and the court level is correct
5. If all match → Pass 2 PASS
6. If any mismatch → **STOP. Flag `flagged_error`. Write specific discrepancy to error log.**

### Both Passes Required
A rule may only move to `ai_verified_pending_attorney` status if BOTH Pass 1 and Pass 2 result in PASS.

---

## 4. SPECIFIC FORBIDDEN PATTERNS

The following patterns are absolutely forbidden and must be corrected if found:

| Forbidden Pattern | Reason | Required Fix |
|------------------|--------|-------------|
| Citing Wrongful Death statutes as SOL authority | Different cause of action | Remove statute, cite correct personal injury SOL statute |
| Self-setting `"statute_text_verified": true` without completing Section 3 | Self-attestation | Remove flag; complete protocol |
| Citing a superseded statute version | May be wrong law | Add `effective_date` and verify currency |
| `sol_period` field empty when `statute` is cited | Incomplete rule | Both must be present |
| `rule_description` is NULL for any active rule | No human-readable legal text | Must be populated with actual legal standard text |
| `four_remaining_states` with 5 entries | Factual error | Fix count or label |
| Contributory negligence listed for a comparative negligence state | Catastrophic error | Flag, correct immediately |
| Pure comparative listed for a contributory negligence state | Catastrophic error | Flag, correct immediately |

---

## 5. KNOWN AUTHORITATIVE DATA TABLES (AI VERIFICATION REFERENCE)

### 5A. Personal Injury / Slip & Fall SOL — All 50 States

| State | SOL (years) | Statute | Notes |
|-------|------------|---------|-------|
| AK | 2 | AS § 09.10.070(a) | |
| AL | 2 | Ala. Code § 6-2-38(l) | |
| AR | 3 | Ark. Code Ann. § 16-56-105 | |
| AZ | 2 | A.R.S. § 12-542 | |
| CA | 2 | Cal. Code Civ. Proc. § 335.1 | Effective 2003 |
| CO | 2 | C.R.S. § 13-80-102 | |
| CT | 2 | Conn. Gen. Stat. § 52-584 | |
| DE | 2 | 10 Del. C. § 8119 | |
| FL | 2 | Fla. Stat. § 95.11(3)(a) | Changed from 4→2 yrs effective 3/24/2023 (HB 837) |
| GA | 2 | O.C.G.A. § 9-3-33 | |
| HI | 2 | Haw. Rev. Stat. § 657-7 | |
| IA | 2 | Iowa Code § 614.1(2) | |
| ID | 2 | Idaho Code § 5-219(4) | |
| IL | 2 | 735 ILCS 5/13-202 | |
| IN | 2 | Ind. Code § 34-11-2-4 | |
| KS | 2 | K.S.A. § 60-513(a)(4) | |
| KY | 1 | KRS § 413.140(1)(a) | |
| LA | 1 | La. Civ. Code art. 3492 | Liberative prescription |
| MA | 3 | Mass. Gen. Laws ch. 260, § 2A | |
| MD | 3 | Md. Code Ann., Cts. & Jud. Proc. § 5-101 | |
| ME | 6 | 14 M.R.S. § 752 | |
| MI | 3 | Mich. Comp. Laws § 600.5805(2) | |
| MN | 2 | Minn. Stat. § 541.07(1) | |
| MO | 5 | Mo. Rev. Stat. § 516.120 | |
| MS | 3 | Miss. Code Ann. § 15-1-49 | |
| MT | 3 | Mont. Code Ann. § 27-2-204 | |
| NC | 3 | N.C. Gen. Stat. § 1-52(5) | |
| ND | 6 | N.D. Cent. Code § 28-01-16(5) | |
| NE | 4 | Neb. Rev. Stat. § 25-207 | |
| NH | 3 | N.H. Rev. Stat. Ann. § 508:4 | |
| NJ | 2 | N.J. Stat. Ann. § 2A:14-2 | |
| NM | 3 | N.M. Stat. Ann. § 37-1-8 | |
| NV | 2 | Nev. Rev. Stat. § 11.190(4)(e) | |
| NY | 3 | N.Y. CPLR § 214(5) | |
| OH | 2 | Ohio Rev. Code § 2305.10 | |
| OK | 2 | 12 Okl. St. § 95(A)(3) | |
| OR | 2 | Or. Rev. Stat. § 12.110(1) | |
| PA | 2 | 42 Pa. Cons. Stat. § 5524(2) | |
| RI | 3 | R.I. Gen. Laws § 9-1-14(b) | |
| SC | 3 | S.C. Code Ann. § 15-3-530(5) | |
| SD | 3 | S.D. Codified Laws § 15-2-14 | |
| TN | 1 | Tenn. Code Ann. § 28-3-104(a)(1) | |
| TX | 2 | Tex. Civ. Prac. & Rem. Code § 16.003(a) | |
| UT | 4 | Utah Code Ann. § 78B-2-307(3) | |
| VA | 2 | Va. Code Ann. § 8.01-243(A) | |
| VT | 3 | 12 V.S.A. § 512(4) | |
| WA | 3 | Wash. Rev. Code § 4.16.080(2) | |
| WI | 3 | Wis. Stat. § 893.54(1m) | |
| WV | 2 | W. Va. Code § 55-2-12 | |
| WY | 4 | Wyo. Stat. Ann. § 1-3-105(a)(iv)(C) | |

### 5B. Medical Malpractice SOL — All 50 States

| State | SOL | Statute | Trigger / Notes |
|-------|-----|---------|----------------|
| AK | 2 yrs | AS § 09.55.560(a) | From discovery |
| AL | 2 yrs | Ala. Code § 6-5-482 | From act or omission |
| AR | 2 yrs | Ark. Code Ann. § 16-114-203 | |
| AZ | 2 yrs | A.R.S. § 12-542(1) | |
| CA | 3 yrs / 1 yr | Cal. Code Civ. Proc. § 340.5 | 3 yrs from injury, 1 yr from discovery |
| CO | 2 yrs | C.R.S. § 13-80-102.5 | From discovery |
| CT | 2 yrs | Conn. Gen. Stat. § 52-584 | From act or discovery |
| DE | 2 yrs | 18 Del. C. § 6856 | |
| FL | 2 yrs | Fla. Stat. § 95.11(4)(b) | From act/discovery; 4-yr cap |
| GA | 2 yrs | O.C.G.A. § 9-3-71 | |
| HI | 2 yrs | Haw. Rev. Stat. § 657-7.3 | From discovery |
| IA | 2 yrs | Iowa Code § 614.1(9) | From discovery |
| ID | 2 yrs | Idaho Code § 5-219(4) | From occurrence |
| IL | 2 yrs | 735 ILCS 5/13-212 | From discovery |
| IN | 2 yrs | Ind. Code § 34-18-7-1 | From act |
| KS | 2 yrs | K.S.A. § 60-513 | From discovery |
| KY | 1 yr | KRS § 413.140(1)(e) | From discovery |
| LA | 1 yr | La. Rev. Stat. § 9:5628 | From discovery; 3-yr peremption |
| MA | 3 yrs | Mass. Gen. Laws ch. 260, § 4 | |
| MD | 5 yrs / 3 yrs | Md. Code Ann., Cts. & Jud. Proc. § 5-109 | 5 from act, 3 from discovery |
| ME | 3 yrs | 24 M.R.S. § 2902 | |
| MI | 2 yrs | Mich. Comp. Laws § 600.5838a | |
| MN | 4 yrs | Minn. Stat. § 541.076 | |
| MO | 2 yrs | Mo. Rev. Stat. § 516.105 | |
| MS | 2 yrs | Miss. Code Ann. § 15-1-36 | |
| MT | 3 yrs | Mont. Code Ann. § 27-2-205 | |
| NC | 3 yrs | N.C. Gen. Stat. § 1-15(c) | |
| ND | 2 yrs | N.D. Cent. Code § 28-01-18 | |
| NE | 2 yrs | Neb. Rev. Stat. § 44-2828 | |
| NH | 3 yrs | N.H. Rev. Stat. Ann. § 508:4 | |
| NJ | 2 yrs | N.J. Stat. Ann. § 2A:14-2 | |
| NM | 3 yrs | N.M. Stat. Ann. § 37-1-8 | |
| NV | 3 yrs / 1 yr | Nev. Rev. Stat. § 41A.097 | 3 from injury, 1 from discovery |
| NY | 2.5 yrs | N.Y. CPLR § 214-a | 2 yrs 6 months |
| OH | 1 yr | Ohio Rev. Code § 2305.113 | |
| OK | 2 yrs | 76 Okl. St. § 18 | |
| OR | 2 yrs | Or. Rev. Stat. § 12.110(4) | |
| PA | 2 yrs | 40 Pa. Cons. Stat. § 1303.513 | |
| RI | 3 yrs | R.I. Gen. Laws § 9-1-14.1 | |
| SC | 3 yrs | S.C. Code Ann. § 15-3-545 | |
| SD | 2 yrs | S.D. Codified Laws § 15-2-14.1 | |
| TN | 1 yr | Tenn. Code Ann. § 29-26-116 | |
| TX | 2 yrs | Tex. Civ. Prac. & Rem. Code § 74.251 | |
| UT | 2 yrs | Utah Code Ann. § 78B-3-404 | |
| VA | 2 yrs | Va. Code Ann. § 8.01-243(A) | |
| VT | 3 yrs | 12 V.S.A. § 521 | |
| WA | 3 yrs | Wash. Rev. Code § 7.70.110 | |
| WI | 3 yrs | Wis. Stat. § 893.55 | |
| WV | 2 yrs | W. Va. Code § 55-7B-4 | |
| WY | 2 yrs | Wyo. Stat. Ann. § 1-3-107 | |

### 5C. Negligence Model — All 50 States + DC

**Pure Contributory Negligence (plaintiff barred by ANY fault):**
- Alabama, Maryland, North Carolina, Virginia, District of Columbia (5 jurisdictions — 4 states + DC)

**Pure Comparative Fault (plaintiff recovers reduced by % fault, even if 99% at fault):**
- Alaska, Arizona, California, Florida, Kentucky, Louisiana, Mississippi, Missouri, New Mexico, New York, Rhode Island, Washington

**Modified Comparative — 51% Bar (plaintiff barred if 51% or more at fault):**
- Arkansas, Colorado, Connecticut, Delaware, Georgia, Hawaii, Idaho, Illinois, Iowa, Indiana, Kansas, Maine, Massachusetts, Michigan, Minnesota, Montana, Nevada, New Hampshire, New Jersey, Ohio, Oklahoma, Oregon, Pennsylvania, South Carolina, South Dakota, Tennessee, Texas, Utah, Vermont, West Virginia, Wisconsin, Wyoming

**Modified Comparative — 50% Bar (plaintiff barred if 50% or more at fault):**
- Nebraska, North Dakota

### 5D. Dog Bite Liability — Strict Liability vs. One-Bite States

**Strict Liability States (owner liable regardless of prior knowledge):**
AK, AZ, CA, CO, DE, FL, GA (partial), HI, IA, IL, IN, KY, LA, MA, ME, MI, MN, MO (partial), NE, NH, NJ, NY (partial), OH, OK, OR, PA (partial), RI, SC, TN, TX (partial), UT, WA, WI, WV

**One-Bite/Scienter States (must prove prior knowledge of viciousness):**
AL, AR, DC, GA (general), ID, KS, MD, MS, MT, NC, ND, NM, NV, NY (general), SD, VA, VT, WY

---

## 6. WORKFLOW GATE — BEFORE INSERTING OR UPDATING ANY RULE

```
STEP 1: Identify rule type → (SOL / Negligence Model / Dog Bite / Pleading / Procedural)
STEP 2: Run PASS 1 (Section 3) — document result: PASS or FLAGGED
STEP 3: Run PASS 2 (Section 3) — document result: PASS or FLAGGED
STEP 4: If either FLAGGED → write to logs/rule_audit_errors.log, set review_status='flagged_error', do NOT set is_active=true
STEP 5: If both PASS → set review_status='ai_verified_pending_attorney'
STEP 6: Populate rule_description with actual legal standard text (NOT NULL)
STEP 7: Attorney review → if approved → set review_status='document_verified'
```

---

## 7. ERROR LOGGING REQUIREMENT

Any flagged error MUST be written to `logs/rule_audit_errors.log` with:
```
TIMESTAMP | rule_name | error_type | stored_value | correct_value | action_taken
```

Example:
```
2026-03-02 | NC-SLIP-FALL-CONTRIBUTORY-NEGLIGENCE | wrong_statute | N.C.G.S. § 28A-18-1 (Wrongful Death Act) | Common law — no single statute; remove statute field | CORRECTED
```

---

## 8. WHAT THIS PROTOCOL DOES NOT DO

This protocol cannot guarantee legal advice or attorney-level accuracy. It prevents:
- Obvious wrong-statute-for-wrong-cause-of-action errors
- Wrong SOL periods that are off by a year or more
- Wrong negligence model assignments
- Self-attestation of verification

It does NOT replace:
- Licensed attorney review of every active rule before production use
- State-specific nuance (e.g., discovery rule tolling for minors, government immunity filing deadlines)
- Annual review for statutory changes

---

## 9. ATTORNEY SPOT-CHECK PACKAGE REQUIREMENTS

When handing to attorney, include:
1. `logs/rule_audit_errors.log` — all flagged errors and corrections
2. `logs/rule_audit_verified.log` — all rules that passed dual verification
3. A list of rules where `review_status = 'ai_verified_pending_attorney'`
4. The specific statute citations for their state(s) of expertise to cross-check
5. Flag all rules where `rule_description IS NULL` (these must be populated before production)

---

**END OF PROTOCOL v3**
