# Adapter: Gemini CLI

**Status:** native Agent Skills support. Verified against [geminicli.com/docs/cli/skills](https://geminicli.com/docs/cli/skills/) (fetched 2026-12-16).

**On this machine:** Gemini CLI is NOT INSTALLED (no `gemini` on PATH), so it is not tested. The existing `~/.gemini` folder belongs to Google Antigravity, not Gemini CLI, and the installer does not treat it as Gemini CLI.

| item | value |
| --- | --- |
| personal location | `~/.gemini/skills/yt-longform/`, or the alias `~/.agents/skills/yt-longform/` |
| project location | `.gemini/skills/`, or the alias `.agents/skills/` (`.agents` wins within a tier, and workspace beats user) |
| install | `installers/install-universal.ps1 -Agents gemini-cli`. This uses the shared `~/.agents/skills`, so Codex sees the same copy. Pass `-Native` for `~/.gemini/skills`. Alternatively: `gemini skills install <git-url> --consent`. |
| verify discovery | `gemini skills list --all`, or `/skills list` in a session |
| invoke | the model calls `activate_skill` when the task matches, and you confirm the consent prompt |
| reload | `/skills reload` |
| update / uninstall | `-Mode update -Agents gemini-cli`; `gemini skills uninstall yt-longform` or `uninstall-universal.ps1 -Agents gemini-cli` |

## Capability mapping

| capability | Gemini CLI |
| --- | --- |
| shell | run_shell_command |
| files | read_file, write_file, replace |
| web | google_web_search, web_fetch |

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
