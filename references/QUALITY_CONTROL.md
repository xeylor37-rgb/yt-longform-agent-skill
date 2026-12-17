# Quality control

This is part of the `yt-longform` Agent Skill. Run the checks that match what was produced, and report each one as **passed**, **failed** or **not run (reason)**. Never report a check that was not performed.

## A. Plan checks (always)

1. **Runtime.** The estimated total is inside 15:00–17:00 from the measured `pace_wpm`, or labelled UNVERIFIED.
2. **Sources.** Every factual claim has a source, or an open `[NEEDS SOURCE]`.
3. **Voice Readability Pass** done (see `RUNTIME_AND_VOICE.md`).
4. **Scene blocks complete.** Every field is filled; for SEX DIARY, every scene has a `Characters:` line or `none`.
5. **No padding** (see `DOCUMENTARY_DIRECTING.md`).

## B. Character checks (before the final render)

1. **Rig test.** Run `examples/character_scene_examples/consistency_test/run_test.sh` (or `scripts/run_consistency_test.ps1`) and compare it with `expected_output/`.
2. **Film stills.** Render stills at every character's first appearance and in every set, then check:
   - identity matches `cast.js`;
   - the **Narrator has no headphones**;
   - feet are on the floor;
   - the shadow direction matches the key light;
   - occlusion is correct;
   - there is no AO rectangle or halo;
   - nothing is cropped;
   - the honesty tags are visible.
3. **Fix in the source** (the cast data, the rig or the shot data) and re-render the affected stills. Never fix in post.

## C. Render checks (after the full render), with FFmpeg

| check | command (example) | pass condition |
| --- | --- | --- |
| format | `ffprobe -v error -show_entries format=duration,size:stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels -of default=nw=1 final.mp4` | 1920x1080, 30 fps (or as planned), H.264, yuv420p, AAC 48 kHz stereo |
| full decode | `ffmpeg -v error -i final.mp4 -f null -` | zero error lines |
| black frames | `ffmpeg -i final.mp4 -vf blackdetect=d=1.0:pix_th=0.06 -an -f null -` | none except planned fades |
| frozen frames | `ffmpeg -i final.mp4 -vf freezedetect=n=0.0008:d=4 -an -f null -` | none except planned holds |
| loudness | `ffmpeg -i final.mp4 -vn -af ebur128=peak=true -f null -` | about −14 LUFS, true peak ≤ −1 dBTP |
| narration sync | cross-correlate the film audio with the original narration at the planned offset | offset as planned, drift under one frame over the film |
| inspection frames | extract frames at about 16 spread timestamps, plus every first character appearance | no artefacts, the right shots, captions inside title-safe |
| review preview | `ffmpeg -i final.mp4 -vf scale=1280:720 -c:v libx264 -crf 23 -c:a aac -b:a 160k preview_720p.mp4` | made for review only, never the final upload |
| contact sheet | `ffmpeg -i final.mp4 -vf "fps=1/12,scale=384:-1,tile=6x13" -frames:v 1 sheet.jpg` | readable overview for the user |

## D. Protected files

- **Before and after the work,** hash the user's source files: narration, script, music, approved thumbnail and earlier masters. Report whether each is unchanged.
- **Never overwrite them.** Write new outputs under new names.

## E. Report

Write a verification report with:

- the file specs;
- the result of every check above, including section F for 3.1 projects;
- the protected-file hashes;
- anything not verified, and why.

The final video is handed to the user. Publishing is the user's job (`DELIVERY_AND_PUBLISHING.md`).

## F. Production data gates (3.1 projects)

For projects with a `project.json`, run `python3 scripts/validate_project.py <project> --gate <gate>` and
copy its results into the report. A 3.0 project (no `project.json`) passes this section unchanged.

| gate | run it | it adds |
| --- | --- | --- |
| `plan` | after phase 2, and whenever beats change | schema validity; unique ids; narration on every narration beat; a real visual purpose for every beat; section-beat structure; cast, poses and expressions from the rig; anchor hierarchy; character reference preserved |
| `timeline` | after phase 4, before scene production | the original narration is present and unchanged (sha256); the alignment is measured, not provisional; the timeline is final, frame-continuous and up to date; no negative or inverted times; no unintended overlaps; narration duration preserved; cuts in pauses; captions inside their narration |
| `render` | before the full render | the anchors are owner-approved and frozen, with no style drift; every anchor and beat visual check passed; no stale beat or beat marked for regeneration |

**Statuses:**

- Each result is PASS, FAIL, WARN or NOT RUN.
- A WARN at the plan gate is an open item, not a pass. NOT RUN means the check did not run, and is never reported as passed.
- Fix every FAIL at the stage that caused it (`VISUAL_ANCHOR_SYSTEM.md` section 5, `BEAT_STORYTELLING.md` "Regenerating one beat"), then rerun the gate.

**After the render,** the section C narration-sync check uses the timeline: the narration file's `film_offset_ms` is the planned offset.

## G. Asset and first-preview checks (3.2 projects)

When `project.json` switches on `asset_first` and `fast_first_output`, the same gates add the AS and PV checks
(`ASSET_FIRST_PRODUCTION.md` section 8):

- **Licences and credits:** every asset licence is allowed by the production policy, and every required credit is
  recorded in `<episode>/assets/ATTRIBUTION.md`.
- **Files:** asset files are unchanged since download.
- **Beats:** every beat names its visual source, and custom 3D is justified.
- **Preview:** before the render gate, the complete first-pass preview exists and was built from the current
  timeline.

Report the preview's measured speed factor as measured. A slower machine is a WARN, never a reason to claim 50X.
Before delivery, check that the video description contains the credits section of `ATTRIBUTION.md`.
