# Documentary directing

Part of the `yt-longform` Agent Skill. Read it before structuring sections, writing scene blocks or handing back a plan.

## The structure

A default budget for a 16:00 video. Adjust the numbers to the content - the total must still land in
the window, and every section must carry its own idea.

| # | section | default slot | budget | what it has to do |
| --- | --- | --- | --- | --- |
| 1 | Opening hook | 0:00-0:30 | 0:20-0:40 | Confirm the click, open a question the viewer cannot close, prove the payoff exists. |
| 2 | Story introduction | 0:30-1:15 | 0:30-1:00 | The turn: what this video will do, in one sentence, and the person or situation it follows. No channel intro, no subscribe pitch. |
| 3 | Context and setup | 1:15-3:00 | 1:15-2:15 | Only what the viewer needs to follow the main sections. Stakes, terms, background. |
| 4 | Main content | 3:00-13:45 | 9:30-11:30 total | Three to five sections, 2:00-3:30 each, ONE idea per section. Each ends with a transition that sets up the next. |
| 5 | Main payoff | 13:45-15:00 | 1:00-1:30 | Deliver what the hook promised, explicitly, and say that you are delivering it. |
| 6 | Conclusion and CTA | 15:00-16:00 | 0:45-1:15 | Land the takeaway, ONE ask. The last 20 seconds stay visually clean for end-screen elements. |

**Retention inside long-form:**

- **Hooks** come from the `yt-script` companion skill (if installed; otherwise `scripts/hookscore.py` here): five against the 21 formulas, scored with `scripts/hookscore.py`, top two
  shown with their scores.
- **Open loops with real answers.** At the end of setup, name a question the main content answers.
  Answer it where you said you would.
- **Re-hook at every section boundary** - one line that tells the viewer what the next section gives
  them that they do not have yet. It must be true and it must be paid off in that section.
- **Signpost transitions.** Every section ends with a bridge line; no hard topic jumps. An
  unsignposted topic change is the most common mid-video retention cliff.
- **Change the picture roughly every 5-10 seconds** with information, not decoration: a new angle,
  a graphic, a B-roll shot that shows what is being said.

## When the topic is too thin or too big

**Never pad.** No repeated points, recaps of what was said a minute ago, "as I mentioned", long
generic intros, stock-footage montages with no information, stretched pauses or slow-motion to burn
time, a second example that makes the same point as the first, or a subscribe pitch in the middle.
Test every scene: *if this were cut, would the viewer lose something?* If not, cut it.

If the honest material supports **less than 15:00**, stop before scripting and tell the user:

- the honest runtime the material supports today, section by section;
- exactly what is missing to reach 15:00 with substance - the specific research questions, the data
  or sources, an example or case study, a demonstration, an interview, a comparison - each tied to a
  section it would strengthen;
- the options: they supply that material; you research it with named, linkable sources if tools are
  available; the scope widens to a named related sub-topic; or the video ships shorter as a
  deliberate, flagged exception to the default.

Never invent facts, stories, numbers or quotes to fill time.

If the honest material needs **more than 17:00**, say which section to cut or compress first and
why, or propose splitting it into two videos with the split point.

## Visual production - every scene

Design everything for a **1920x1080, 16:9 landscape** canvas with cinematic widescreen composition:
deliberate framing, depth, foreground/background separation, motivated light and motion. Rule of
thirds by default; centre framing only when it is a choice.

**Safe areas** (on the 1920x1080 frame):

- **Title-safe, 90%: 1728x972**, i.e. 96 px in from the left and right, 54 px from the top and
  bottom. All on-screen text, lower thirds and key graphics stay inside it.
- **Action-safe, 93%: about 1786x1004** (about 67 px / 38 px in). Important subjects stay inside it.
- Keep critical text out of the bottom strip where the player controls and captions sit.
- The final 20 seconds leave space for end-screen elements - no essential text there.
- Text must read on a phone: short lines, high contrast, large enough to read at small playback
  size. A heading that needs a pause to read needs its own non-narration second.
- Graphics are built at 1920x1080. Stills used with push-ins should be wider than 1920 px so they do
  not soften. Screen recordings are captured at 1920x1080 or above.
- Vertical source footage (a phone clip, say) is placed INSIDE the 16:9 frame - as a panel beside
  other information or over a blurred fill. The video itself never becomes vertical.

Every scene in the plan uses this block, all fields filled (write "none" rather than omit one):

