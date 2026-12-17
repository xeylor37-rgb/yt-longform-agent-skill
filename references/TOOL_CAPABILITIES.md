# Tool capability map

This is part of the `yt-longform` Agent Skill.

The skill names **capabilities**, not tools. At the start of a run:

1. Inspect which tools you actually have.
2. Map each capability below to one of them.
3. For any capability you lack, use the listed fallback and say so.

Never assume an MCP connector, API, GPU, renderer or external service exists.

| capability | needed for | acceptable implementations | if unavailable |
| --- | --- | --- | --- |
| read files | every step | any file-read tool, `cat`/`Get-Content` | ask the user to paste the file |
| write and edit files | plans, shot data, film code | any file-write or edit tool, shell redirection | return the content inline for the user to save |
| run a shell | rendering, FFmpeg, tests | bash, sh, PowerShell, cmd | deliver the commands as text; mark the render "not run" |
| web search and fetch | research, sources, licences | any search or fetch tool, a browser tool | use only user-supplied sources; mark claims `[NEEDS SOURCE]` |
| Node.js ≥ 20 + headless Chromium | Lemo-Opuscar stills and video | a Lemo-Opuscar install (see `LEMO_OPUSCAR_WORKFLOW.md`) | plan and shot data only; report the missing renderer |
| FFmpeg / FFprobe | measuring audio, encoding, verification | FFmpeg 6+ on PATH | report "not verified"; give the commands |
| Python 3 (stdlib) | `scripts/hookscore.py`, `scripts/deadair.py`, `tests/` | any Python 3.9+ | score and check by hand, and label it manual |
| speech-to-text | word alignment, measured pace | faster-whisper, whisper, provider timestamps | ask the user for a transcript or timings; never invent times |
| forced alignment | word-exact timeline and captions (`VO_FIRST_TIMELINE.md`) | any forced aligner run on the audio and the exact script | speech-to-text timestamps, then audio-assisted manual marks; label the method and confidence |
| voice-activity detection | speech regions in the audio analysis | any VAD tool | silence detection (`scripts/analyze_narration.py`), labelled as such |
| image viewing | inspecting stills and reference sheets | any image-read or vision tool | ask the user to review the stills; mark "not visually inspected" |
| text-to-speech | **not used by this skill** | — | narration is generated separately with the user's selected voice |
| publishing to YouTube | **forbidden for SEX DIARY** | — | see `DELIVERY_AND_PUBLISHING.md` |

## Capability status (report it, never assume it)

When the skill reports what it can do, each capability has exactly one status:

| status | meaning |
| --- | --- |
| available | checked in this environment just now (for example `ffmpeg -version` ran) |
| configured | set up by the user (a path, a key name, a library folder), but not exercised in this run |
| unverified | might exist (named in docs or config) but was not checked |
| unavailable | checked and missing: use the fallback |

Each capability is also either **required** for the step being done (the step stops without it) or
**optional** (the step continues with its fallback).

- **The 3.1 layers need nothing new:** only Python 3 and, for audio analysis, FFmpeg.
- **No new providers:** they add no paid service, generation API or model provider.
- **No invented capabilities:** never name an endpoint, model id or API feature that was not verified in this environment.
- **The 3.2 asset layer needs internet access** to search and download from Wikimedia Commons, Openverse and Poly Haven.
  Those are free and keyless, and the agent reports their status like any other capability. Without network access,
  the fallback is `asset_fetch.py add-local` with files the owner supplies. The preview needs FFmpeg 7 or later.
  No paid asset service is required.

## Files the user keeps outside the skill

| file | what it is | where agents usually look |
| --- | --- | --- |
| `voice.md` | narrator voice profile: identity, reference file, measured pace, writing rules | the path the user gives. Common places: `<agent config>/youtube/voice.md`, for example `~/.claude/youtube/voice.md`. A template is in the user's YouTube skill library (`templates/voice.md`). |
| `YOUTUBE_CHANNEL_DEFAULTS.md` | the channel default table | optional; the defaults table in `SKILL.md` has the same values |
| narration audio, script, music, thumbnails | private project media | the project folder the user names; never inside this skill or its repository |

If `voice.md` cannot be found, ask the user for its path or for the narrator reference audio. Never guess voice settings.

## Native skill use and manual use

- **Native skill use:** the agent discovers `SKILL.md` from its skills folder and loads it itself.
- **Manual use:** the user or agent opens `SKILL.md` and follows it.

Both give the same workflow. Only native discovery is listed as "discovered" in `COMPATIBILITY_MATRIX.md`.
