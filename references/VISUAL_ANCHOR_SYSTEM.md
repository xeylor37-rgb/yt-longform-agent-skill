# Visual anchor system

Part of the `yt-longform` Agent Skill (3.1). Read it in production phases 5 and 6, before producing scene assets. It is optional per project (`features.visual_anchor` in `project.json`) and on by default for new SEX DIARY films.

**The principle:** approve the look once, then produce everything else to it. The anchor is the film's master visual reference, like a director's approved look book: fixed before mass production, checked at every scene, and changed only by a new approval.

## 1. The visual style definition (per documentary)

Write two files in the film project. They hold the same decisions, one for review and one for checking:

- `visual/visual_style_guide.md`, for people.
- `visual/visual_style.json`, structured data checked against `schemas/visual_style.schema.json`.

| field | what it fixes |
| --- | --- |
| `identity` | one paragraph: what the film looks and feels like |
| `palette` | named colours with hex and role, and the grading rules |
| `lighting` | the lighting philosophy: motivated sources, key and fill, shadow logic |
| `environment_treatment` | how sets are built and researched |
| `materials` | texture and material language |
| `camera_language` | the moves the film uses and when |
| `character_integration` | how the cast sits in the sets (the character bible's rules apply unchanged) |
| `historical_treatment` | honesty overlays, uncertainty, reconstruction labels |
| `typography_captions` | caption and on-screen text direction (the channel's existing caption style stays) |
| `exclusions` | negative constraints: what must never appear |

**It is not the thumbnail.** `applies_to` is always `film`: a thumbnail is designed to be read at a glance and to win a click, while a film is designed to be watched for 15 minutes. Never copy the thumbnail's composition, typography or colour as the film's style.

`scripts/init_project.py` creates both files as templates. The validator fails an unfilled template on purpose.

## 2. The reference hierarchy

`visual/anchors.json` (schema `schemas/anchors.schema.json`) lists every approved reference in four levels. Each level narrows the one above and may never contradict it.

| level | how many | parent | covers | typical image |
| --- | --- | --- | --- | --- |
| `primary` | exactly one | none | the whole film | the establishing frame that best shows palette, light, scale and a character |
| `environment` | one per set or period | primary | `applies_to.environments` (each beat's `environment`) | a wide frame of that set at its time of day |
| `character` | one or more | primary | `applies_to.characters` (cast ids) | the approved headphone-free sheet (`skill:assets/character_reference/…`) or a rig render |
| `scene` | as needed | primary or an environment | `applies_to.beats` | a key frame for a specific sequence |

**Precedence when references meet:**

1. The character bible and the rig decide identity.
2. The project style definition decides everything else.
3. Each beat then uses one environment anchor (its `environment`) and at most one scene anchor, and must agree with the primary.

**Conflicts are errors.** The validator fails:

- two environment anchors claiming the same environment;
- two scene anchors claiming the same beat;
- a scene anchor whose beats sit in another environment than its parent's.

**Different worlds get different anchors.** A 15-minute history film may move between a palace, a village and a modern museum, or between centuries. Give each world its own environment anchor under the same primary, rather than forcing one image onto every scene.

**Character anchors never redesign anyone.**

- An `approved_reference` character anchor must point at the bundled approved sheet, and its recorded hash must match that file.
- Code renders come from `character_system/rig/`.

## 3. Making and approving the anchor (phases 5–6)

1. **Read** the script and the actual narration. List the visual worlds and recurring environments the beats need.
2. **Propose** the master direction: fill `visual_style.json` and the guide, and list the anchors you will make.
3. **Create the anchor frames** with the tools you actually have.
   - Default: Lemo-Opuscar stills (`node core/render/still.mjs <film> <t> --out <dir>`) of a test shot per environment.
   - Store the images in `visual/anchors/` and record their path and sha256. A frame not yet made stays `"source": "planned"`.
4. **Inspect each anchor** against the style definition, and the character bible where characters appear. Fill its `checks` (below) with `pass` or `fail`; leave `not_run` only for what you did not inspect.
5. **Ask the owner to review** the frames and the guide. `python3 scripts/anchors.py <project> propose` sets the status to `proposed`.
6. **Record the owner's decision.**
   - Only after the owner has actually approved: `python3 scripts/anchors.py <project> approve --owner-confirmed --note "<where and how they approved>"`.
   - If they asked for changes: `request-changes --note "…"`, fix, and propose again.
   - **Never record an approval the owner did not give**, and never infer one from silence.
7. **Freeze** for the production run: `python3 scripts/anchors.py <project> freeze` stores the style file's hash. Any later edit to `visual_style.json` shows as style drift and fails the render gate until it is proposed and approved again.

## 4. Scene-level consistency (phase 7)

After the anchors are frozen, every scene inherits from them:

- **Look:** the same visual language, architecture, materials and colour grade within a set and time of day.
- **Characters:** the same identity and costume continuity (the bible's period-costume rule still applies per scene).
- **Lighting:** the lighting logic is preserved across connected shots; shadow direction follows the key.
- **Camera:** camera and composition continuity across a sequence.
- **How:** reuse the anchor's set code, light rig and grade, rather than re-describing them.
  - With an image tool that takes references, pass the beat's environment and scene anchors.
  - With text-only tools, quote the structured descriptors from `visual_style.json`.

## 5. Visual quality gates

These are the checks recorded on each anchor (`anchors.json → checks`) and on each beat (`beat_manifest.json → production.<beat>.qc`):

| check | fails when |
| --- | --- |
| `identity` | a character differs from the rig or bible (face, colours, garment, props; any headphones on the Narrator) |
| `palette` | colours or grade leave the style definition |
| `environment` | the set differs from its environment anchor (architecture, materials, time of day) |
| `drift` | the frame has slid away from the primary anchor's look |
| `text` | on-screen text is deformed, misspelled or outside title-safe; any unintended text |
| `historical` | an object, costume or building is wrong for the period |
| `unwanted_changes` | anything changed that was not asked for |

**Gate rules** (enforced by `scripts/validate_project.py`, see `QUALITY_CONTROL.md` section F):

- A `fail` anywhere fails every gate.
- At the render gate:
  - the anchors must be owner-approved and frozen, with no planned (missing) frames;
  - every anchor and beat check must be `pass`;
  - the style must not have changed since the freeze.

**Fix at the source.** When a frame or scene fails, correct it at the stage that made it: the set code, the cast data, the shot data or the anchor. Then mark and rebuild that beat (`scripts/beat_regen.py`). Never hide a defect in grading, cropping or the final assembly.