```text
SCENE <section>.<n> - <short name>                     <start mm:ss> - <end mm:ss>   (<duration>)
Purpose:          what the viewer gets from this scene that they did not have before
Narration:        NARRATOR lines only - the exact words, written for the selected narrator voice
                  -> <word count> words = <m:ss> at <pace_wpm> wpm (measured <date>)
                     (or "UNVERIFIED - pace not measured" with the word count only)
Dialogue:         character lines, each labelled CHARACTER (<name>), kept apart from narration and
                  timed separately - or none
Characters:       cast ids from character_system/rig/cast.js, each with pose / expression / cue word /
                  honesty tag (SEX DIARY: mandatory - see "Characters") - or none
Visual:           what the frame shows, composed for 16:9
Shot type:        wide / medium / close-up / extreme close-up / over-the-shoulder / insert /
                  screen recording / full-frame graphic / archival / aerial
Camera movement:  static / slow push-in / pull-out / pan / tilt / tracking / handheld / slider /
                  in-edit move on a still - or none
B-roll:           specific shots and what each shows; mark "under narration" or "+<s> standalone"
On-screen text:   exact words, position (inside title-safe), on/off timing
Graphics / VFX:   charts, maps, callouts, highlights, transitions - with what data they show
Sound:            music cue, SFX, room tone, deliberate silence - or none
Non-narration:    +<s> for each pause, visual-only beat or standalone transition, with why
Scene total:      narration <m:ss> + non-narration <m:ss> = <m:ss>
Beats:            (3.1 projects) beat ids from production/beat_manifest.json shown in this scene - or none
Visual source:    (3.2 projects) asset / asset_with_characters / characters / archival / title_card / custom_3d,
                  with the asset ids; custom_3d only with its justification
```

In 3.1 projects each scene is a group of beats (`BEAT_STORYTELLING.md`). The beat manifest holds the detail, and
the scene block summarises it for the reader. The arc roles in that file (cold open, context turn, escalation,
complication, resolution, reframe) are a toolkit for the structure above, not a formula that replaces it.

## What to hand back, in this order

1. **The header**: working title, `long-form | 16:9 | 1920x1080 | landscape | target 15:00-17:00`,
   the pace used and when it was measured (or "pace not measured"), and
   `narrator: <identity from voice.md>`.
2. **The depth check**: the sections, the idea each carries, and whether the topic honestly supports
   15-17 minutes. If it does not, stop here with the gap report.
3. **The two best hooks** with their `scripts/hookscore.py` panels and the formula each uses.
4. **The runtime budget table**:

   | # | section | start | end | duration | narration words | narration time | non-narration time |
   | --- | --- | --- | --- | --- | --- | --- | --- |

5. **The scene-by-scene production plan**, grouped by section, every scene in the block above, with
   the complete narration - then the **narration text for the Cartesia voice** (workflow step 3):
   narrator lines only, scene by scene, ready to paste, with character dialogue listed separately.
6. **The runtime calculation** - the narration word-count and estimated-duration check:
   - total narrator words, and total narration time (`words / pace_wpm x 60`);
   - character dialogue words and time, listed separately;
   - total non-narration time;
   - **total estimated runtime**;
   - a one-line check: inside 15:00-17:00, yes or no. If no, it is not handed over as final - fix it
     first.
   Label it an estimate from the baseline pace.
   Then the **Voice Readability Pass** result: done, and how many lines were rewritten.
7. **Research and sources**: every factual claim with its source, and every `[NEEDS SOURCE]` still
   open.
8. **Next steps** with the skill for each (below).

## Directing the cinematic film (Lemo-Opuscar productions)

- **Treatment first.** Before any code, write a `TREATMENT.md` with three candidate structures, and pick one with reasons.
- **Shots are data.** Each shot records:
  - a camera path (Catmull-Rom keys with easing, optional rack-focus keys);
  - a cast (`character_system/`);
  - a set and time of day;
  - a transition type;
  - an honesty tag and its overlays.
- **Anchor every shot to a narration word.** Times come from the real word alignment of the narration audio, never guessed from the script. In 3.1 projects they come from `production/timeline.json` (`VO_FIRST_TIMELINE.md`).
- **Direct to the approved look.** In 3.1 projects every shot follows the frozen visual anchors (`VISUAL_ANCHOR_SYSTEM.md`).
- **Motivate every camera move.** A push-in for a reveal, a lateral track to follow a walking character, a crane for establishing a set. Hold still on dense information.
- **Pace the picture.** It changes with information about every 5-10 s: a new angle, an insert, a graphic, a character beat.
- **Keep honesty overlays on screen.** DOCUMENTED SOURCE / HISTORICAL RECONSTRUCTION / ARTISTIC INTERPRETATION / ILLUSTRATIVE FIGURE — NOT A PORTRAIT / MODERN CONTEXT.
- **Burn captions from the verified SRT** with the narration words unchanged, inside title-safe.
- **Sensitive subjects** (this channel covers the Kama Sutra):
  - adults only, fully clothed;
  - intimacy is shown symbolically and at a distance;
  - no sexualised imagery or sound.
