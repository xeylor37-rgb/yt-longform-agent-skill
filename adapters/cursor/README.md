# Adapter: Cursor

**Status:** Agent Skills support is documented by Cursor. **This is partly verified.** On 2026-12-16 the official page `cursor.com/docs/skills` redirected off-site and was not fetched; these facts come from search results quoting Cursor's docs.

- Project skills live in `.cursor/skills/`.
- Cursor also reads `~/.claude/skills/` and `~/.codex/skills/`.
- Skills are invoked by typing `/` in Agent chat.
- A global `~/.cursor/skills` folder is reported only by third parties and is unconfirmed.
- `~/.cursor/skills-cursor/` is reserved for Cursor's built-in skills. Never install there.

**On this machine:** Cursor is NOT INSTALLED, so it is not tested.

| item | value |
| --- | --- |
| recommended personal install | `~/.claude/skills/yt-longform/` (a documented compatibility path, shared with Claude Code) |
| project install | `.cursor/skills/yt-longform/` |
| install | `installers/install-universal.ps1 -Agents cursor`. This reuses `~/.claude/skills` and adds nothing if the skill is already there. |
| verify discovery | open Agent chat, type `/` and look for `yt-longform` |
| invoke | `/yt-longform`, or automatically when relevant |
| reload | Cursor discovers skills at startup, so restart Cursor |
| update / uninstall | `-Mode update -Agents cursor` / `uninstall-universal.ps1 -Agents cursor` |

## Capability mapping

Cursor's agent provides a terminal, file edits, and web search where it is enabled.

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
