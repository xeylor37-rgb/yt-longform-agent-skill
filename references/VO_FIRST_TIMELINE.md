# VO-first timeline

Part of the `yt-longform` Agent Skill (3.1). Read it in production phases 3, 4, 8 and 9, whenever timing, captions or the mix are built. It is optional per project (`features.vo_first_timeline`), and on by default for new films.

**The original narration recording is the master clock.** The picture is built to the narration, never the other way round:

> original narration → audio analysis → beat alignment → timeline → scene production → final synchronisation

This formalises rules the skill already had (`SKILL.md` narration workflow steps 5–8; `SOUND_DESIGN.md`: "move the picture instead").

## Original narration policy (unchanged, and it overrides everything in this file)

- **Which audio:** only the owner's original recording, or the narrator source the owner explicitly selected, made as in `SKILL.md` workflow step 4.
- **What the agent never does:**
  - generate replacement narration;
  - substitute another narrator;
  - clone, train, synthesise or recreate the narrator's voice;
  - quietly change the narrator's identity.
- **Generated audio does not count.** A text-to-speech track is never an acceptable stand-in for the original, not even "for timing".
- **The file is never modified.** Analysis reads it and hashes it before and after. The edit places it untouched: no time-stretch, no trimming inside it, no inserted silence.
- **If the recording is missing,** plan with a provisional timeline if useful. Then stop at the timeline gate and report exactly which file is missing. Never render or caption against an estimate.
- **Report sync honestly.** "In sync" is only claimed after the sync check in `QUALITY_CONTROL.md` has run.

## Phase 3: audio ingestion

`python3 scripts/analyze_narration.py <audio> --id narration_01 --out <project>/audio/audio_analysis.json`. It needs FFmpeg and FFprobe; if they are missing it says so and exits.

It records, per file (schema `schemas/audio_analysis.schema.json`):

1. the source path and **sha256** (integrity), plus the size;
2. container and codec;
3. duration (ms), sample rate, channels and bit depth;
4. integrated loudness, loudness range and true peak (EBU R128), and the sample peak;
5. silence regions, and the speech regions as their complement. This is labelled as silence detection, not a speech classifier. If a real voice-activity detector is available, record its regions and name it in `speech_detection`;
6. `unchanged_after_analysis`: whether the hash after analysis equals the hash before.

The project's `project.json` names the narration files, in film order, with `policy: original_only`.

## Phase 4: segmentation and alignment

**Segment the script into semantic beats** (`BEAT_STORYTELLING.md`), then find where their words actually sit in the audio. Record it in `audio/alignment.json` (schema `schemas/alignment.schema.json`) with its **method and confidence**.

| preference | `method` | typical `confidence` | typical `granularity` | where it comes from |
| --- | --- | --- | --- | --- |
| 1 | `forced_alignment` | high | word | a forced aligner run on the audio and the exact script |
| 2 | `transcription_timestamps` | medium–high | word or sentence | speech-to-text with timestamps (for example faster-whisper word timestamps), or timings exported by the narration provider |
| 3 | `manual_audio_assisted` | medium–low | sentence or beat | a person or agent marking boundaries against the waveform or silence map |
| 4 | `provisional_script` | provisional | sentence or beat | an estimate from the script and pace: **planning only** |

**Rules for the alignment:**

- Use the best method the environment actually has (`TOOL_CAPABILITIES.md`), and name the tool and version in `tool`.
- **Never manufacture timestamps.** Word or phrase timings cannot come from a script estimate; the validator rejects `provisional_script` with word-level data.
- The alignment records the narration file's sha256, so it can't be silently reused for a re-recorded file.
- If the transcript differs from the script, the recording wins: update `narration_text`, or flag the difference. The validator warns when they differ.
- Record what the alignment cannot do in `limitations`.

## Phase 4: the master timeline

`python3 scripts/build_timeline.py <project>` writes `production/timeline.json` (schema `schemas/timeline.schema.json`) and the caption file. The same inputs always give the same output, so it can be rerun at any time.

**Timebase:**

- **Audio** times are integer **milliseconds** of film time.
- **Picture** boundaries are whole **frames** at the project fps. Each `visual_*_ms` is derived from its frame, so there is no accumulated drift.
- `total_frames = ceil(film_duration_ms × fps / 1000)`.

