# LEVERAGE — Coding Agent Operating Instructions
## Read This Before Writing a Single Line of Code

**Version:** 1.0
**Date:** July 2026
**Classification:** Engineering — Required Reading
**Service:** TrueVow LEVERAGE™ (Compliance Validation) — zero-knowledge document validation against hierarchical legal rules
**Trust domain:** TENANTS (Clerk App 3 "TrueVow-Tenants") — external, tenant-scoped
**Prerequisite:** LEVERAGE PRD, `docs/DRAFT_COMPLIANCE_VALIDATOR_SUMMARY.md`, the platform AGENTS.md, ADR-000 (Clerk over Auth0)

> This document is the operating standard for every line of code in LEVERAGE. It is not a set of guidelines. Any deviation requires explicit justification in the PR description and sign-off from the product owner.

---

## The One Thing That Matters Most

The person LEVERAGE serves is **a solo PI attorney who just finished writing a demand letter or complaint** — at their desk, on their laptop. They have spent hours on this document. They are about to file it with a court or send it to an insurance carrier. They click "Validate" because they cannot afford to file a time-barred case, miss a required element, or violate a local court rule.

If a wrong statute-of-limitations year in a validation rule causes the validator to pass a document that is legally time-barred, the attorney files it, and the case is dismissed — you have caused **malpractice.** The attorney faces a grievance. The client's case is dead. TrueVow faces liability.

If a client-side bug sends document content to the server — even in an error log, a telemetry event, or a "debug payload" — you have **breached the zero-knowledge guarantee.** The attorney trusted TrueVow never to see their client's confidential information, and your code broke that promise. That is a bar ethics violation for the attorney and a catastrophic trust breach for TrueVow.

If a custom tenant rule silently conflicts with an inherited global template and produces contradictory results — a pass on one check and a fail on the same requirement under a different rule — the attorney does not know which to trust. The validator becomes worse than useless: it generates confusion at the moment of highest risk.

If an unhandled jurisdictional edge case silently skips validation — no pass, no fail, just a gap where a rule should have run — the attorney files a document assuming it was fully checked. It was not.

Everything below exists because any one of those failures can end a case, end a career, or end TrueVow.

---

## Part 0 — What LEVERAGE Is (So You Don't Break It)

LEVERAGE is a **client-side, zero-knowledge document compliance validation service.** The validation engine runs entirely in Vanilla JavaScript on the attorney's device, in the browser. The server-side Python FastAPI backend stores only **rule metadata** — hierarchical rule definitions, template inheritance chains, and tenant API keys. The server never receives, processes, stores, or logs document content.

The defining architectural fact: **the document never leaves the attorney's device.** The client-side `web/draft/` directory contains the validation engine. When the attorney clicks "Validate," the engine applies synced rules against the open document locally. Rule definitions are fetched from the server (`GET /api/v1/validation-rules`), cached client-side, and applied in the browser. Document content is never transmitted.

The server-side Python backend (FastAPI + PostgreSQL + SQLAlchemy 2.0.36 + Alembic) manages: rule CRUD, the 5-level hierarchy (universal → practice area → specialization → document type → jurisdiction/court), global template inheritance, tenant custom rule overrides, and rule sync to the client. PyPDF2 and python-docx are used server-side **only for rule metadata import/export** — never for client document parsing.

Five constraints are non-negotiable:
1. **Document content never leaves the device.** Not in an API call, not in an error log, not in a telemetry event, not in a "debug" payload. The client-to-server wire carries only rule requests and rule data. Every line of client-side JavaScript must be audited for this guarantee.
2. **The validator must fail-closed on unknown jurisdictions.** If a rule set for a jurisdiction combination does not exist, the validator reports "Validation rules not available for this jurisdiction" — never a silent pass.
3. **Rule correctness — especially statute-of-limitations years — is life-or-death.** Every SOL rule must be versioned, sourced to a state statute, and tested with a date known to be before and after the deadline.
4. **Hierarchy resolution must be deterministic and auditable.** When global template, practice-area default, and tenant custom rule all speak to the same requirement, the resolution order must be explicit, and the winning rule must be traceable.
5. **No false positives.** A pass on a non-compliant document is infinitely worse than a fail on a compliant one. When ambiguous, the validator must flag for attorney review — it must never silently pass.

---

## Part 1 — Build Philosophy

### 1.1 Boring is a Feature
The client-side validation engine is Vanilla JavaScript — not React, not a framework, not a bundler-dependent library. It runs in the browser with zero build step and zero dependency on a specific framework version. The server-side is FastAPI + PostgreSQL + Alembic because this stack is documented, tested, and boring. **The test:** can a developer clone this repo and run the validation engine with `python -m http.server` in `web/draft/`? If no, simplify until yes.

