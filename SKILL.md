---
name: yt-longform
description: Plan and produce long-form YouTube documentaries asset-first, using free licence-checked assets, a fast complete first-pass preview, cinematic visual direction, Lemo-Opuscar, 3D environments, 2D character animation, editing, original narration, captions, sound design, SEO packaging, and quality verification. Use when creating or rebuilding a long-form documentary.
license: MIT
compatibility: Planning needs only file access. Asset download needs internet access; previews need FFmpeg 7+. Final rendering needs a separately installed Lemo-Opuscar library (Node.js 20+, headless Chromium). Scripts and tests need Python 3.9+.
metadata:
  version: "3.2.0"
  series: "SEX DIARY"
---

# yt-longform

This skill turns one topic into a **15:00–17:00, 16:9, 1920x1080** documentary.

- **Planning:** the hook, sections, narration written for the user's selected narrator voice, scene-by-scene
  visuals, characters, sound and a measured runtime.
- **Production:** when the user asks for it and the tools exist, it builds the film **asset-first**:
  free, licence-checked existing assets first, a complete fast first-pass preview of the whole film
  next, then polish through **Lemo-Opuscar** (3D sets, 2D characters, editing, captions, sound).
  Custom 3D is built only where no existing asset can carry a beat.
- **Model-agnostic:** it works with any model and any Agent Skills client.

## How to use this skill (read first)

1. **Check your capabilities.** Inspect the tools you actually have and map them with
   [`references/TOOL_CAPABILITIES.md`](references/TOOL_CAPABILITIES.md). Never assume a shell,
   renderer, GPU, MCP connector, API or web access. When a capability is missing, use its fallback and
   say so.
2. **Read references before you use them.** Each step below names its reference file. Open it before
   doing that step. Files are relative to this skill's folder.
3. **Never fake results.** Never claim audio, a render, a test, an upload or a measurement happened unless
   you performed and verified it.
4. **Never publish.** The agent never uploads, schedules or publishes SEX DIARY videos (see
   "Publishing" below).
5. **Never replace the narrator.** Only the owner's original narration recording, or the narrator source
   the owner explicitly selected, is used. The agent never generates, clones, substitutes or alters
   narration. The real recording is the master clock for all timing
   ([`references/VO_FIRST_TIMELINE.md`](references/VO_FIRST_TIMELINE.md)).

| file | read it when |
| --- | --- |
| [`references/DOCUMENTARY_DIRECTING.md`](references/DOCUMENTARY_DIRECTING.md) | structuring sections, writing scene blocks, the hand-back format, directing shots |
| [`references/RUNTIME_AND_VOICE.md`](references/RUNTIME_AND_VOICE.md) | measuring pace, the runtime maths, narrator-voice writing rules |
| [`references/CHARACTER_DESIGN_BIBLE.md`](references/CHARACTER_DESIGN_BIBLE.md) | any film that uses the SEX DIARY cast (mandatory) |
| [`character_system/README.md`](character_system/README.md) | character sheets, expressions, poses, costumes, colours, animation, the rig |
| [`references/LEMO_OPUSCAR_WORKFLOW.md`](references/LEMO_OPUSCAR_WORKFLOW.md) | rendering the film in code |
| [`references/SOUND_DESIGN.md`](references/SOUND_DESIGN.md) | the `Sound:` fields and the mix |
| [`references/QUALITY_CONTROL.md`](references/QUALITY_CONTROL.md) | verifying the plan, the characters and the render |
| [`references/DELIVERY_AND_PUBLISHING.md`](references/DELIVERY_AND_PUBLISHING.md) | delivery specs and the no-publishing rule |
| [`references/BEAT_STORYTELLING.md`](references/BEAT_STORYTELLING.md) | (3.1) building the story in beats, the arc toolkit, beat-level regeneration |
| [`references/VO_FIRST_TIMELINE.md`](references/VO_FIRST_TIMELINE.md) | (3.1) narration analysis, alignment confidence, the master timeline, caption and sound sync |
| [`references/VISUAL_ANCHOR_SYSTEM.md`](references/VISUAL_ANCHOR_SYSTEM.md) | (3.1) the visual style definition, anchor hierarchy, approval and visual QC |
| [`references/VOX_TECHNIQUE_ADOPTION_ANALYSIS.md`](references/VOX_TECHNIQUE_ADOPTION_ANALYSIS.md) | why these three techniques were adopted and what was rejected |
| [`references/ASSET_FIRST_PRODUCTION.md`](references/ASSET_FIRST_PRODUCTION.md) | (3.2) episode folders, finding and licensing free assets, optimisation, the 50X first-pass preview, when custom 3D is allowed |

