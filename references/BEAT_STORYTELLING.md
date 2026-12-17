# Beat-based storytelling

Part of the `yt-longform` Agent Skill (3.1). Read it in production phase 2 (script and narrative architecture), and again when planning scenes. It is optional per project (`features.beats`) and refines the sections and scene blocks of `DOCUMENTARY_DIRECTING.md`; it does not replace them.

## What a beat is

**A beat is the smallest meaningful storytelling unit.** It carries one primary idea, and it joins:

> narration → meaning → visual → motion → sound → transition

- **Sections** still carry one idea each, and run 2:00–3:30 in the main content.
- **Beats** are the steps by which a section makes its idea land.
- **Scene blocks** (`DOCUMENTARY_DIRECTING.md`) describe the shots that show the beats. One scene may hold several beats, and a long beat may need more than one shot.

The schema is `schemas/beat.schema.json`. Beats live in `production/beat_manifest.json`, grouped by section and in film order.

| field | content |
| --- | --- |
| `id`, `section_id` | `B001`… and the section it belongs to |
| `kind` | `narration`, or `visual_only` for a planned non-narration moment (title, breath, insert) with `hold_ms` |
| `arc_role` | optional: `cold_open`, `context_turn`, `explanation`, `escalation`, `complication`, `resolution`, `reframe`, `bridge` |
| `narration_text` | the NARRATOR words exactly as recorded (character dialogue stays in the scene block's `Dialogue:` field) |
| `alignment_segments` | the alignment segments that carry those words in the original audio (see `VO_FIRST_TIMELINE.md`) |
| `purpose`, `key_information` | why the beat exists; the one thing the viewer must take from it |
| `visual_concept`, `focal_point` | what the frame shows and where the eye lands |
| `environment` | the set, which matches an environment anchor |
| `characters` | cast ids with pose, expression and cue (at most 4; rig poses and expressions only) |
| `camera`, `motion` | the camera direction and what moves |
| `sound` | ambience, music behaviour (`enter`, `continue`, `swell`, `change`, `duck_deeper`, `fade_out`, `silence`) and spot effects, each with a visible trigger |
| `captions` | `narration` (captions from the alignment) or `none`, plus any on-screen text |
| `transition` | type and duration into the next beat |
| `evidence` | each factual claim with its source, or `[NEEDS SOURCE: …]` |
| `honesty` | the on-screen honesty tag |
| `continuity` | why it exists, what the viewer learns, its link from the previous beat, the question it opens, and whether its visual adds information |

## Beat length adapts

**There is no fixed beat duration.** Explainer pipelines often use 8–14 second beats; a long-form documentary does not.

- **What sets a beat's length:**
  - the narration it carries;
  - the narrator's real delivery, from the alignment rather than an assumed pace;
  - how complex the idea is;
  - how much the picture must explain;
  - the historical context it needs;
  - natural pauses and story transitions.
- **Short beats** suit a hook, a reveal or a turn.
- **Long beats** suit a demonstration, a map, a document being read, or a reconstruction the viewer needs time to take in.
- **Never split a coherent explanation** to meet a duration, and never merge two ideas to save a cut.

**The visual cadence rule still holds.** The picture changes with information roughly every 5–10 seconds. Inside a long beat that change is camera movement, an insert or a character action, not a cut to a new idea.

## Narrative arc: a toolkit, not a formula

These roles describe what a beat does for the story. Use the ones the material supports:

1. **Cold open:** a meaningful story moment, a surprising documented detail, or a real question. Never "In this video we will explore…", "welcome back" or a channel intro.
2. **Context turn:** the zoom-out that tells the viewer what they need to know to follow.
3. **Explanation:** one throughline, step by step.
4. **Escalation:** each step shows more than the last.
5. **Complication:** the tension, contradiction or limit of the evidence.
6. **Resolution:** the hook's question answered.
7. **Reframe:** the ending returns to the opening with new meaning.

**These rules win over any arc:**

- historical accuracy;
- source-based claims, with uncertainty qualified ("scholars date it to roughly…", not a false precision);
- natural narration in the narrator's voice;
- the audience's comprehension;
- the episode's own identity and structure (`DOCUMENTARY_DIRECTING.md`).

A documentary that honestly has no complication does not invent one.

## Continuity: every beat earns its place

**Before a beat is accepted, answer its `continuity` fields:**

- **Why does this beat exist?** "Because the template has a slot" is not an answer.
- **What does the audience understand after it** that they did not before?
- **How does it connect** to the previous beat?
- **What question does it open** for the next beat?
- **Does the visual add information** beyond decoration? `adds_information: false` is rejected.

**A beat that fails these is cut or merged.** This is the "never pad" rule from `DOCUMENTARY_DIRECTING.md`, applied at the smallest scale.

## Beat-level production and regeneration

Each beat has a production record in `beat_manifest.json → production`:

| field | content |
| --- | --- |
| `stages.visual`, `animation`, `captions`, `sound` | status (`planned`, `in_progress`, `produced`, `approved`, `needs_regen`, `failed`) and the output files |
| `qc` | the visual quality checks from `VISUAL_ANCHOR_SYSTEM.md` |
| `inputs_sha256`, `revision` | the hash of the beat definition its outputs were built from, and how many times it was rebuilt |

**How each beat is traced:**

- from its narration (`alignment_segments`);
- to its timing (`production/timeline.json`);
- to its visual and animation outputs and its captions (`captions/captions.srt` entries `<beat>-Cnn`);
- to its sound effects and its place in the film.

**Regenerating one beat:**

1. Edit the beat, or mark it after a QC failure: `python3 scripts/beat_regen.py <project> mark B014 --stage visual --reason "Narrator costume colour drifted"`.
2. Rebuild only that beat's outputs. Shot data and sets are code, so re-render just its frame range.
3. Check it against its anchors, set its `qc`, then record the rebuild: `python3 scripts/beat_regen.py <project> stamp B014 --note "re-rendered frames 2310-2604"`.
4. If its narration or timing changed, rebuild the timeline (`scripts/build_timeline.py`). Beats whose times did not change keep their outputs.

**What `list` shows:** `python3 scripts/beat_regen.py <project> list` lists every beat as current or STALE. A stale beat is one whose definition changed after its outputs were built. The render gate fails while any beat is stale or marked. Every mark and stamp is appended to `production/regeneration_log.jsonl`.