### 1.2 Simple is Not Simplistic
Simple code means: one validator function checks one rule at one level of the hierarchy. The resolution engine applies inherited + custom rules and produces one result per requirement. Names say what they contain. No dynamic rule evaluation, no `eval()`, no runtime code generation.

### 1.3 No Premature Abstractions
The 5-level hierarchy abstraction exists because jurisdiction × practice area × document type is a real, multiplicative requirement — that earns its keep. The template-inheritance abstraction exists because "inherit global, override per tenant" is a real requirement. Everything else: build the simplest thing that works today.

### 1.4 The Attorney is Always Right About Their Trust
If a real attorney would hesitate before clicking "Validate" because they are not sure whether their document content is safe — the behavior is wrong, even if technically correct. The validator's UI must be transparent about what is checked locally, what is fetched from the server, and what is never transmitted.

---

## Part 2 — Code Quality Rules (Non-Negotiable)

### 2.1 Every Function Does One Thing
`validateStatuteOfLimitations()` checks SOL. `resolveRuleHierarchy()` resolves inheritance. `syncRulesFromServer()` fetches rules. These are three functions, not one. Max length is what fits on one screen (~40–50 lines including JSDoc/docstring).

### 2.2 Name Everything Like a Sentence
`checkStatuteOfLimitations(documentDate, stateCode)` — not `chk(d, s)`. Never single-letter names outside loop counters. Never `data`, `result`, `info`, `obj`, `thing`, or `stuff`. A validation rule variable named `rule` in a function that handles five hierarchy levels is undebuggable.

### 2.3 Explicit Over Implicit
Keyword arguments in Python, named parameters in JavaScript. No positional arguments beyond two. Never `*args`/`**kwargs` in business logic. A mis-ordered argument in rule resolution silently applies the wrong rule to the wrong jurisdiction.

### 2.4 Type Everything
Python: `mypy` on every commit. JavaScript: JSDoc type annotations on every validation-engine function. Type hints are part of the code, not optional documentation. Run `mypy` on every commit and fail CI on errors.

### 2.5 Handle Every Error Path — Especially in the Validation Engine
No bare `try/catch` that swallows validation errors. A silent catch in the validation loop means a rule was skipped — the attorney never knows, and a non-compliant document passes. Every caught error must be surfaced to the validation report with a rule reference and a message.

### 2.6 DRY — But Not at the Cost of Clarity
Do not share validation logic between the client-side engine and the server-side rule manager. They operate on different data in different contexts. Sharing a "rule parser" that runs in both places is how a server-side-only assumption (like "document text is available") breaks the client.

### 2.7 Comments Explain Why, Not What

```python
# Wrong — restates the code
# resolve the rule by checking tenant override first
rule = tenant_rules.get(rule_id) or global_templates[rule_id]

# Right — explains the legal reason for the resolution order
# Tenant overrides take precedence over global templates because a firm's
# internal practice standards (e.g., stricter local filing deadline) must
# never be silently downgraded by a global default. Resolution order:
# 1. Tenant custom rule (explicit override)
# 2. Inherited template customization
# 3. Global template default
# 4. Practice-area default
# 5. Universal fallback
rule = resolve_rule(rule_id, tenant_id, jurisdiction, template_chain)
```

### 2.8 Write the Test Before You Think You're Done
Every piece of business logic has a test before the PR opens. The pyramid: unit tests for each validator at each hierarchy level; integration tests for rule resolution with inheritance chains and tenant overrides; end-to-end tests where a known document is validated against a known rule set and produces expected pass/fail results. Coverage floor is 80%; **the hierarchy resolution engine, statute-of-limitations validation, and jurisdictional routing must be at 95%+** and must have tests proving correct resolution, correct SOL calculation, and fail-closed on unknown jurisdictions.

---

## Part 3 — Architecture Rules (Non-Negotiable)

### 3.1 Client-Side Code Owns Validation — Server-Side Code Owns Rules
The `web/draft/` directory contains the validation engine. It validates documents, renders results, and manages local rule cache. The `app/` directory contains the server: rule CRUD, hierarchy management, template inheritance, and rule sync endpoints. Never put validation logic in the server. Never put rule-management logic in the client. The boundary is the API.

### 3.2 The Validation Engine Never Makes a Network Call During Validation
Rule sync happens before validation. Once validation starts, the engine runs entirely from local cache. No `fetch()` inside a validation loop. A network call during validation is a vector for document-content leakage.