**What it contains:**

| field | per beat |
| --- | --- |
| `audio_start_ms`, `audio_end_ms` | the beat's real speech interval in film time (from its alignment segments) |
| `speech_ms`, `pause_after_ms` | speech inside the beat; the natural pause before the next beat speaks |
| `visual_start_frame` / `_end_frame`, `visual_start_ms` / `_end_ms` | the picture window |
| `transition` | type and duration |
| `captions` | id, start, end, text and `timing` (`aligned`, `segment`, `interpolated` or `provisional`) |
| `bgm` | music behaviour at this beat |
| `sfx` | id, time, event and trigger |

Film-level fields: `status` (`final` or `provisional`), `head_ms`, `tail_ms`, the narration placement (`film_offset_ms`, `duration_ms`, `film_end_ms`), and `limitations`.

**Placement rules:**

1. **Narration files are placed untouched, in order.** Film time = narration time + offset. One file starts after any leading visual-only beats plus `head_ms`. Further files follow the previous one, separated by the visual-only beats between them.
2. **The film never ends before the narration.** `film_duration_ms` is the last file's end plus trailing visual-only beats plus `tail_ms`.
3. **Cuts fall in natural pauses.** The boundary between two narration beats is the midpoint of the pause between them, never inside a statement. Visual-only beats placed between them sit centred in that pause, and must fit inside it: a pause cannot be lengthened.
4. **Long subjects get holds, not filler.** Breathing room comes from the real pauses, head and tail, visual-only beats, and camera movement inside a beat. Speech is never stretched and filler is never added.
5. **Fixed-length outputs are conformed to the timeline.** If a tool can only make fixed-length clips, the clip is trimmed or held (for example with FFmpeg `tpad=stop_mode=clone`) to the beat's frames. Code-rendered Lemo-Opuscar shots are simply rendered for their frame range.
6. **Lemo-Opuscar shots read the timeline.** Each shot's start and end come from its beats' visual frames, and character cues come from alignment times. Times are never retyped by hand.

## Phase 9: caption synchronisation

- **Captions follow the narration as recorded.** The builder takes them from the alignment:
  - **word-level:** grouped into phrases at punctuation, up to `captions.max_chars` (default 84, about two lines). Labelled `aligned`.
  - **sentence or segment level:** one caption per segment, labelled `segment`. A segment longer than `max_chars` is split at clause boundaries with **interpolated** times, labelled `interpolated` and counted in `limitations`.
  - **provisional:** labelled `provisional` and written to `captions/captions.PROVISIONAL.srt`, never to `captions.srt`.
- **Use the best verified timing available.** Never call captions word-synchronised unless they were word-aligned.
- **The channel's caption rules are unchanged:**
  - burned from the verified SRT;
  - narration words unchanged;
  - inside title-safe;
  - in the SEX DIARY caption style.

## Phase 8: sound and music against the timeline

- **The narration is the dominant layer.** Music ducks under it (about −9 dB, side-chained, `SOUND_DESIGN.md`) and must never mask a word.
- **Music follows the beats' `bgm` behaviour:**
  - it enters, continues, swells or changes at narrative transitions;
  - it breathes in visual-only beats and pauses;
  - it ends on a musical phrase;
  - it fades naturally.
  The soundscape stays coherent across sections.
- **Every spot effect is tied to a trigger.** It has a visible or narrative cause and comes from the timeline's `sfx` list or the film's event list. The SFX cue sheet records it.
- **Ambience beds follow the beat's environment,** crossfaded at cuts.

## Gates

`python3 scripts/validate_project.py <project> --gate plan|timeline|render` checks:

- no negative times;
- every start before its end;
- the picture continuous and frame-exact;
- no unintended overlap between narration beats;
- each narration file's duration preserved, and the film not ending before the narration;
- beat audio intervals equal to their alignment;
- cuts in pauses;
- captions inside the narration they caption;
- every beat on the timeline once;
- sound effects inside the film;
- final status;
- the timeline up to date with its inputs.

From the timeline gate on, the original narration must be present with the analysed hash, and the alignment must be measured. See `QUALITY_CONTROL.md` section F.
