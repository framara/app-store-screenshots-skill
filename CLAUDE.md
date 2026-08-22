# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repo Is

This is a **Claude Code skill** (not an application). It documents and tools an end-to-end pipeline for producing localized, caption-framed App Store screenshots (iPhone + iPad) and replacing them on App Store Connect. Installed via `npx skills add framara/app-store-screenshots-skill`.

## Repository Structure

- `SKILL.md` — the entry point Claude Code reads when the skill activates: prerequisites, the six-phase summary, the hard-won automation rules, and the routing list to references.
- `references/` — six deep dives: `design-principles.md` (concept/creative direction, read before Phase 0) plus five phase-specific ones (sizes-and-devices, captions, capture-locales, compositor, asc-upload). SKILL.md routes to these; keep the routing list in sync.
- `references/examples/` — seven annotated reference listings (3 panels each) that `design-principles.md` cites by filename; the prose is written to be read *with* the images open.
- `scripts/` — working code meant to be COPIED into an app's repo and adapted: `generate.py` (frame compositor), `captions.example.json` (data shape), `loop_locales_skeleton.py` (per-locale capture loop), `verify_asc_screenshots.py` (post-upload verification).
- `assets/` — README imagery only.

## Editing Guidelines

- SKILL.md stays concise — it loads into context on every activation. Depth belongs in `references/`.
- Every rule in SKILL.md's "Hard-won rules" section was learned from a real failure; don't soften or remove them without strong evidence the underlying behavior changed.
- `design-principles.md` is creative direction credited to Scrnsht Studio, not our own field notes — keep the attribution, and keep the "applied to this pipeline" paragraphs, which are the part that ties it back to `generate.py`/`captions.json`.
- Scripts are stdlib-only Python by design (plus external CLIs: `axe`, `asc`, `simctl`, Chrome). Keep them dependency-free.
- Sizes, display types, and CLI flags drift with new devices and tool versions — when updating, verify against `asc screenshots sizes --all` and the current ASC API rather than trusting the tables.
