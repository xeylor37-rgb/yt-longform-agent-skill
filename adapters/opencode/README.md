# Adapter: OpenCode

**Status:** native Agent Skills support. Verified against [opencode.ai/docs/skills](https://opencode.ai/docs/skills) (fetched 2026-12-16).

**On this machine:** OpenCode v2.3.2 is installed.

**Measured behaviour of v2.3.2 (2026-12-16):** `opencode api skill.list`, answered by the background service, listed `yt-longform` together with the skills in `~/.claude/skills` and `~/.agents/skills`. That confirms the documented compatibility paths.

`opencode api --standalone skill.list` can answer before discovery has finished, and then shows only the built-in skills. Do not use it as a discovery check.

| item | value |
| --- | --- |
| native personal location | `~/.config/opencode/skills/yt-longform/SKILL.md` |
| compatibility locations it also scans | `~/.claude/skills/`, `~/.agents/skills/` (personal); `.claude/skills/`, `.agents/skills/` (project). Project `.opencode/skills/` is searched upward from the working directory. Verified for the personal paths on v2.3.2. |
| precedence (docs) | when two sources register the same skill ID, the later one wins: built-in, then `.claude`, then `.agents`, then `~/.config/opencode`, then project `.opencode`, then config |
| skill ID | taken from the folder name (`yt-longform`) |
| install | `installers/install-universal.ps1 -Agents opencode`. If the skill is already in `~/.claude/skills` or `~/.agents/skills`, OpenCode uses that copy and no duplicate is made. Otherwise it goes in `~/.config/opencode/skills/yt-longform`. Use `-Native` to force the native folder. |
| verify discovery | `opencode api skill.list` (through the background service) returns discovered skills with their `path`. In Git Bash, set `MSYS_NO_PATHCONV=1`. |
| invoke | the model calls the `skill` tool with `{"id":"yt-longform"}`; you can also type `@yt-longform` |
| permissions | add `{"action":"skill","resource":"yt-longform","effect":"allow"}` to the config if skills are set to `ask` |
| reload | start a new session after installing |
| opt-out of compatibility paths | `OPENCODE_DISABLE_EXTERNAL_SKILLS=1` stops OpenCode reading `.claude` and `.agents`. If you set it, install with `-Native`. |
| update / uninstall | `-Mode update -Agents opencode` / `uninstall-universal.ps1 -Agents opencode` |

## Capability mapping

| capability | OpenCode |
| --- | --- |
| shell | the bash tool (on Windows the configured shell, for example PowerShell) |
| files | read, write and edit tools |
| web | webfetch |

## Model note

OpenCode can run any configured model provider. The skill is model-agnostic: nothing in it depends on the model you choose.

## yt-longform 3.1 production layers

- **Discovery and invocation are unchanged.** 3.1 is the same skill folder and `SKILL.md`, so install, discover and invoke it as above.
- **The new layers are plain files and Python 3 scripts.** They are the visual anchor system, beat-based storytelling and the VO-first timeline, run with this agent's shell (see "Capability mapping"):
  - `python3 scripts/validate_project.py <project> --gate plan|timeline|render`;
  - `python3 scripts/analyze_narration.py` (needs FFmpeg);
  - `python3 scripts/build_timeline.py`, `scripts/anchors.py`, `scripts/beat_regen.py` and `scripts/init_project.py`.
  On Windows, use `python` if `python3` is not on PATH.
- **No model or provider dependency.** No API key and no text-to-speech is needed. The agent never generates or replaces narration.
- **Without a shell,** the agent can still write the JSON files by hand from `schemas/` and `examples/production_project_example/`, but the gates are then NOT RUN, not passed.

## yt-longform 3.2 asset-first production

- **Same skill, same discovery and invocation.** 3.2 changes the default production method, not the installation.
- **The new layers are Python 3 scripts,** run with this agent's shell:
  - `python3 scripts/new_episode.py` (episode folder);
  - `scripts/asset_fetch.py` (free asset search and download from Wikimedia Commons, Openverse and Poly Haven, with licence checks and credits);
  - `scripts/asset_optimize.py` and `scripts/build_preview.py` (the 50X first-pass preview). These two need FFmpeg.
- **Network access:** the agent needs it to download assets. Without it, `asset_fetch.py add-local` registers files the owner supplies.
- **No new accounts.** No API key, model or paid provider is required.

**Publishing rule (unchanged by this adapter):** the agent never uploads, schedules or publishes SEX DIARY videos. The owner does all YouTube publishing manually.
