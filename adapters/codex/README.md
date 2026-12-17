# Adapter: OpenAI Codex (CLI, IDE extension, app)

**Status:** native Agent Skills support. Paths come from OpenAI's skills documentation (search of developers.openai.com/codex/skills and learn.chatgpt.com/docs/build-skills, 2026-12-16). The official page now redirects to learn.chatgpt.com and was not fetched directly. One older OpenAI page still mentions `~/.codex/skills`: treat that as legacy and prefer `~/.agents/skills`.

**On this machine:** Codex is NOT INSTALLED (no `codex` on PATH, no `~/.codex`), so it is not tested.

| item | value |
| --- | --- |
| personal location | `~/.agents/skills/yt-longform/SKILL.md` |
| project location | `.agents/skills/yt-longform/` in any directory from the working directory up to the repository root |
| install | `installers/install-universal.ps1 -Agents codex` |
| verify discovery | start Codex and list skills (`/skills`), or mention the skill (`$yt-longform`) |
| invoke | explicitly with `$yt-longform`, or implicitly when the task matches the description |
| reload | restart Codex after installing or updating |
| disable without deleting | a `[[skills.config]]` entry in `~/.codex/config.toml` |
| update / uninstall | `-Mode update -Agents codex` / `uninstall-universal.ps1 -Agents codex` |

## Capability mapping

| capability | Codex tool |
| --- | --- |
| shell | the sandboxed shell. Rendering needs network-free local access to the Lemo-Opuscar folder, and it may need sandbox approval to write outside the workspace. |
| files | Codex's file edits (apply_patch) |
| web | web search, when enabled |

## Limitations

- `~/.agents/skills` is also read by Gemini CLI, Copilot CLI (per their docs) and OpenCode (verified). One copy serves all of them; the installer avoids duplicate copies of the same skill.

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
