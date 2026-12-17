# Lemo-Opuscar: the film-production stage

This is part of the `yt-longform` Agent Skill, written in our own words. It does **not** copy or redistribute Lemo-Opuscar's source code or documentation. Its docs and prompts are CC BY-NC 4.0; its code is MIT.

Lemo-Opuscar renders the film designed by the plan. It is a separate project, and **installing this skill does not install it.**

## What it is

- **Project:** [github.com/lemomo-ai/lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar), by LemoLab. It is a film toolkit, and also ships as an agent plugin and skill.
- **How it renders:** every frame is drawn by code, as three.js 3D scenes or canvas 2D in headless Chromium. Each frame is rendered deterministically by time `t` and encoded to MP4.
- **What it includes:** about 70 visual styles, a post-processing stack (depth of field, ambient occlusion, bloom, vignette, grade), procedural sound effects, and a loudness-normalising mux.
- **What it does not do:** it does not fetch stock footage or images. Every licensed asset (textures, HDRIs, models, archival scans) is fetched separately, licence-checked and logged.

## Install (outside this skill)

Follow the project's own README. The verified state on the reference machine (2026-12-16):

| item | verified value |
| --- | --- |
| library | clone of `lemomo-ai/lemo-opuscar`, `package.json` v2.0.0, commit `439b98a` |
| Node.js | v24.22.2; the project requires `>=20` |
| npm dependencies | `three@^0.170.0`, `playwright-core@^1.63.0` (headless Chromium, installed by the project's setup) |
| Python | a `.venv` inside the library, used by `core/render/sheet.py` and the audio tools |
| FFmpeg | 9.0.1 on PATH, used by encoding, `mux.sh` and verification |
| GPU | optional. WebGL runs in headless Chromium; the reference machine used an RTX 3050 4 GB |

The library's setup script is `sh plugin/skills/lemo-opuscar/scripts/setup.sh deps`. It installs the npm packages, the headless browser and the `.venv`.

Some agents can also install Lemo-Opuscar as a plugin. That is optional: this skill only needs the library folder and its tools. Each adapter in `adapters/` says how its agent runs shell commands.

**When it is missing:** say so plainly, finish the plan, the scene blocks and the shot data as text, and stop before rendering. Never claim a film, still or test was rendered when it was not.

## Commands (run from the library root; `$LEMO` is its path)

| step | command |
| --- | --- |
| stills | `node core/render/still.mjs <film> 12.5 40 300 --out <dir>` |
| contact sheet | `<venv-python> core/render/sheet.py out.jpg a.jpg b.jpg … --cols 4` |
| full render | `node core/render/video.mjs <film> --fps 30 --workers 2 --out <film>/out/video.mp4` |
| sound events | `node core/render/events.mjs <film>` (exports `window.EV`) |
| final mux | `sh core/render/mux.sh video.mp4 mix.wav final.mp4 30 2`, a two-pass loudnorm to about −14 LUFS with true peak ≤ −1 dBTP |

`<venv-python>` is `.venv/Scripts/python.exe` on Windows and `.venv/bin/python` elsewhere.

## The film-folder contract

- **One folder per film.** It holds `index.html` and every asset; Lemo-Opuscar refuses `..` paths.
- **What the page exposes:**
  - `window.DUR`, the film length in seconds;
  - a deterministic `window.render(t)`;
  - `window.READY = true` once loaded;
  - optionally `window.EV`, the sound events.
- **Serving:** the film folder is served at `/@film/`, and the library at `/core/…` and `/node_modules/…`. Pages therefore need an importmap: `{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}`.
- **The rig:** copy this skill's `character_system/rig/*.js` into the film folder (for example `<film>/src/rig/`). Never edit those copies; change the skill's rig, then copy it again.
- **Suggested layout:**
  - `index.html`;
  - `src/` for `main.js`, `film.js`, `sets/`, `shots.js`, `overlay.js`, `events.js` and `rig/`;
  - `assets/` for licensed textures, HDRIs, scans and fonts;
  - `tools/` for the mix, verification and sync scripts;
  - `out/`, never committed.
- **3.1 project data in the same folder:**
  - `project.json`;
  - `visual/`: the style definition, `anchors.json` and the anchor stills;
  - `audio/`: `audio_analysis.json` and `alignment.json`, never the narration file itself unless the owner put it there;
  - `production/`: `beat_manifest.json`, `timeline.json` and `regeneration_log.jsonl`;
  - `captions/`.

  The page can load `production/timeline.json` to get each shot's frame range, so times are never retyped. Anchor frames are ordinary stills (`still.mjs`) of test shots.

## The hybrid 3D-world / 2D-character method

1. **Sets are 3D, built in code.**
   - Use CC0 PBR textures, HDRIs and glTF props, procedural architecture (columns, arches, jali screens, shikhara spires, chhatris), instanced cities, light shafts, dust and lamp flames.
   - Each set returns `env(timeOfDay)` (sun, sky, fog, exposure, grade) and `update(t, shot)`.
2. **Characters are 2D, drawn in code, from the SEX DIARY character system.**
   - The 14-character cast is in `character_system/rig/cast.js`, drawn by `chibi_rig.js` and placed in 3D by `three_actor.js`.
   - Follow `CHARACTER_DESIGN_BIBLE.md` and `character_system/animation_rules/2D_IN_3D_INTEGRATION.md`.
3. **Shots are data,** anchored to narration words. See `DOCUMENTARY_DIRECTING.md`.
4. **The honesty layer is always on screen.** Never present a generated figure as a real person's portrait.
5. **Captions are burned in** from the verified SRT.

## Styles relevant to this channel (for technique, never copied)

| style | what to learn from it |
| --- | --- |
| Archive Light Table | documents and evidence under light |
| Gilded Illumination | manuscript ornament and gold |
| Dark Documentary | grade and pacing for serious history |
| Paper Pop-up Book and Comic History | 2D figures in depth |
| Ink Wash and Engraving | painterly or period looks |

## Assets and licences

| source | notes |
| --- | --- |
| Poly Haven | CC0 textures, HDRIs and models, through its public API (`scripts/asset_fetch.py --provider polyhaven`) |
| Wikimedia Commons | CC0, public domain and CC BY with credit; CC BY-SA only with the owner's opt-in (`ASSET_FIRST_PRODUCTION.md` section 4) |
| Openverse | openly licensed images and audio, same licence policy (`scripts/asset_fetch.py --provider openverse`) |
| The Met | Open Access CC0, reached through Commons (its collection API returned HTTP 410 in December 2026) |
| Pexels / Pixabay | need the user's own API keys; never assume they are configured |

- Inspect every image before use.
- Log every asset: in 3.2 projects `<episode>/assets/asset_manifest.json` and `<episode>/assets/ATTRIBUTION.md` do this automatically;
  in older projects use `asset_licensing_log.csv` (source, URL, licence, author, use).
- **3.2 default:** scenes are built asset-first. Asset plates, HDRIs and textures dress the set, and a
  custom-modelled environment is built only for a beat whose `custom_3d_justification` says no asset can carry it.
  The whole film is previewed with `scripts/build_preview.py` before scene polish starts.

## Limits to plan around

- The look is stylised-real, not photoreal.
- Keep render workers at about 2 on a 4 GB GPU.
- With depth of field and AO, a 1080p frame takes about 0.1–0.15 s, so a 15-minute film is about 45–60 minutes of rendering.
- Code-drawn characters support simple, readable acting. Stage meaningful, simple actions.
- This workflow uses no automatic stock footage and no AI image generation. Add either only as a separate, licensed and disclosed step.

## Reference implementation

SEX DIARY Video 1 (cinematic rebuild, December 2026) was the first film made this way. It is a private project and is not included in this package.

Its character code predates this character system; new films use the chibi rig.
