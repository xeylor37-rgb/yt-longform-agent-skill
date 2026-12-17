# Vox technique adoption analysis (yt-longform 3.1.0)

Part of the `yt-longform` Agent Skill. It records which production techniques from the reference skill were adopted, how they were adapted, and what was rejected.

**Reference:** [github.com/CK42BB/vox-explainer-skill](https://github.com/CK42BB/vox-explainer-skill)

- Commit `7003225dc3ed1dee9e2ef8b91b05b82c04691aa9`, read on 2026-12-17.
- MIT licence, © 2026 Kingsley.
- **Files read:** its `README.md`, `SKILL.md` and `LICENSE`, and the three files in its own references folder: `vox-style-guide.md`, `atlas-cloud-api.md` and `ffmpeg-assembly.md`. The repository holds nothing else.

**What this skill takes from it:** ideas only. No text, prompt, code or style suffix is copied. `yt-longform` stays the authoritative framework, and the reference is a technical source, not a replacement.

## The reference pipeline in one paragraph

The reference turns one topic into a 1–3 minute explainer in six stages: script (beats in `script.json`), then TTS voiceover per beat, then image keyframes, then image-to-video clips, then generated music, then FFmpeg assembly.

- **Timing:** narration is generated before any picture, and each beat's measured audio duration becomes the timing for that beat's clip.
- **Consistency:** one approved "style anchor" keyframe is fed as a reference image to every later keyframe.
- **Dependencies:** every generator is a paid API behind one cloud provider.

## Technique 1 — Visual anchor

| question | answer |
| --- | --- |
| How the reference does it | A `style_seed` string and one accent colour are set in `script.json`. Beat 1's keyframe is generated as the anchor and regenerated until it looks right. Every other keyframe is made by an image-edit model with the anchor (and optionally the previous frame) as reference images, plus a fixed style suffix in every prompt. |
| Problem it solves | Style drift between independently generated images: palette, texture, framing and border treatment wander from frame to frame. |
| Useful for yt-longform | (1) **Approve the look once, before mass production.** (2) A written, structured style definition that every scene is checked against. (3) Regenerate a failed asset at its source stage, never hide it in assembly. (4) Log every prompt and regeneration, so single items can be redone. |
| Incompatible | The image-generation dependency (yt-longform renders in code with Lemo-Opuscar and uses no AI image generation by default). The collage look itself (yt-longform is cinematic 3D sets with 2D characters, and the reference explicitly rejects 3D). A single anchor image forced onto every frame (a 15-minute history film crosses several places and periods). Rendering text inside generated images. |
| How it works here | A project `visual/visual_style.json` plus `visual_style_guide.md` (the design definition), and `visual/anchors.json` with a **hierarchy**: one primary anchor, then environment, character and scene anchors. Each child narrows its parent and never contradicts it. Anchors are code-rendered stills (Lemo-Opuscar `still.mjs`) or other approved frames. The anchor state goes draft → proposed → approved → frozen; approval needs a recorded owner decision. Freezing stores the style file's hash, so later drift is detected. |
| Rules that stay authoritative | `CHARACTER_DESIGN_BIBLE.md` and the rig (no character is redesigned by an anchor; character anchors must point at the approved headphone-free sheet), the honesty overlays, the period-costume research rule, 1920x1080 16:9 framing and safe areas, and the rule that the thumbnail design is not the film's visual style. |

## Technique 2 — Beat-based storytelling

| question | answer |
| --- | --- |
| How the reference does it | A beat is one narration paragraph (1–3 sentences, 8–14 s) plus one visual plus a motion note. One idea per beat. A fixed five-part arc: cold open, turn to context, escalating explanation, complication, resolution that reframes the hook. Beat counts are budgeted from the film length. |
| Problem it solves | Picture and words drifting apart: visuals that decorate rather than explain, and scripts with no single throughline. |
| Useful for yt-longform | The beat as the **smallest traceable unit** joining narration, meaning, visual, motion, sound and transition. "One primary idea per beat". The arc roles as a vocabulary (cold open, context turn, escalation, complication, resolution, reframe). No throat-clearing openings. |
| Incompatible | The fixed 8–14 s beat length and beat budgets (built for 1–3 minute explainers at a generic 150 wpm; yt-longform uses the narrator's measured pace and long-form sections). The arc as a mandatory formula. TTS-oriented writing advice (numbers spelled for a voice model). |
| How it works here | `schemas/beat.schema.json` defines a beat. Beats live in `production/beat_manifest.json` inside the existing sections of `DOCUMENTARY_DIRECTING.md`, with an optional `arc_role`. **Beat length adapts** to the real narration, conceptual load, pauses and transitions: no fixed duration, and a coherent explanation is never split just to meet one. Each beat records why it exists, what the viewer learns, its link to the previous beat and the question it opens. |
| Rules that stay authoritative | The section structure and runtime budget in `DOCUMENTARY_DIRECTING.md`, the no-padding rule, sources for every claim (`[NEEDS SOURCE]`), the voice-profile writing priority in `SKILL.md`, and the scene block. Beats refine scenes; they do not replace them. |

## Technique 3 — VO-first timeline

| question | answer |
| --- | --- |
| How the reference does it | Each beat's voiceover is generated by TTS first, then measured with `ffprobe`. Those durations are the "master clock": each clip is trimmed or frame-held to `duration + 0.5 s`, the per-beat audio files are concatenated with 0.5 s of inserted silence, and subtitles are timed by sharing each beat's window across text chunks in proportion to their character count. |
| Problem it solves | Narration squeezed or stretched to fit a picture cut made first. |
| Useful for yt-longform | The **principle**: the narration is the master clock and the picture conforms to it. The QC step comparing picture and audio duration. Fixing a long beat at its source. Resumability because all state is in project files. |
| Incompatible | **Generating narration with TTS** (forbidden here: the narration is the owner's original recording or the narrator source the owner explicitly selected). **Inserting silence between beats**, which changes the narration's real timeline. **Proportional subtitle timing**, which is estimated, not measured. Music ducking at −12 to −15 dB (`SOUND_DESIGN.md` sets about −9 dB with side-chain). |
| How it works here | `scripts/analyze_narration.py` measures the original file without touching it (hash before and after; codec, duration, rate, channels, loudness, peak, silences). An alignment file records timings with an explicit **method and confidence**, from forced alignment down to a provisional script estimate. `scripts/build_timeline.py` builds `production/timeline.json` in integer milliseconds and whole frames from the real audio intervals. It places narration files untouched, cuts picture in natural pauses, and takes captions from the alignment, marking any interpolated split as such. A provisional alignment can plan but never pass the render gate. |
| Rules that stay authoritative | The narration workflow in `SKILL.md` (steps 4–8), "never time-stretch, regenerate or replace narration to fix sync; move the picture" (`SOUND_DESIGN.md`), the narration-sync check in `QUALITY_CONTROL.md`, and the loudness target. |

## Rejected outright

| reference element | why |
| --- | --- |
| Text-to-speech narration (any provider) | The original-narration policy: no generated, cloned or substitute narrator. |
| The cloud image, video and music generators, and their model IDs and API patterns | A provider dependency and a paid API. yt-longform renders in code and stays provider-independent. A user may add a generator only as a separate, licensed and disclosed step (see `LEMO_OPUSCAR_WORKFLOW.md`). |
| Paper-collage visual grammar, style suffix, accent-colour rule | A different visual identity. SEX DIARY is cinematic 3D with the 2D character system. |
| Fixed beat budgets and 8–14 s beats | Explainer-length assumptions. |
| 0.5 s silence padding between beats, proportional caption timing | They alter or estimate the timeline. |
| Paper-cutout characters | The 14-character system is fixed. |
| Burned-in tool attribution watermark | Not part of the channel's delivery rules. |
| Cost-quote step for paid generation | No paid generation is part of the workflow. |

## Result

Three additive, optional layers:

- the visual anchor;
- beats;
- the VO-first timeline.

Each has schemas, scripts and quality gates. A project without the new files is a 3.0 project and stays valid.

See:

- [`VISUAL_ANCHOR_SYSTEM.md`](VISUAL_ANCHOR_SYSTEM.md)
- [`BEAT_STORYTELLING.md`](BEAT_STORYTELLING.md)
- [`VO_FIRST_TIMELINE.md`](VO_FIRST_TIMELINE.md)