### 3.3 Never Transmit Document Content — Audit Every Outbound Byte
This rule has its own section because the mistake is catastrophic. Every outbound network call from the client-side code must be audited. The only allowed outbound payloads are: rule-set requests (jurisdiction, practice area, document type — no document text), and optional telemetry events (rule IDs applied, pass/fail counts — never document content, never field values, never free text). **Never** include a "debug payload," a "crash dump," or an "error context" that might contain document text. A Sentry breadcrumb that captures a field value is a breach.

### 3.4 The Rule Hierarchy Is Deterministic and Must Never Silently Resolve to the Wrong Rule
Resolution order: Tenant Custom Rule > Inherited Template Customization > Global Template > Practice-Area Default > Universal Fallback. This order must be enforced in every resolution path. A resolution that picks the global template when a tenant override exists is a bug. A resolution that skips a level because it "shouldn't apply" without logging is a bug. Every resolution must be traceable via a `resolution_chain` field on the result.

### 3.5 Fail-Closed on Unknown Jurisdictions
If a rule set for `jurisdiction_state=WY, jurisdiction_county=Laramie, document_type=complaint, practice_area=personal_injury` does not exist, the validator returns: "Validation rules are not available for this jurisdiction and document type. Please contact your firm administrator to request rule coverage." It must never return an empty rule set and report "all checks passed."

### 3.6 No Business Logic in Routers
FastAPI routers parse, authorize, validate, route, and format. Business logic lives in service classes. No SQL in routers, no rule-resolution `if/else` in routers.

### 3.7 The Service Layer Owns Business Logic
Every service takes its dependencies via constructor injection and is testable without a live database. Rule resolution, template inheritance, and rule-sync packaging must be testable as isolated units.

### 3.8 Database Access is Explicit — and Always Tenant-Scoped
Use async SQLAlchemy with explicit loads; no lazy loading, no N+1. **Every query that touches rules or templates must scope to the tenant or global namespace explicitly.** A missing tenant scope means one firm's custom rules leak to another. Tenant custom rules for Firm A must never appear in a rule sync for Firm B.

### 3.9 Migrations Are Permanent (Alembic)
Every schema change is an Alembic migration with a working `downgrade()`. Never edit an applied migration; write a new one to correct it. Never run raw SQL against production. Test the downgrade in dev before merge.

### 3.10 Environment Variables Are the Only Configuration
No hardcoded URLs, keys, or thresholds. Every value that differs between environments is an env var. Keep `.env.example` current in the **same PR** that adds a variable. Never commit a real `.env`.

### 3.11 Explicit Disabled State — Never Infer Capability from Absence
Every optional capability (specific document-type validator, email attachment validation) has an explicit `disabled` state via env var. An absent env var raises immediately with a message that tells the developer exactly what to set and why.

### 3.12 Auth — Consume `@truevow/auth-client`, Never Import Clerk Directly
Clerk (App 3 "TrueVow-Tenants") is the platform-wide auth standard. The LEVERAGE frontend consumes the shared `@truevow/auth-client`. The FastAPI backend verifies the Clerk-issued JWT in its auth middleware and normalizes claims into `AuthContext(userId, firmId, role, permissions)`. **Every endpoint consumes `AuthContext`, never a raw token or Clerk object.** Why: services stay testable, intent stays readable, and any auth claim change is isolated to one adapter.

### 3.13 Observability Is Part of the Feature
LEVERAGE ships OpenTelemetry + Sentry. Every rule sync, every resolution, and every tenant-rule change emits a span/metric. The client-side engine may report aggregate validation statistics (rule IDs applied, pass/fail counts per rule level) **with zero document content, zero field values, and zero free text.** Client errors go to Sentry with `firmId` tags — never with document content in breadcrumbs, error messages, or attached payloads.

---

## Part 4 — The Zero-Knowledge Guarantee (Zero Tolerance)

### 4.1 Document Content Never Leaves the Device — Period
This is the centerpiece of LEVERAGE's architecture and the promise every attorney relies on. No API endpoint receives document text. No error-reporting path transmits document content. No telemetry event includes a field value. No "debug mode" sends the document to the server. **Any code path that could transmit document content off-device must be treated as a P0 security vulnerability and must not merge.** The `web/draft/` code must have zero outbound network calls that include a string parameter whose contents are not known at build time, except for rule-key strings (jurisdiction codes, document type identifiers, rule IDs).

