---
name: cad-reference-spec
description: >-
  Use this skill when creating, updating, or auditing hardware CAD reference and
  dimension specification files (such as cad_reference_models.md) for CAD
  workflows. Enforces exact-millimeter
  envelope tables, strict official-only references, SKU sub-part checks, and
  live URL verification.
---

# CAD Reference Spec Sheet Standard

## 1. Core Principle

In CAD workflows (AI-assisted or manual), reference documents exist to **minimize measurement errors**, not to catalog every community 3D model online. Exact millimeter envelopes, mounting-hole pitches, fastener sizes, and port/cable keep-outs drive accurate geometry directly; official manufacturer STEP files are imported only when needed as 3D collision-check ghosts.

## 2. Mandatory Document Structure & 5-Column Schema

Every hardware CAD reference file MUST include:

1. **CAD Coverage Summary:** Group parts into:
   - Official manufacturer 3D STEP models (no login vs. login-gated)
   - Official 2D mechanical drawings / datasheets
   - Parametric keep-out box models (no official CAD; direct calipers required)
2. **CAD Usage Tips:** Note which official STEPs can be imported for collision checks and which parts are modeled as parametric keep-out boxes.
3. **Structured Component Tables** using these exact 5 columns:

| Part | Envelope (L × W × H) & Weight | Mounting Pattern & Fasteners | Port / Cable / Z Keep-Outs | Official Reference (STEP / PDF / DXF) |
| :--- | :--- | :--- | :--- | :--- |

4. **Parts Requiring Caliper Verification Before Printing:** Explicit checklist of every physical dimension, clone tolerance, or chassis boss that must be measured before final printing.

## 3. Strict Source & Anti-Bloat Rules

- **Allowed links:**
  - Official manufacturer 3D STEP / IGES models, 2D mechanical drawing PDFs, DXF drill guides, exploded-view schematics, or official Parts List PDFs.
  - Official manufacturer-uploaded CAD hosted on GrabCAD (e.g., Seeed Studio's official Wio-SX1262 STEP upload), explicitly labeled as an official manufacturer upload.
  - Product or store spec pages are fine to check during research and fine to include in the final table when they are the actual source of official `L × W × H` dimensions or weights.
- **Keep out of the final CAD spec sheet:**
  - Random community GrabCAD, Printables, Thingiverse, or MakerWorld uploads, holders, or mounts.
  - Duplicate links pointing to the same part or geometry.
  - Links that contain no physical dimensions or mechanical geometry (e.g., software setup tutorials, electrical circuit schematics, or PCB-only footprints when not designing a PCB).
  - Search-results pages (`/search`, `?q=`, `?k=`) disguised as direct model or datasheet links.
- **Missing official CAD:** Link directly to the verified spec page (if it lists dimensions) or plainly write `Box-model from verified dimensions + calipers` and add the part to the Caliper Verification checklist.

## 4. Verification Procedure Before Writing

Complete all 4 checks before saving or updating a CAD spec sheet:

1. **Exact SKU & Sub-Part Compatibility Check:** Verify exact SKU and structural sub-parts (e.g., chassis tub vs. shock towers, brackets, or clipless body mounts) in the official Parts List PDF before citing any prior-generation template or lineage.
2. **Mechanical Fact Check:** Confirm actual mounting-hole presence, pitch, and screw size from official drawings (never assume small PCBs have screw holes—e.g., Pololu `#2806` has none), official net weights, and connector/cable exit directions.
3. **Live URL Audit:** HTTP-check every external URL before writing it. Reject `404`s, resolve redirects, verify exact filenames on official `/resources` pages rather than guessing asset IDs, and reject placeholder IDs (such as non-numeric MakerWorld `US...` or Printables UUID paths).
4. **Anti-Bloat Pass:** Confirm each part carries at most 1–3 high-trust official links, zero duplicates, and only links that contribute physical dimensions, mounting specs, or 3D geometry.
