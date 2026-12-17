# Asset-first production (3.2)

Version 3.2 changes the default way a film is built. Before, each beat was built as a custom 3D environment and the
SEX DIARY characters were placed inside it. That is slow: the first viewable cut arrived only after every set
existed. Now each beat starts from **existing, licence-checked assets**. The whole film is previewed early, and
custom builds are kept for the beats that truly need them.

Nothing else changes:

- **Narration:** the owner's original narration stays the master clock (`VO_FIRST_TIMELINE.md`).
- **Story and look:** beats (`BEAT_STORYTELLING.md`) and visual anchors (`VISUAL_ANCHOR_SYSTEM.md`) work as before.
- **Characters:** the 14-character cast, the rig and the design bible are unchanged.
- **Polish:** Lemo-Opuscar still makes the polished film.

## 1. The episode folder

Every episode gets its own folder, created by one command:

```
python3 scripts/new_episode.py --root <episodes folder> --number 2 --title "Who wrote the Kama Sutra?" \
    --narration <path to the original narration recording>
```

It creates `<root>/sex-diary_ep02_who-wrote-the-kama-sutra/` with:

| path | holds |
| --- | --- |
| `project.json` | schema 3.2: every layer on, `production.mode: asset_first`, `fast_first_output_mode: 50X` |
| `audio/` | narration analysis and alignment (the recording itself stays where the owner keeps it) |
| `visual/` | style definition, style guide, anchors, `anchor_frames/` |
| `assets/raw/<kind>/` | downloads and owner-supplied files, exactly as received |
| `assets/optimized/<kind>/` | production copies |
| `<episode>/assets/asset_manifest.json`, `<episode>/assets/ATTRIBUTION.md` | sources, licences, credits, hashes |
| `production/` | beat manifest, timeline, regeneration log |
| `captions/`, `preview/`, `final/`, `scenes/`, `notes/` | captions, the first-pass preview, the master, custom builds, notes |

The command never overwrites: on an existing folder it only adds what is missing. Narration files are recorded by
path and never copied, converted or modified.

## 2. Choosing a visual source for every beat

Each beat in `production/beat_manifest.json` gets a `visual_source` (schema: `schemas/beat.schema.json`):

| type | use it for |
| --- | --- |
| `asset` | a photograph, painting, manuscript, map or video clip carries the beat |
| `asset_with_characters` | an asset as the set or backdrop, with SEX DIARY characters performing on it |
| `characters` | the beat is a character performance (explanation, dialogue) on a simple set |
| `archival` | a primary source is the evidence itself: show it plainly, with its honesty tag |
| `title_card` | chapter cards, quotes, dates |
| `custom_3d` | **only when necessary**: no existing asset can show it, for example a reconstructed courtyard plan |

A `custom_3d` beat must carry a `custom_3d_justification` saying why no asset can carry it. The validator fails
custom 3D without one (check AS5). Visual purpose rules are unchanged: every beat must add information, and
decoration alone fails (B4).

Prefer, in order:

1. primary sources: archival scans, museum objects, period art;
2. real places and objects;
3. textures, HDRIs and models as raw material for sets;
4. custom builds.

Reconstructions are labelled as reconstructions, as before.

## 3. Finding and downloading free assets

`scripts/asset_fetch.py` searches and downloads from providers that need **no account and no API key**:

| provider | kinds | what it is good for |
| --- | --- | --- |
| `commons` (Wikimedia Commons) | image, video, audio | historical art, manuscripts, temples, maps, archival scans, documentary video |
| `openverse` (Openverse) | image, audio | openly licensed photos from Flickr, museums and others; sound effects from Freesound and others |
| `polyhaven` (Poly Haven) | hdri, texture, model | CC0 lighting, stone, wood and fabric textures and props for custom sets |
| `local` | any | files the owner supplies (`add-local`, needs `--owner-confirmed` for owner-owned material) |

```
python3 scripts/asset_fetch.py search --provider commons --kind image --query "Khajuraho temple relief"
python3 scripts/asset_fetch.py get <episode> --provider commons --id "File:<name>.jpg" --asset-id temple_relief_01
python3 scripts/asset_fetch.py get <episode> --provider polyhaven --kind texture --id sandstone_blocks_05
python3 scripts/asset_fetch.py add-local <episode> --path <file> --kind image --title "..." --creator "..." --license owner --owner-confirmed
```

Search results show each candidate's licence decision before anything is downloaded. Downloads:

- go to `assets/raw/<kind>/` and are capped at `asset_policy.max_download_mb` (300 MB by default);
- are checked against the provider's MD5 where one is given;
- are hashed and recorded in the manifest with their source page, creator, licence and credit line.

Commons images wider than `--max-width` (2560 px by default) are fetched at that width; the original stays
available on its page.

Providers that need an API key (Pexels, Pixabay and others) are not built in. Add one only with its own tests,
using a key the owner supplies through an environment variable, never pasted into project files.

## 4. Licence policy

`scripts/asset_license.py` decides each licence. SEX DIARY videos are published on a monetised channel, so the
policy is conservative:

