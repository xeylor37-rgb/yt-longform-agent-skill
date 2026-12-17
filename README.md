# yt-longform — universal Agent Skill

`yt-longform` plans and produces **15–17 minute, 16:9, 1920x1080 documentaries**:

- the hook, sections and narration written for the user's narrator voice;
- scene-by-scene visual direction and the runtime maths;
- the **SEX DIARY 2D character system** (14 characters, 10 expressions, 16 poses, a canvas rig and a 2D-in-3D actor);
- **asset-first production (3.2):** free, licence-checked assets from Wikimedia Commons, Openverse and Poly Haven; a complete 50X first-pass preview of the whole film before polish; custom 3D only where no asset can carry a beat;
- cinematic production with **Lemo-Opuscar** (3D sets, editing, captions, sound design);
- the SEO package as text, and quality verification.

**3.1 adds three production layers.** Each is optional per project and off for existing 3.0 projects:

- **Visual anchor system:** approve the film's look once (a style definition, and primary, environment, character and scene anchors), freeze it, and check every scene against it.
- **Beat-based storytelling:** the beat is the smallest traceable unit (narration, meaning, visual, motion, sound, transition), and one beat can be rebuilt without touching the others.
- **VO-first timeline:** the owner's original narration recording is the master clock. It is measured, aligned with a stated confidence, and placed untouched; the picture and captions are timed to it.

**3.2 makes production asset-first** (`references/ASSET_FIRST_PRODUCTION.md`):

- **Episode folders:** `scripts/new_episode.py` creates each episode's project folder.
- **Assets:** `scripts/asset_fetch.py` finds and downloads free assets. It refuses NonCommercial, NoDerivatives and unknown licences, and records every source and credit.
- **Production copies:** `scripts/asset_optimize.py` makes them; the raw downloads are never touched.
- **Preview:** `scripts/build_preview.py` renders the complete film as a first-pass preview at 50X (measured 61.7x real time for a 16-minute film), from the original narration.

The 3.1 ideas were adapted from [vox-explainer-skill](https://github.com/CK42BB/vox-explainer-skill) (MIT). No text or code was copied, and its text-to-speech and paid-API pipeline was not adopted. See `references/VOX_TECHNIQUE_ADOPTION_ANALYSIS.md`.

It is a standard [Agent Skill](https://agentskills.io/specification): one folder with `SKILL.md`. It is **model-agnostic** and works with any model in any agent that supports Agent Skills.

**Publishing rule:** the agent never uploads, schedules or publishes SEX DIARY videos. The owner publishes manually.

## Contents

| path | what |
| --- | --- |
| `SKILL.md` | the skill: universal workflow, mandatory character steps, capability rules |
| `references/` | directing, runtime and voice, character bible, Lemo-Opuscar, sound, QC, delivery, tool capability map; 3.1: visual anchors, beats, VO-first timeline, technique analysis; 3.2: asset-first production |
| `schemas/` | JSON Schemas for the project data: project, visual style, anchors, beat, beat manifest, audio analysis, alignment, timeline; 3.2: asset manifest |
| `character_system/` | character sheets, expressions, poses, costumes, colours, animation rules, `rig/` (JavaScript) |
| `assets/character_reference/` | the approved headphone-free character sheet |
| `examples/character_scene_examples/` | Lemo-Opuscar consistency test, expected stills, scene-cast template |
| `examples/production_project_example/` | a complete 3.1 project's data (synthetic timings, no media) |
| `examples/asset_first_example/` | a 3.2 asset manifest and beat visual sources (no media), with the command walk-through |
| `scripts/` | `hookscore.py`, `deadair.py`, `run_consistency_test.ps1`, `make_manifest.py`; 3.1: `validate_project.py`, `analyze_narration.py`, `build_timeline.py`, `init_project.py`, `anchors.py`, `beat_regen.py`, `ytl_project.py`; 3.2: `new_episode.py`, `asset_fetch.py`, `asset_license.py`, `asset_optimize.py`, `build_preview.py` |
| `adapters/` | per-agent install, discovery and invocation notes (Claude Code, Codex, OpenCode, Gemini CLI, Cursor, GitHub Copilot) |
| `installers/` | `install-universal.ps1` / `.sh`, `verify-installation.ps1`, `uninstall-universal.ps1` |
| `tests/test_skill.py` | spec, link, character, policy, secret and manifest checks (runs `tests/test_v31.py` and `tests/test_v32.py` too) |
| `tests/test_v31.py` | unit and integration tests for the 3.1 layers and backward compatibility |
| `tests/test_v32.py` | unit and integration tests for the 3.2 asset-first layers; live download tests with `YTL_NETWORK_TESTS=1` |
| `COMPATIBILITY_MATRIX.md`, `UNIVERSAL_SKILL_TEST_REPORT.md`, `SHA256_MANIFEST.txt` | verification records |

## Install

Run this from the package folder. It installs only into agents it detects, and checks each copy against `SHA256_MANIFEST.txt`.

```powershell
powershell -ExecutionPolicy Bypass -File installers\install-universal.ps1             # detected agents
powershell -ExecutionPolicy Bypass -File installers\install-universal.ps1 -Mode list  # what would be used
powershell -ExecutionPolicy Bypass -File installers\install-universal.ps1 -Agents codex,gemini-cli
powershell -ExecutionPolicy Bypass -File installers\verify-installation.ps1
```

On macOS, Linux or Git Bash, use `sh installers/install-universal.sh [install|update|verify|uninstall|list] [agents…]` instead.

The installed folder is always named `yt-longform`, matching the skill name. If you cloned the repository under another name, use the installer rather than pointing an agent at the clone.

## Requirements

- **Planning:** an agent with file access.
- **Rendering:** a separate [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) install (Node.js ≥ 20, headless Chromium), plus FFmpeg. See `references/LEMO_OPUSCAR_WORKFLOW.md`.
- **Tests and scripts:** Python 3.9+ (standard library only). Audio analysis, asset optimisation and the preview need FFmpeg (7+ for the preview).
- **Asset download:** internet access. Wikimedia Commons, Openverse and Poly Haven need no account or key.
- **Not required:** a GPU, an MCP connector or an API key.

## Test

```powershell
python tests/test_skill.py            # static checks + 3.1 unit/integration tests
python tests/test_v31.py -v           # 3.1 tests on their own
python tests/test_v32.py -v           # 3.2 tests on their own (set YTL_NETWORK_TESTS=1 to include live downloads)
python tests/test_skill.py --render   # also renders the character consistency stills (needs Lemo-Opuscar)
```

## Licence

MIT for the text and code; see `LICENSE`. The 3.1 techniques credit vox-explainer-skill (MIT, © 2026 Kingsley); no part of it is included. The character sheet and expected-output stills are the owner's designs and are not MIT-licensed. Lemo-Opuscar is not included.