The project data formats are in `schemas/`. The scripts that check and build them are
`scripts/new_episode.py` (3.2), `scripts/init_project.py`, `scripts/analyze_narration.py`, `scripts/build_timeline.py`,
`scripts/asset_fetch.py`, `scripts/asset_license.py`, `scripts/asset_optimize.py`, `scripts/build_preview.py` (3.2),
`scripts/anchors.py`, `scripts/beat_regen.py` and `scripts/validate_project.py`. Worked examples are in
`examples/production_project_example/` and `examples/asset_first_example/`.

## Channel defaults (always on)

If the user keeps a `YOUTUBE_CHANNEL_DEFAULTS.md`, read it. Otherwise these values apply; they are the same:

| setting | value |
| --- | --- |
| content_format | long-form |
| aspect_ratio / resolution / orientation | 16:9 / 1920x1080 / landscape |
| target_runtime | 15–17 minutes (plan for about 16:00) |
| minimum_runtime / maximum_runtime | 15:00 / 17:00 |
| shorts_enabled_by_default | false |
| voice_source | the user's selected narrator voice (profile: `voice.md`) |
| final_master_resolution | 1920x1080, always |
| review_preview_resolution | 1280x720, review previews only |

Only an explicit instruction in the current request changes one of these. Never default to vertical
9:16, never plan vertical reframing, and never suggest Shorts unasked.

## Before you plan

1. **Brief, then voice.** Read the brief first: the topic, the user's instructions, and the active
   channel or project's own guidelines, if any. Then read the narrator voice profile `voice.md`
   (where to find it: `references/TOOL_CAPABILITIES.md`). It names the voice identity the user selected, its reference file, its measured
   delivery (pace, pauses, phrase length, pitch) and the voice-matched writing rules. Write every
   narrator line to sit naturally in that voice. If the file does not exist, ask the user for their
   narrator reference audio and build the profile from measurements only.
   Write in this priority order - the voice profile never overrides the content brief:
   1. the user's current topic and instructions;
   2. the active channel or project identity and its content guidelines, where one exists;
   3. the required storytelling style and target audience;
   4. the selected narrator voice identity and the delivery characteristics in `voice.md` that suit
      that content;
   5. runtime and production requirements.
   The profile is a **reusable voice reference** for any channel or project, not a content model. Its
   calibration transcript is measurement data only: never reuse its subject as a topic, never copy
   its news-report structure or style unless the user asks for news content, and never assume a
   script belongs to any particular series. Audience, tone, banned words and claims come from the
   project's own brief or guidelines, not from the voice profile.
2. **Measured pace.** Look in `voice.md` for `## My measured pace`. Plan duration with **pace_wpm**,
   the runtime pace (currently 139.15 WPM, an English baseline measured over the active audio span),
   never with articulation_wpm. Do not apply an English pace to another language: that language
   needs its own calibration first. If it is missing or marked not established, say so before writing narration (see `references/RUNTIME_AND_VOICE.md`). Never assume a words-per-minute figure, never borrow a "typical" one, and
   never force a script to a runtime with an unverified pace. Treat the pace as a baseline from one
   sample: scenes may be delivered slower or faster, and the final runtime comes from the actual
   narration audio.
3. **Facts.** Never invent a number, a result, a quote, a date or a source. Anything factual in the
   script needs a source the user supplied or one you can name and link. If a figure would help and
   you do not have one, mark it `[NEEDS SOURCE: what exactly]` or write the line without it.
4. **Depth check.** Before writing a single line, list the sections the topic honestly supports and
   the one distinct idea each carries. Estimate the honest runtime. Then apply "When the topic is too
   thin or too big" in `references/DOCUMENTARY_DIRECTING.md`. Do this out loud, in the first block you hand back.

## The narration workflow

Script writing, narration audio generation
and video generation stay separate steps; this skill does steps 1-3 and 5-8 as text and
instructions, and never generates audio or video itself.

