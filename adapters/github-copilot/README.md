# Adapter: GitHub Copilot (VS Code agent mode, Copilot CLI)

**Status:** native Agent Skills support. Verified against the VS Code reference ([code.visualstudio.com/docs/agents/reference/agent-skills-reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference), fetched 2026-12-16) and GitHub Docs (search, 2026-12-16).

**On this machine:**

- VS Code 1.147.0 is installed.
- The `copilot` command on PATH is a VS Code shim; the Copilot CLI itself is not installed.
- `~/.copilot` exists.

| item | value |
| --- | --- |
| personal location (Copilot sessions) | `~/.copilot/skills/yt-longform/SKILL.md` |
| project location | `.github/skills/yt-longform/` (`.claude/skills` and `.agents/skills` are also accepted) |
| Copilot CLI personal locations | `~/.copilot/skills`, `~/.claude/skills`, `~/.agents/skills` |
| install | `installers/install-universal.ps1 -Agents github-copilot` → `~/.copilot/skills/yt-longform` |
| settings | none needed for basic skills. `github.copilot.chat.skillTool.enabled` is only for `context: fork`, which this skill does not use. |
| verify discovery | start a **new** chat in agent mode, type `/`, and `yt-longform` should be listed |
| invoke | `/yt-longform <request>`, or automatically when the task matches the description |
| reload | start a fresh chat. Restart VS Code if the skill is still missing. |
| update / uninstall | `-Mode update -Agents github-copilot` / `uninstall-universal.ps1 -Agents github-copilot` |

## Capability mapping

| capability | Copilot (VS Code) |
| --- | --- |
| shell | the terminal tool (runInTerminal) |
| files | file read and edit tools |
| web | fetch |

## Limitations

- An invalid `name` makes the skill fail to load silently. The tests check the name.
- The Copilot CLI also reads `~/.claude/skills` and `~/.agents/skills`. If the skill exists there too, the CLI may show it twice, with identical content.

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