### 4.2 Validation-Rule Correctness Is Life-or-Death
A wrong statute-of-limitations year (e.g., 1 year instead of 2 years for a given state and cause of action) will cause the validator to fail a document that is actually within the deadline — or pass one that is time-barred. SOL rules must be:
- sourced to a specific state statute citation,
- versioned,
- tested with known-before and known-after dates,
- updated within 24 hours of any statutory change,
- flagged with a `last_verified_date` that triggers review alerts.

### 4.3 Hierarchy Resolution Must Never Be Silent or Ambiguous
When a tenant custom rule, an inherited template, and a global default all address the same requirement, the resolution order (§3.4) is absolute. The result must include a `resolution_chain` field documenting which rule won and why. The attorney must be able to click through and see: "This check used your firm's custom rule (overrides the global default)."

### 4.4 Never Skip Validation Silently
If a jurisdiction, document type, or practice area combination has no matching rules, the validator must explicitly fail-closed (§3.5). If a rule evaluation throws an exception, the validator must report the exception per-rule (rule ID, error type, human message) — not skip the rule and continue. A validator that silently skips a check is worse than no validator: it creates false confidence.

### 4.5 Stale Rule Sync Must Be Detected
The client-side engine must track when rules were last synced. If the sync timestamp is older than a configured threshold (default: 7 days), the validator must surface a warning before running: "Your validation rules were last updated on [date]. Rules may have changed since then. We recommend syncing before validating." It must never silently validate against stale rules.

### 4.6 Custom Rule Conflicts Must Be Surfacable
If a tenant creates a custom rule that directly contradicts an inherited template (e.g., sets SOL to 1 year when the global template says 2 years for that state), the server must flag the conflict at rule-save time. The tenant admin must confirm the override. The validator must report which rule was applied and note the override.

### 4.7 Secrets Never Touch Git
`fly secrets set` for production, `.env.local` for dev, `.env.example` (placeholders only) in git. If a secret is ever committed: rotate it first, then scrub history, then notify the team.

---

## Part 5 — The Attorney Experience (This Is the Product)

### 5.1 Validation Must Feel Instant — and Local
The attorney clicks "Validate" and sees results in under 500ms. This is achievable because the validation engine runs locally on the device with no network round-trip. Do not introduce synchronous server calls in the validation path.

### 5.2 Results Must Be Actionable, Not Academic
Every finding says: what the rule requires, what the document has (or is missing), what the attorney must do to fix it, and the citation/authority. "Statute of limitations may be expired" is not actionable. "This document references an accident date of January 15, 2024. The Arizona statute of limitations for motor vehicle personal injury claims is 2 years (A.R.S. § 12-542). The filing deadline was January 15, 2026 — 176 days ago. Verify the accident date and tolling circumstances before filing." is actionable.

### 5.3 The Zero-Knowledge Guarantee Must Be Explicitly Reassured
The validate screen must state: "Your document is validated on your device. TrueVow never receives, stores, or sees your document content." Before each validation run, a brief confirmation: "Validating locally — nothing is being sent to TrueVow."

### 5.4 Errors the Attorney Sees Are Written for a Non-Technical Person
Error and empty states are plain English with a next action and a support contact — never HTTP codes, stack traces, "null", "undefined", "NetworkError", or JSON. An empty rule-set result says "We don't have validation rules for this jurisdiction yet. Request coverage at support@truevow.law." — not "No rules found."

### 5.5 Rule Management Must Be Accessible to a Non-Technical Firm Admin
The SaaS Admin and tenant rule-management pages must use plain legal English. Rule fields are labeled with what they check, not database column names. "Statute of Limitations (years)" not `sol_years`. "Practice Area" not `practice_area_enum`.

---

## Part 6 — Code Review Standards

### 6.1 The PR Description Is Part of the Code
Every PR states: what changed (plain English), why (link to spec/issue), how to test it manually (step by step), and any risks. "Fixed the validator" is not mergeable.

### 6.2 Four-Eyes Rule for High-Stakes Code
Explicit second-reviewer sign-off — a comment confirming the specific concern was checked — is required for any change that:
- touches the **client-side validation engine** (`web/draft/`) — especially any outbound network call,
- modifies **statute-of-limitations rules** or SOL calculation logic,
- modifies the **hierarchy resolution engine**,
- changes **rule sync** between server and client,
- changes **auth/authorization** or tenant scoping,
- introduces any new outbound data path from the client.

### 6.3 Zero-Knowledge Audit Required for Client-Side Changes
Any PR that touches `web/draft/` must include a reviewer comment explicitly confirming: "I have reviewed every outbound network call and data path in this change. No document content is transmitted." This is a binary gate — no exceptions.

