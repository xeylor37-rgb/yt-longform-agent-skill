# Sound design

This is part of the `yt-longform` Agent Skill. Read it before planning any scene's `Sound:` field or building the mix.

## Narration

- **The narration audio is the spine.** Place the original narration file untouched, apart from a high-pass about 60 Hz rumble cut if one is needed.
  - Never regenerate it, time-stretch it or replace it to fix sync. Move the picture instead.
- **Offsets.** Film time is narration time plus any planned head (for example +2.0 s). Record the offset in the project notes; the sync check measures against it.
- **Dialogue.** Character dialogue, if any, is a separate track, timed separately and never counted as narrator words.

## Timeline sync (3.1 projects)

- **The cue grid is `production/timeline.json`.** Music behaviour follows each beat's `bgm` field (enter, continue, swell, change, duck deeper, fade out, silence). Spot effects come from its `sfx` list, each with a visible or narrative trigger.
- **The narration placement is fixed.** Each narration file's `film_offset_ms` in the timeline is its offset. Sound design never moves, trims or stretches it.
- **Details:** `VO_FIRST_TIMELINE.md`, "Phase 8".

## Music

- **Approved tracks only:** music the user supplied or approved, with its licence noted.
- **Ducking.** Side-chain duck the music under speech by about −9 dB, with smooth attack and release, and let it breathe in non-narration beats.
- **Endings.** End on a musical phrase. The last 20 s stay uncluttered for the end screen.

## Ambience beds

- **Choose one bed per set and time of day.** Examples: birds and wind for a courtyard at dawn, fountain and murmur for a palace, crickets and an oil-lamp hiss at night, a market crowd, room tone, rain.
- **Crossfade beds at shot changes** over 0.5–1.5 s. Never hard-cut room tone.

## Spot effects (from picture events)

- **Derive effects from the film's event list** (`window.EV`), so every sound has a visible cause:
  - footsteps from each walking character's stride, panned to its screen position;
  - bells, lamp ignition, stylus on palm leaf, page or leaf turns, plucked strings, coins.
- **Restrain whooshes.** Use them only on dip transitions.
- **Keep a cue sheet.** `SFX_CUE_SHEET.csv` records the scene, timestamp, effect, method (synthesised or recorded), licence, level, fades and sync event.
- **No sexualised sounds,** ever.

## Loudness and delivery

- **Target loudness:** about −14 LUFS integrated, true peak ≤ −1.0 dBTP.
- **Method:** two-pass loudnorm. Lemo-Opuscar's `mux.sh` does this; plain FFmpeg `loudnorm` works too.
- **Output:** AAC 48 kHz stereo.
- **Verify the mix** with `ffmpeg -af ebur128=peak=true`, and check that no section clips. See `QUALITY_CONTROL.md`.

## Tools

- **Any audio tool the agent actually has** can do the mix: FFmpeg filters, a Python DSP script (numpy/scipy) or the user's DAW.
- **If none is available,** deliver the cue sheet and mix instructions as text, and say the mix was not built.
