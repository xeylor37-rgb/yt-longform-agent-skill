# Changelog

## 3.2.0 — 2026-12-17: asset-first production engine

Backward-compatible minor release. Asset-first production is the default for new episodes (`scripts/new_episode.py`).
3.1 projects (no asset layers) and 3.0 projects (no `project.json`) stay valid and are produced as before.

- **Asset-first by default** (`references/ASSET_FIRST_PRODUCTION.md`):
  - every beat names a `visual_source` (asset, asset with characters, characters, archival, title card, custom 3D);
  - custom 3D needs a written justification;
  - the custom-environment-first approach is now an explicit opt-out (`production.mode: custom_environment`).
- **Episode folders:** `scripts/new_episode.py` creates `<series>_epNN_<title>/` with every layer on, the asset
  folders, a production README and templates. It never overwrites.
- **Free asset acquisition:** `scripts/asset_fetch.py` searches and downloads from Wikimedia Commons (image, video,
  audio), Openverse (image, audio) and Poly Haven (HDRI, texture, model). No account, key or paid service is
  needed. It enforces size limits and MD5 checks, and registers owner-supplied files with `add-local`.
- **Licence verification:** `scripts/asset_license.py` allows CC0, public domain, CC BY (with credit) and confirmed
  owner material. It allows CC BY-SA only with the owner's opt-in, and rejects NC, ND, GFDL-only, unknown and
  missing licences. `assets/ATTRIBUTION.md` holds the credits for the video description.
- **Optimisation:** `scripts/asset_optimize.py` makes production copies (JPEG, H.264, 48 kHz WAV). Raw files are
  hash-checked and never modified.
- **FAST_FIRST_OUTPUT_MODE = 50X:** `scripts/build_preview.py` renders a complete, frame-exact first-pass preview of
  the whole film from the original narration and the chosen assets, with labelled cards for missing pictures. It
  reports the measured speed factor: 61.7x real time for a 16-minute, 160-beat test film on the development machine.
- **Validation:** asset and preview checks AS0–AS5, PV1 and PV2 in `scripts/validate_project.py`
  (`QUALITY_CONTROL.md` section G).
- **Schemas:**
  - new `schemas/asset_manifest.schema.json`;
  - `project.schema.json` accepts 3.2 (`episode`, `production`, `asset_policy`, and the `asset_first` and
    `fast_first_output` features);
  - `beat.schema.json` adds the optional `visual_source`.
- **Docs, adapters and tests:** all six adapters have a 3.2 section; there is a new example,
  `examples/asset_first_example/`; and `tests/test_v32.py` is run by `tests/test_skill.py`. The existing 3.1 tests
  are unchanged.
- **Unchanged:**
  - the original-narration policy;
  - the visual anchor system, beats and VO-first timeline;
  - the 14-character system and the approved sheet;
  - Lemo-Opuscar integration;
  - the 15–17 minute 1920x1080 target;
  - the no-publishing rule.

## 3.1.0 — 2026-12-17: visual anchors, beats, VO-first timeline

Backward-compatible minor release. The three new layers are optional per project. A film folder without
`project.json` is a 3.0 project and is produced and validated as before.

- **Visual anchor system** (`references/VISUAL_ANCHOR_SYSTEM.md`):
  - a per-film style definition (`visual_style.json` plus a guide), which is never the thumbnail design;
  - an anchor hierarchy: primary > environment / character > scene;
  - recorded owner approval, then a freeze with style-drift detection (`scripts/anchors.py`);
  - seven visual QC checks per anchor and per beat.
- **Beat-based storytelling** (`references/BEAT_STORYTELLING.md`):
  - a beat schema (narration, purpose, visual, focal point, environment, characters, camera, motion, sound, captions, transition, evidence, honesty, continuity);
  - adaptive beat length;
  - the narrative arc as a toolkit;
  - a beat manifest with per-beat production records, and stale-beat detection and regeneration logging (`scripts/beat_regen.py`).
