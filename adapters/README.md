# Platform adapters

The skill itself (`SKILL.md`, `references/`, `character_system/`, `scripts/`, `examples/`, `assets/`) is the same for every agent. Adapters only document where each agent discovers skills, how to invoke and reload them, and which tool provides each capability in `references/TOOL_CAPABILITIES.md`.

| agent | adapter | discovery location used by the installer |
| --- | --- | --- |
| Claude Code | [claude-code](claude-code/README.md) | `~/.claude/skills` |
| OpenAI Codex | [codex](codex/README.md) | `~/.agents/skills` |
| OpenCode | [opencode](opencode/README.md) | reuses `~/.claude/skills` or `~/.agents/skills` (both verified on v2.3.2), otherwise `~/.config/opencode/skills` |
| Gemini CLI | [gemini-cli](gemini-cli/README.md) | `~/.agents/skills` (alias), or `~/.gemini/skills` with `-Native` |
| Cursor | [cursor](cursor/README.md) | reuses `~/.claude/skills` |
| GitHub Copilot | [github-copilot](github-copilot/README.md) | `~/.copilot/skills` |

## Adding another agent

1. **Confirm it supports Agent Skills.** It must read a folder containing `SKILL.md` with `name` and `description` frontmatter. Use its official documentation; reading Markdown on request is **not** skill support.
2. **Record its personal and project skill folders,** and which shared folders it also scans (`~/.agents/skills`, `~/.claude/skills`).
3. **Add a row to the `$Agents` table** in `installers/install-universal.ps1` (and `install-universal.sh`): id, detection, native folder, scanned folders.
4. **Write `adapters/<id>/README.md`** with the same sections as the others, including the publishing rule.
5. **Install, check discovery in the agent itself,** and record the result in `COMPATIBILITY_MATRIX.md`. Mark it NOT TESTED until you have.

If an agent cannot discover skills natively, it can still follow the skill manually: point it at `SKILL.md`. Record that as **manual use, not native support**.

**Version 3.1** adds project data layers (visual anchors, beats, VO-first timeline) that every adapter runs the same way: plain files plus Python 3 scripts through the agent's shell. Discovery and invocation did not change, and no adapter needs a particular model or provider.
**Version 3.2** makes production asset-first (free, licence-checked assets and a fast first-pass preview). Every adapter
runs it the same way, through the same scripts. It needs network access to download assets and FFmpeg for the preview,
and adds no API key or provider.

The publishing rule is the same in every adapter: the agent never uploads, schedules or publishes SEX DIARY videos.
