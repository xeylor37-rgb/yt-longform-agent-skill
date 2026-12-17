# Adapter: Claude Code

**Status:** native Agent Skills support. Verified against the official docs ([code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills), read 2026-12-16).

| item | value |
| --- | --- |
| personal location | `~/.claude/skills/yt-longform/SKILL.md` |
| project location | `.claude/skills/yt-longform/SKILL.md` (commit it with the project) |
| other agents that also read `~/.claude/skills` | OpenCode (compatibility path), Cursor (per its docs), GitHub Copilot CLI |
| install | `installers/install-universal.ps1 -Agents claude-code` (or `.sh`). This copies the canonical package, or keeps an existing link that points to it. |
| verify discovery | in a session, run `/skills` or ask "What skills are available?"; `claude --debug` lists the loaded skill names |
| invoke | `/yt-longform`, or describe a long-form documentary task and Claude loads the skill itself |
| reload | skill folders are watched and changes load in the current session. If the skill doesn't appear, run `/reload-skills` or start a new session. |
| update / uninstall | `install-universal.ps1 -Mode update -Agents claude-code` / `uninstall-universal.ps1 -Agents claude-code` |

## Capability mapping

| capability | Claude Code tool |
| --- | --- |
| read / write / edit files | Read, Write, Edit |
| shell | Bash or PowerShell tool |
| web | WebSearch, WebFetch |
| image inspection | Read on .png/.jpg |
| Lemo-Opuscar | the library's shell commands; the optional `lemo-opuscar` plugin is not required |

## Limitations

- Permission prompts may block shell renders until the user allows them.
- MCP connectors that publish to YouTube must not be used for SEX DIARY videos.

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