### 6.4 Migrations Require Extra Care
Before merge: `alembic upgrade head` and `alembic downgrade -1` both succeed on a fresh DB and on a DB with existing data; the schema matches the spec data model. No migration merges on a Friday.

### 6.5 No Dead Code
No commented-out code, no unused imports, no TODOs older than a sprint. The only allowed marker is `# AGENT CHOICE: [description] — flagged for review`, to be resolved next sprint.

---

## Part 7 — Deployment Rules

### 7.1 Production Is Sacred
Production is where real attorneys validate real documents with real filing deadlines. A silent validation-skip in production is a malpractice event waiting to happen. Pipeline: merge to `main` → auto-deploy to staging → full test suite including client-side engine smoke tests → manual, signed-off production deploy, logged (who/when/what). No production deploys on Friday afternoon. No production deploy that has not run in staging — **including a live validation run in the staging client against a test document with known expected results.**

### 7.2 Secrets Never Touch Git
See §4.7.

### 7.3 Rollback Must Be Possible in Under 5 Minutes
Every deploy is rollback-able and tested in staging first. A bad deploy that breaks the client-side engine means every attorney clicking "Validate" gets a broken experience or, worse, silently skipped validations.

---

## Part 8 — The Simplicity Test

Before marking any work complete, run it through these:

1. **Would a developer joining today understand the validation engine, hierarchy resolution, and rule-sync flow in 30 minutes without asking anyone?** If no: simplify or comment until yes.
2. **Could any code path — error handler, debug log, telemetry event — transmit document content off the device?** If yes: do not merge. Redesign until impossible.
3. **If an attorney validates a document in an unsupported jurisdiction, do they get a clear "not available" message — not a silent pass?** If they get a silent pass: fix until they get a fail-closed message.
4. **Would a wrong statute-of-limitations year be caught by a test before it reaches production?** If no: add the test per-state before the PR merges.
5. **Could a custom tenant rule silently conflict with an inherited template without the attorney knowing which rule won?** If yes: surface the resolution chain explicitly.

---

## Report to the Orchestrator — Mandatory Session Protocol

You are not working alone. This service reports to the TrueVow CTO Orchestrator, whose **only** real-time visibility into your work comes from two channels: your **git state** and your **check-ins**. If you never check in, the orchestrator dashboard shows this service as `NEGLECTED`, the CTO is flying blind, and stalled or half-finished work stays invisible.

A task is not "done" until the check-in is posted. **Intent is not completion.**

**Start of every session:**
```
python ../TrueVow_Shared_Orchestration/orchestrator.py sync-memory
python ../TrueVow_Shared_Orchestration/orchestrator.py scan-services
python ../TrueVow_Shared_Orchestration/orchestrator.py agent-checkin start "LEVERAGE: <task> | resuming from <state> | goal: <what success looks like>"
```

**During work — record decisions as they happen:**
```
python ../TrueVow_Shared_Orchestration/memory.py remember <category> "<title>" "<content>" --importance N
```

**End of session — write back, then push:**
```
python ../TrueVow_Shared_Orchestration/orchestrator.py agent-checkin done "LEVERAGE: <accomplished> | outcome: <result> | learned: <insight> | next: <remaining>" --status DONE
python ../TrueVow_Shared_Orchestration/orchestrator.py push-memory
```

**If blocked — raise it immediately, never go silent:**
```
python ../TrueVow_Shared_Orchestration/orchestrator.py agent-checkin blocked "LEVERAGE: <blocker> | attempted: <what you tried> | need: <what unblocks you>"
```

**RULE 0 — No fabrication.** Never report a build, a test count, or a metric you did not actually produce. If a command did not run green in front of you, it is not green. A stub result is not a real result. Binding platform-wide.

---

## The Final Instruction

You are not building a document validator. You are building the last line of defense between a PI attorney and a malpractice claim — and between a client's confidential legal documents and a data breach. The attorney trusts that clicking "Validate" means every applicable rule has been checked, every jurisdictional requirement has been verified, and not a single word of their client's protected information has left their computer.

A wrong SOL year. An unhandled jurisdiction. A silent skip. A single line of document text in a crash log. Any one of these ends a case, ends a career, or ends the zero-knowledge promise that LEVERAGE exists to keep.

The code you write is the difference between an attorney who files with confidence and an attorney who files a time-barred complaint because your validator said it was fine.

Write code like it matters. Because it does.

---

*These instructions apply to every line of code written for LEVERAGE. They are the operating standard, not guidelines. Any deviation requires explicit justification in the PR description and product-owner sign-off.*

*Last updated: July 2026*