- **VO-first timeline** (`references/VO_FIRST_TIMELINE.md`):
  - read-only analysis of the original narration (`scripts/analyze_narration.py`);
  - an alignment with an explicit method and confidence;
  - a deterministic, frame-exact master timeline with captions and sound cues (`scripts/build_timeline.py`).
  Provisional estimates can plan but never pass the timeline or render gate.
- **Validation:** `scripts/validate_project.py` runs the plan, timeline and render gates (`QUALITY_CONTROL.md` section F). `scripts/init_project.py` adopts 3.1 in an existing project without overwriting anything.
- **Schemas and example:** 8 JSON Schemas in `schemas/`, and a worked example in `examples/production_project_example/`.
- **Tests:** `tests/test_v31.py`, run by `tests/test_skill.py`. The existing checks are unchanged; the path check now also covers `schemas/`.
- **Unchanged:**
  - the original-narration policy (no generated, cloned or substituted narrator), now stated in `SKILL.md`;
  - the character system and the approved sheet;
  - Lemo-Opuscar integration;
  - the 15–17 minute 1080p target;
  - the no-publishing rule.
- **Source of the ideas:** techniques adapted from [vox-explainer-skill](https://github.com/CK42BB/vox-explainer-skill) (MIT). Its TTS, paid-API generators, collage style and fixed beat lengths were rejected (`references/VOX_TECHNIQUE_ADOPTION_ANALYSIS.md`).

## 3.0.0 — 2026-12-16: universal Agent Skill

- **Portable package.** `yt-longform` is now a model-agnostic, portable package that follows the
  [Agent Skills specification](https://agentskills.io/specification).
  - The frontmatter has `name`, `description`, `license`, `compatibility` and `metadata`, and nothing else.
  - The new description was supplied by the owner.
  - `SKILL.md` is under 500 lines.
- **Neutral core.** The core holds no agent-specific commands or private paths. Detail moved into
  `references/`:
  - `DOCUMENTARY_DIRECTING.md`, `RUNTIME_AND_VOICE.md`, `SOUND_DESIGN.md`, `QUALITY_CONTROL.md`,
    `DELIVERY_AND_PUBLISHING.md` and `TOOL_CAPABILITIES.md`;
  - `LEMO_OPUSCAR_WORKFLOW.md`, moved here from the library root and rewritten without redistributing
    any Lemo-Opuscar material.
- **No-publishing rule.** The owner rule that the agent never uploads, schedules or publishes SEX DIARY
  videos is in `SKILL.md`, the README, the delivery reference and every adapter. The automated
  publishing steps were removed.
- **Character sheet bundled.** The approved headphone-free sheet is now in `assets/character_reference/`.
  The character design bible is v1.1; the designs are unchanged.
- **Standalone scripts.** `scripts/` contains `hookscore.py` + `hooks.json` and `deadair.py` (copied
  from the companion skills, so this skill works alone), `run_consistency_test.ps1` and
  `make_manifest.py`.
- **Adapters and installers.**
  - Adapters for Claude Code, OpenAI Codex, OpenCode, Gemini CLI, Cursor and GitHub Copilot.
  - `installers/` handles install, update, verify, uninstall and list, in PowerShell and POSIX sh.
    Installs are checked against the SHA-256 manifest, with backups and no silent overwrites.
- **Tests and reports.** `tests/test_skill.py` (stdlib only), `SHA256_MANIFEST.txt`,
  `COMPATIBILITY_MATRIX.md` and `UNIVERSAL_SKILL_TEST_REPORT.md`.

## 2.0.0 — 2026-12-16

- Added the SEX DIARY character system:
  - the bible;
  - 7 core and 7 supporting characters;
  - 10 expressions and 16 poses;
  - the canvas rig and the three.js 2D-in-3D actor;
  - the Lemo-Opuscar consistency test.
- Added the mandatory 10-step character workflow.

## 1.x

- Long-form planning skill (15–17 min, 16:9, 1920x1080) in the customised youtube-agent-skill library.
