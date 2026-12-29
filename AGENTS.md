# Autonomous Pacing Robot — Project Sync Rules

These rules keep all active planning, BOM, and technical reference Markdown files aligned as the project grows—without hardcoding a fixed list of files.

## Document Roles (Dynamic Scope)
Treat **every active planning, BOM, architecture, or reference `.md` file** in the workspace (excluding `AGENTS.md` and `.agents/**`) as part of the synced doc set, organized by role:
- **Master plan** (e.g., `PLAN.md`) — Project goals, v1 vs. v2+ scope, methodology, milestones, and open decisions.
- **Bills of materials** (e.g., `docs/*_bom.md`) — Part selections, prices, vendor links, subtotals, combined totals, fallback totals, and wiring diagrams.
- **Technical & CAD references** (e.g., `docs/cad_reference_models.md`) — Dimensions, weights, mounting patterns, keep-outs, and official specs (follow `.agents/skills/cad-reference-spec/SKILL.md` when editing CAD specs).
- **Future planning/spec `.md` files** — Whenever a new planning or reference `.md` file is created, give it one clear topic to own, cross-link to other `.md` files as needed when referencing information that lives there instead of duplicating it, and include it automatically in all future sync sweeps.

**Included vs. intentionally excluded by default:** Active Markdown specs inside `docs/` (e.g., `docs/*_bom.md`, `docs/cad_reference_models.md`) **are** included in the synced doc set. Do **not** modify or flag non-Markdown image assets inside `docs/` (e.g., `.jpg` layout diagrams) as out of sync unless the user explicitly asks to update them.

## Mandatory Cross-Doc Sync Guardrails
1. **Single Source of Truth:** Avoid duplicating detailed specs, vendor URLs, or full line-item tables across files—keep details in the owning file and cross-link to that `.md` file as needed whenever another doc references that information, so everything stays consistent and mistakes are less likely. Whenever a summary figure (subtotal, combined total, line count, or v1/v2 status) must appear in more than one file, update every copy in the same turn.
2. **Same-Turn Ripple Updates:** Whenever a part, feature, or wiring path is added, removed, swapped, or moved between v1 and v2+, propagate the change in the **same turn** across every affected active `.md` file (tables, line counts, subtotals, fallback totals, wiring diagrams, reference specs, and plan milestones).
3. **Exact Math Recalculation:** Re-sum every affected table line by line from the actual entries (never estimate deltas mentally). Verify price ranges and fallback totals, and state whether budget claims hold at the midpoint or across the full range.
4. **Post-Edit Stale-Term Sweep:** After removing, renaming, or deferring any part or feature, run a case-insensitive search across all active workspace `.md` files (excluding `AGENTS.md` and `.agents/**`) for its name, SKU, part number, and acronyms before replying. Check every remaining match.
5. **Independent Audit on Major Changes:** Whenever an edit touches 3+ active `.md` files, swaps a core platform/component, or rewires a subsystem, activate `.agents/skills/project-sync/SKILL.md` and run a read-only `research` subagent consistency audit before finishing.
6. **Respect CAD Spec Standard:** Always follow `.agents/skills/cad-reference-spec/SKILL.md` when editing `docs/cad_reference_models.md`.

## Environment & Installation Rules
- **Local Python Environments Only:** Never install Python packages or Python dev CLIs (e.g., `pytest`, `ruff`) globally. Always install and run them inside the project's local `.venv`—explicitly invoke `.venv\Scripts\python.exe` (Windows PowerShell) or `.venv/bin/python` (Raspberry Pi) rather than assuming a shell has `.venv` activated.
- **Match `pyproject.toml` Extras to the Machine:** Use the optional dependency groups in `pyproject.toml` (`[dev]`, `[ml]`, `[pi]`) so the Windows PC and Raspberry Pi 5 each install only what they need (e.g., keep PyTorch off the Pi).
- **Isolate Heavy/Conflicting Stacks Locally:** Keep CAD dependencies (`build123d`) local to the project; if they conflict with ML (`torch`) or Python version constraints, use a separate gitignored local venv (e.g., `.venv-cad`, adding it to `.gitignore`) rather than installing globally.
- **Global Installs for System Tools Only:** Reserve global/system installs for base runtimes, drivers, and desktop apps (Python, Git, OpenSSH, NVIDIA drivers, VS Code, Bambu Studio).
- **Raspberry Pi OS Packages (`apt`):** On the Pi 5, use `apt` only for OS services and hardware utilities (`NetworkManager`, `v4l-utils`, `udev`, `systemd`, or OS-packaged GPIO/camera bindings). If the Pi `.venv` needs `apt`-installed Python hardware libraries (such as `python3-lgpio` or `python3-picamera2`), create it with `python3 -m venv --system-site-packages .venv`.
