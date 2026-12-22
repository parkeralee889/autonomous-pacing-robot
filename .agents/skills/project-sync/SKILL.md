---
name: project-sync
description: >-
  Dynamically discovers, audits, and synchronizes all active planning, BOM, and
  reference Markdown files (such as PLAN.md, docs/*_bom.md, docs/cad_reference_models.md,
  and any future spec docs) after hardware, scope, or wiring changes, before
  ordering parts, or when the user asks to sync or audit the project. Excludes
  non-Markdown image assets in docs/ (e.g., .jpg layout diagrams) by default.
---

# Project Sync Audit Runbook

Use this workflow after major edits (3+ active `.md` files, platform/component swaps, or rewiring), before ordering hardware, or whenever the user asks to audit project consistency.

## Scope Rule
- **Included:** All active planning, BOM, architecture, and reference `.md` files in the workspace—including active Markdown specs inside `docs/` (discovered dynamically; exclude `AGENTS.md` and `.agents/**`).
- **Excluded by default:** Leave non-Markdown image assets in `docs/` (e.g., `.jpg` layout diagrams) untouched and do **not** flag them as out of sync unless the user explicitly asks to update them.

## Steps

1. **Discover Active Markdown Files**
   Find every active `.md` file dynamically so newly added planning docs are automatically included:
   ```powershell
   Get-ChildItem -Recurse -Filter *.md -File | Where-Object { $_.FullName -notmatch '\\(\.git|\.agents)\\' -and $_.Name -ne 'AGENTS.md' } | Select-Object FullName, Length
   ```
   Group them mentally by role: **Master plan**, **BOMs**, **Technical/CAD references**, and **Other planning/spec docs**. Confirm each doc owns one clear topic and cross-links to other `.md` files as needed when referencing information that lives there—rather than duplicating details—so information stays consistent and mistakes are less likely.

2. **Check Scope & Feature Alignment (v1 Core vs. v2+ Optional)**
   Verify every active v1 core component/feature appears consistently—and every removed or deferred v2+ item stays out of v1 core sections—across all discovered planning, BOM, and reference `.md` files.

3. **Check Wiring & Signal Alignment**
   Compare any wiring diagrams (e.g., Mermaid diagrams in BOM or architecture docs) node-by-node and edge-by-edge against:
   - Core v1 part tables (no removed or deferred boards/sensors)
   - Signal-level/pin notes in mechanical/sensor BOMs
   - Architecture summaries and bring-up milestones in `PLAN.md`

4. **Verify Exact BOM Math & Line Counts**
   Re-sum from actual table rows (never mental deltas):
   - Core line count & subtotal in each BOM
   - Combined v1 total & live price range
   - Every fallback/alternative scenario total (verify budget-cap claims across the full stated range, not only the midpoint)
   - Identical summary figures wherever referenced across other `.md` files

5. **Run Stale-Term Sweep**
   Search all discovered active `.md` files (case-insensitive) for removed, renamed, or superseded part names, SKUs, and acronyms:
   ```powershell
   $docs = Get-ChildItem -Recurse -Filter *.md -File | Where-Object { $_.FullName -notmatch '\\(\.git|\.agents)\\' -and $_.Name -ne 'AGENTS.md' }
   $docs | Select-String -Pattern '<term1>|<term2>|<sku>' -CaseSensitive:$false
   ```
   Inspect every match—only deliberate negated disclaimers (e.g., "not used in v1") or clearly labeled optional/v2+ sections should remain.

6. **Check Reference & CAD Spec Compliance**
   - Verify reference specs stay aligned with active v1/v2+ parts.
   - When `docs/cad_reference_models.md` is present, verify compliance with `.agents/skills/cad-reference-spec/SKILL.md` (5-column schema, official-only links, weights, caliper checklist).
   - Do not bump "listings checked" dates unless live store listings were actually re-verified.

7. **Run Independent Read-Only Subagent Audit**
   Invoke a `research` subagent (read-only; no edits) to read all discovered active `.md` files (including `docs/*.md`, skipping non-Markdown image assets in `docs/`) and return a concise line-numbered pass/fail checklist for Steps 2–6.

8. **Resolve Findings & Report**
   Fix any discrepancies caught, re-run Step 5 on touched terms if needed, and share a concise pass/fail summary with clickable `file://` links.