| decision | licences |
| --- | --- |
| allowed | CC0, public domain (PDM, PD-…), CC BY (credit required), owner-supplied with confirmation |
| conditional | CC BY-SA: allowed only when the owner sets `asset_policy.allow_share_alike: true` in `project.json` |
| rejected | NonCommercial (NC), NoDerivatives (ND: the film crops, grades and edits), GFDL-only, sampling licences, "all rights reserved", and anything unknown or missing |

Rejected and conditional licences are refused at download time (exit code 2). The validator re-checks every asset
at every gate (AS1).

The licence is the one the provider states. The skill cannot verify that an uploader had the right to licence a
work. For anything doubtful, check the source page, and prefer museum or institutional uploads.

**Credits.** `<episode>/assets/ATTRIBUTION.md` is rebuilt after every change. Its "Credits for the video description" section
lists every credit the licences require. Paste it into the description of every video that uses those assets: that
is part of delivery (`DELIVERY_AND_PUBLISHING.md`). The validator fails a CC BY asset whose credit is missing (AS2).

## 5. Organisation and optimisation

```
python3 scripts/asset_optimize.py <episode>
```

| kind | production copy |
| --- | --- |
| image | JPEG, longest side at most 2560 px (never upscaled), metadata removed |
| video | H.264 yuv420p, at most 1920 px wide, the project frame rate, no audio track |
| audio | 48 kHz stereo WAV |
| hdri, texture, model | used as downloaded |

Raw files are never modified: their hashes are checked before and after. Each production copy's size, duration and
SHA-256 are written to the manifest. The validator fails any asset whose raw or production file changed after it was
registered (AS3).

## 6. Fast first output (FAST_FIRST_OUTPUT_MODE = 50X)

The first thing the owner sees is the **whole film**, not one polished scene.

```
python3 scripts/build_preview.py <episode>                  # 50x profile: 640x360, x264 ultrafast
python3 scripts/build_preview.py <episode> --profile review --out preview/review.mp4   # 1280x720
```

Built from `production/timeline.json`; a provisional timeline is allowed and is labelled in the report:

- **Picture:** every beat gets picture for exactly its frames. Images get a slow pan; each image is scaled once,
  then looped. Clips are looped to length. A beat with no asset yet becomes a dark card naming the beat and its
  planned visual source, so gaps are visible.
- **Narration:** the original files are placed at their timeline offsets and hashed before and after.
- **Captions:** added as a soft subtitle track.

`preview/preview_report.json` records coverage, placeholder beats, the frame-count check against the timeline,
the narration hashes, the render time and the **speed factor** (film duration divided by render time).

**What 50X means.** In the 50x profile the preview renders at least 50 times faster than real time, so a
16-minute film takes about 20 seconds. The script measures the speed factor and reports whether the target was
met (check PV2: WARN, never FAIL, when the machine is slower). Measured on the development machine:

- a 16-minute synthetic film with 160 beats rendered at 61.7x real time, frame-exact (28,800 of 28,800 frames);
- the 1280x720 review profile rendered at 22.9x.

Short films measure lower because FFmpeg start-up dominates.

The preview is not the master. It has no characters, custom 3D, grade, music or effects, and it is never
delivered. Before the render gate the validator requires a complete preview built from the current timeline
(PV1). The owner reviews it, decides what to change, and only then does polish start.

## 7. Polish

After the preview review, the film is finished with the existing tools:

- **Assets as sets:** asset plates, HDRIs and textures inside Lemo-Opuscar scenes.
- **Characters:** the SEX DIARY characters, integrated by the 2D-in-3D rules.
- **Custom 3D:** only for the justified beats.
- **Finishing:** grade, sound design, captions, then the 1920x1080 master (`LEMO_OPUSCAR_WORKFLOW.md`).

Beat-level regeneration (`scripts/beat_regen.py`) still works: changing a beat's `visual_source` makes that beat
stale, and only that beat.

## 8. Checks (validate_project.py)

| id | check | fails when |
| --- | --- | --- |
| AS0 | production mode recorded | WARN only, when `production` is missing |
| AS1 | every asset licence allowed | always, on any rejected or unconfirmed licence |
| AS2 | credits recorded | always, when a required credit is missing |
| AS3 | asset files present and unchanged | always, on a changed file; from the timeline gate, on a missing file |
| AS4 | beats name their visual source | always, on a bad reference; at the render gate, when a beat has none |
| AS5 | custom 3D justified | always |
| PV1 | complete, current first-pass preview | at the render gate (a WARN earlier) |
| PV2 | preview speed factor | never: PASS or WARN |

The asset checks run only when `features.asset_first` is on, and the preview checks only when
`features.fast_first_output` is on. A 3.1 project reports them as NOT RUN and stays valid.

## Limits

- Search quality depends on each provider's own search and metadata. Always look at a candidate before using it.
- Licence data comes from the provider. The skill records it and enforces the policy, but cannot audit the
  uploader's rights.
- Network access is needed to search and download. Offline, use `add-local` with files the owner supplies.
- The 50X speed factor depends on the machine and on FFmpeg. It is measured and reported each run, never assumed.
