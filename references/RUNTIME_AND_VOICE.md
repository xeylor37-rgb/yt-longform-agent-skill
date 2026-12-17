# Runtime, pace and narrator voice

Part of the `yt-longform` Agent Skill. Read it before writing narration or estimating any duration.

## Measuring the pace

The runtime is only as good as the pace, so measure it once and store it.

1. Use narration audio in the **selected narrator voice** - the reference file named in `voice.md`,
   or another sample produced with the same voice identity and settings. At least 90 seconds of
   speech.
2. Get the **actual words** in it: the exact text the audio was produced from, supplied by the user,
   or a transcript from a speech-to-text tool (`whisper`, `faster-whisper`, or the captions of an
   unlisted upload). Never count words from a guess at what was said.
3. Measure the durations from the audio itself (for example with `ffmpeg -af silencedetect`), and
   keep them apart - they are different numbers:
   - **total audio duration** - the whole file, leading and trailing silence included;
   - **active audio span** - first speech onset to last speech offset, pauses inside included;
   - **detected speech duration** - the active span minus the detected pauses.
   Do not guess at timings.
4. **pace_wpm = words / (active audio span / 60)**, rounded to two decimals. This is the pace used
   for runtime planning, because narration in the finished video includes its natural pauses.
   Optionally also record **articulation_wpm = words / (detected speech duration / 60)**; it is
   always higher and is never used for runtime.
5. Write it into the voice profile `voice.md` (location: see `references/TOOL_CAPABILITIES.md`) under `## My measured pace` and tell the user you did:

   ```markdown
   ## My measured pace
   pace_wpm: <number>                 # words / active audio span
   articulation_wpm: <number>         # words / detected speech duration (not for runtime)
   measured_on: <YYYY-MM-DD>
   sample: <file name>; <word count> words from <exact source text | transcript tool>;
           total <s>, active span <s>, detected speech <s>
   ```

Re-measure if the narrator identity, provider settings, language or delivery style changes. If story
sections and explanations are delivered at different speeds and that should be modelled, store two
values (`pace_wpm_story`, `pace_wpm_explain`) from two samples - never estimate the second one.

Until a pace is measured, label every runtime figure **UNVERIFIED - pace not measured** and show
word counts instead of times. Do not present such a draft as meeting the 15-17 minute target.

## The runtime model

Every second of the finished video is either narration or something else, and both count.

- **Narration time** for a scene = `narration words / pace_wpm x 60` seconds, from the actual words
  written, counted, not estimated.
- **Non-narration time** for a scene = everything on screen with no voice over it: visual-only
  sequences, a deliberate pause after a reveal, a silent demo, a title card, a transition that does
  not overlap speech, a music sting.
- **B-roll laid under narration adds nothing** - it plays during the narration time already counted.
  Only list it as time when the narration stops for it.
- **Scene time** = narration time + non-narration time.
- **Section time** = the sum of its scenes. **Total runtime** = the sum of the sections.

The total must fall inside **15:00-17:00 (900-1020 s)**. Aim for **16:00 +/- 0:30** so normal
variation in recording and editing still lands inside the window.

Word budget for a section, once its time budget is set:
`narration words = (section seconds - planned non-narration seconds - character dialogue seconds) x pace_wpm / 60`.

For the whole video, start from the target: at 139.15 WPM a 16:00 video with no non-narration time
would hold about 2,226 narrator words (2,087 at 15:00, 2,366 at 17:00). Subtract the planned
non-narration and dialogue time to get the initial narrator word range.
- Adjust it for dramatic pauses, scene transitions and dialogue allocation.
- Where a scene is meant to be delivered slower or faster than the baseline, note it in the plan
  without inventing a speed factor.
- The estimate is never the final runtime.

**After the narration audio exists** (workflow steps 5-7), measure the actual file. The scene
timestamps, caption in/out times and sync come from that audio, never from the WPM estimate. If the
real runtime differs from the plan or leaves 15:00-17:00:
- report the difference in seconds;
- recommend specific script cuts or additions, or regeneration;
- never fabricate timestamps to close the gap.

## Voice

The selected **Cartesia Sonic 3.6 voice identity**, profiled in the voice profile `voice.md` (location: see `references/TOOL_CAPABILITIES.md`) with its
reference file, is the user's general narrator voice, reusable across channels and projects. Narration audio is generated from it in
a separate step (workflow step 4); this skill writes the words.

- Keep that identity and its original settings. Never substitute another voice - including the
  user's own microphone voice - and never propose a different provider or voice unless the user asks.
- Never clone or train a voice, never invent a voice ID, setting or credential, and never generate
  narration audio inside this skill.
- When the format uses dialogue, keep NARRATOR lines and CHARACTER dialogue separate. The narrator
  profile applies to narrator lines only, and dialogue is never counted as narrator words unless the
  plan assigns it to the narrator.
- The voice profile describes a voice, not a channel. It never sets the topic, genre, storytelling
  style or audience; those come from the brief and the project, in the priority order under "Before
  you plan".

**Voice-matched writing (mandatory).** This skill owns the long-form structure and the duration plan;
the `yt-script` companion skill (if installed; otherwise `scripts/hookscore.py` here) owns the script-writing method. Every narrator line either skill writes follows the
**"Voice-matched script writing"** rules in `voice.md`, within the style the brief requires:
- sentence length, phrasing, rhythm and pauses adapted to the content and its emotional intent;
- phrase-sized units of about 3-16 words (median about 7), the range this voice delivered comfortably;
- punctuation placed for spoken phrasing, never to manipulate duration;
- no unpunctuated run over about 16 words;
- no stacked names or long spoken lists;
- deliberate pauses where the content calls for them;
- never imitating the calibration sample's news style, structure or subject unless the user asks for
  news-style content;
- runtime estimated from pace_wpm as an initial English baseline, with scene variation allowed;
- no filler.

Nothing is assumed about vocal qualities that were not measured.

**Voice Readability Pass - required before the plan is final.**
- Check every narrator sentence for:
  - natural phrasing;
  - length;
  - pause placement;
  - stacked names and lists;
  - ease of delivery at the runtime pace.
- Rewrite every awkward line while keeping the requested content style, then report that the pass
  was done and how many lines changed.
- It is a text-based editorial check. Never claim to have generated, played or heard audio.