1. **Develop the long-form script** - this plan, with hooks and narration from the `yt-script` companion skill (or this skill's hook method).
2. **Separate narrator narration from character dialogue** - `NARRATOR:` and `CHARACTER (<name>):`
   on every line; the scene block keeps them in separate fields.
3. **Prepare the narration text** for the selected Cartesia voice identity: narrator lines only, in
   scene order, one block per scene, ready to paste, after the Voice Readability Pass. No labels,
   stage directions or `[PAUSE]` marks inside the spoken text: split the block where a deliberate
   silence is planned and add the silence in the edit (or with the provider's pause markup once that
   setting is supplied - it is pending in `voice.md`).
4. **Generate the narration audio** - a separate step, done by the user or a tool the user explicitly
   authorises for it - with the same authorised Cartesia voice identity and its original settings
   from `voice.md`. Never with another voice. Any setting still marked pending is asked for, never
   guessed.
5. **Analyse the final rendered audio** - each file's total duration, active span, detected speech,
   loudness, peaks, clipping and pauses - and compare with the reference measurements in `voice.md`
   (`scripts/analyze_narration.py`; it never modifies the file).
6. **Generate timestamps from the actual audio** - word or line timings from a transcript of that
   audio, or from timings the provider exports. Never from the script or the pace. Record the method
   and confidence (`references/VO_FIRST_TIMELINE.md`).
7. **Synchronise** scene start/end times, captions, narration and visual actions to those
   timestamps, and add the planned non-narration time. That is the real runtime. If it falls outside
   15:00-17:00, say which scenes to tighten or which planned, meaningful material to restore - never
   pad. `python3 scripts/deadair.py narration.srt --json` finds dead air in the audio's transcript;
   it measures speech only, so visual-only sequences are added from the plan.
8. **Prepare the final video-generation instructions** - this plan re-issued with the real timings
   from step 7, for the agent or the user's video tool to build from. Building or rendering the video is a
   separate step.

## Characters — mandatory for SEX DIARY films

Every character in a SEX DIARY film comes from this skill's character library:

- the **design bible**: `references/CHARACTER_DESIGN_BIBLE.md`;
- the **character sheets**: `character_system/core_characters/` and `character_system/supporting_characters/`;
- the **rig**: `character_system/rig/` (`cast.js`, `chibi_rig.js` and `three_actor.js`);
- the **approved sheet**: `assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png`.

**The cast:**

- **Core:** Narrator (Host), Vātsyāyana (Scholar), Royal Patron (King), Chief Queen, Courtesan (Ganika),
  Householder (Grihastha), Student (Disciple).
- **Supporting:** Scholar (Pandit), Physician (Vaidya), Astrologer (Jyotishi), Friend (Sakha),
  Female friend (Sakhi), Husband (Pati), Wife (Patni).

They are reusable educational characters, not documented individuals.

**Fixed rules:**

- The **Narrator never wears headphones, a headset or a head microphone.**
- The Astrologer has small ear studs, never ear-discs.
- The style panel's wide-brimmed hat is never used.
- Every character is an adult and fully clothed.
- Vātsyāyana is always labelled ARTISTIC RECONSTRUCTION — NOT A PORTRAIT.

**Ten steps, in order (none is optional):**

1. **Read the bible** before planning any visual.
2. **Select characters from the narration.** Use the bible's topic map, and only roles the narration
   refers to.
3. **Build a scene cast** per shot (format: `examples/character_scene_examples/scene_cast_example.json`).
   Add a `Characters:` line to each scene block. At most 4 named characters per shot, and at most 3
   speaking per section.
4. **Preserve identity.** Every figure is drawn by the rig from `cast.js`: no redesigns, recolours,
   substitute drawings or AI-generated variants.
5. **Choose expressions and actions from the dialogue.** Switch on the motivating word from the real
   alignment and hold each for at least 0.6 s. One focal performer per beat, and never identical
   movement.
6. **Integrate into 3D** with `ChibiActor` and `character_system/animation_rules/2D_IN_3D_INTEGRATION.md`:
   - 1.25 m scale, feet on the floor, contact and cast shadows;
   - key-light shading and scene tint;
   - occluders in every set;
   - camera within about ±35° elevation;
   - sprites hidden from the AO normal pass.
   No flat stickers. Use 2.5D layers only where billboards can't work.
7. **Use historically appropriate costumes.** The sheet sets the art style, not the evidence. Research
   the period of each scene, and adjust accessories only. Put the honesty tags on screen.
8. **Avoid unnecessary appearances.** Intimacy is symbolic only, and the Courtesan is shown with dignity.
9. **Render and inspect consistency** (`references/QUALITY_CONTROL.md`, section B).
10. **Fix defects before the final render,** in the cast data, rig or shot data, never in post.

## Production pipeline (when asked to make the film)

**Asset-first is the default** (3.2). Build each beat from existing, licence-checked assets: photographs,
paintings, archival scans, maps, video, HDRIs, textures and models. Add the SEX DIARY characters on top. Build
custom 3D environments only where a beat's `custom_3d_justification` says no existing asset can carry it.
The old custom-environment-first approach is now an explicit opt-out (`production.mode: custom_environment`).

**FAST_FIRST_OUTPUT_MODE = 50X:** before any final polish, render a complete first-pass preview of the whole
film from the real narration and the chosen assets (`scripts/build_preview.py`). Every beat is on screen, and
missing pictures show as labelled cards. The owner reviews the whole film early; polish comes after.

The film is made in 13 phases. They extend the narration workflow and the Lemo-Opuscar steps; they are not a
second workflow. Start an episode with `python3 scripts/new_episode.py`, which creates its own folder with every
layer switched on. A 3.1 project (no asset layers) or a 3.0 project (no `project.json`) is produced as before.

| phase | what happens | read | gate |
| --- | --- | --- | --- |
| 1. Intake | episode folder (`new_episode.py`); inspect the script, original narration, music and constraints; hash protected files | `ASSET_FIRST_PRODUCTION.md`, `QUALITY_CONTROL.md` D | |
| 2. Narrative architecture | sections, then semantic beats with purpose, continuity and a `visual_source` each | `DOCUMENTARY_DIRECTING.md`, `BEAT_STORYTELLING.md` | plan |
| 3. Original audio analysis | measure the untouched narration | `VO_FIRST_TIMELINE.md` | |
| 4. Beat alignment | align the words to the audio; build the master timeline | `VO_FIRST_TIMELINE.md` | timeline |
| 5. Visual direction | the film's style definition, which guides asset choice | `VISUAL_ANCHOR_SYSTEM.md` | |
| 6. Asset acquisition | search free sources, check every licence, download, record credits, optimise | `ASSET_FIRST_PRODUCTION.md` | |
| 7. Fast first output (50X) | render the complete first-pass preview; the owner reviews the whole film | `ASSET_FIRST_PRODUCTION.md` | |
| 8. Anchor validation | anchors from the approved look; owner approval; freeze | `VISUAL_ANCHOR_SYSTEM.md`, `CHARACTER_DESIGN_BIBLE.md` | |
| 9. Scene production and polish | characters (above), justified custom 3D only, shot data from the timeline, stills and checks | `LEMO_OPUSCAR_WORKFLOW.md` | |
| 10. Sound design | narration-led mix, music, ambience and effects on the timeline | `SOUND_DESIGN.md` | |
| 11. Captions and assembly | captions from the alignment; full render; mux | `VO_FIRST_TIMELINE.md`, `LEMO_OPUSCAR_WORKFLOW.md` | render (before the full render) |
| 12. Quality control | technical, audiovisual, narrative, visual and licence checks | `QUALITY_CONTROL.md` | |
| 13. Delivery | the final master, the asset credits and supporting files; the owner publishes | `DELIVERY_AND_PUBLISHING.md` | |

Run `python3 scripts/validate_project.py <project> --gate <plan|timeline|render>` at each gate. A FAIL is fixed
at the stage that caused it, never in the final assembly.

Installing this skill does **not** install Lemo-Opuscar. If its library, Node.js, headless Chromium or
FFmpeg is missing, deliver the plan and shot data, name exactly what is missing, and do not claim a render.

## Publishing (owner rule — overrides everything else)

**The agent never uploads, schedules or publishes SEX DIARY videos.** The user does all YouTube
publishing manually. Never call any YouTube upload, scheduling, thumbnail, metadata or playlist action,
through any tool, connector or API.

The agent's work ends with verified files and the SEO package as text. Delivery specs are in
`references/DELIVERY_AND_PUBLISHING.md`.

## Companion skills (optional)

If the user's YouTube skill library is installed, these companion skills cover neighbouring jobs:

| skill | job |
| --- | --- |
| `yt-script` | hooks and the spoken-script method |
| `yt-edit` | edit decision list |
| `yt-package` | title and thumbnail |
| `yt-seo` | description and tags |
| `yt-chapters` | chapters |
| `yt-retention` | retention review after publishing |
| `yt-audit` | channel audit |

Without them, this skill still works: `scripts/hookscore.py` scores hooks and `scripts/deadair.py`
finds dead air. Never add a Shorts or vertical step to long-form work unless the user asks.

## The gate

A plan publishes nothing and renders nothing. Rendering happens only when the user asks and the tools
exist, and publishing is always the user's own job. Every planning output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
