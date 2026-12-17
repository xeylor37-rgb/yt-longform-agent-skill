# Compatibility matrix — yt-longform 3.2.0

## 3.2.0 update (2026-12-17)

3.2 adds files and Python 3 scripts only: asset-first production, free asset download and the 50X preview. Discovery
and invocation are unchanged for every agent. The scripts need Python 3.9+, FFmpeg 7+ for optimisation and the
preview, and network access for downloads. No agent-specific code, API key or model is involved.

The installation status of each agent for this release is recorded in the library's `V3.2.0_INSTALLATION_INVENTORY.md`
and `V3.2.0_FINAL_RELEASE_REPORT.md`, outside the package, so the package's own hashes do not depend on them.

| agent | 3.2 package compatibility | basis |
| --- | --- | --- |
| Claude Code, OpenCode, GitHub Copilot | **PASS** (same skill format as 3.1) | `SKILL.md` frontmatter and size checks pass (`tests/test_skill.py`); install results in the library reports |
| OpenAI Codex, Gemini CLI, Cursor | **NOT RUN** (not installed on this machine) | the adapters document the same scripts; the installer was tested in a temporary home only |

The 3.1.0 results follow unchanged.

## 3.1.0 update (2026-12-17)

3.1 adds files and Python 3 scripts only. Skill discovery and invocation are unchanged for every agent.

| agent | 3.1 status on this machine | evidence |
| --- | --- | --- |
| Claude Code | **PASS** | `~/.claude/skills/yt-longform` is the junction to the canonical package; 99/99 files match the 3.1 manifest |
| OpenCode 2.3.2 | **PASS** | `opencode api skill.list` returns one `yt-longform`, from `~/.claude/skills`, with the 3.1 `SKILL.md` text. No duplicate native copy. |
| GitHub Copilot (VS Code) | **PARTIAL: needs sync** | the separate copy in `~/.copilot/skills/yt-longform` is still 3.0.0 (MISMATCH against the 3.1 manifest). It was deliberately not changed; update with `installers/install-universal.ps1 -Mode update -Agents github-copilot`. Discovery inside VS Code chat is NOT TESTED. |
| OpenAI Codex, Gemini CLI, Cursor | **NOT RUN** (not installed) | installer install and verify of the 3.1 package passed in a temporary home folder only |

The original 3.0.0 results follow unchanged.

## 3.0.0 results

Tested on 2026-12-16, on Windows 11 with PowerShell 5.1 and Git Bash. A result is marked **PASS** only for checks actually performed. **NOT TESTED** means the agent is not installed here, or its discovery could not be checked from the command line.

| Agent | Agent Skills support verified | Install path verified | Skill discovered | Supporting references accessible | Result |
| --- | --- | --- | --- | --- | --- |
| Claude Code | **Yes.** Official docs, code.claude.com/docs/en/skills (fetched). | **Yes.** `~/.claude/skills/yt-longform`, a junction to the canonical package; 64/64 files match the manifest. | **Yes.** The running Claude Code session lists `yt-longform` with the 3.0.0 description and live-reloaded it after the edit. | **Yes.** The session's skill folder is the canonical package. Links and paths are checked by `tests/test_skill.py`. | **PASS** |
| OpenCode 2.3.2 | **Yes.** Official docs, opencode.ai/docs/skills and /v2/docs/skills (fetched). | **Yes.** It reuses `~/.claude/skills/yt-longform` (a compatibility path the docs list and testing confirmed). No duplicate copy was made. | **Yes.** `opencode api skill.list` returns one `yt-longform`, path `~/.claude/skills/yt-longform/SKILL.md`, with the 3.0.0 content. | **Yes.** The listed path is the package folder; all reference files exist there (hash-verified). | **PASS** |
| GitHub Copilot (VS Code 1.147.0) | **Yes.** Official VS Code agent-skills reference (fetched) and GitHub Docs (search). | **Yes.** `~/.copilot/skills/yt-longform` (a copy); 64/64 files match the manifest. | **NOT TESTED.** Discovery shows only in the VS Code chat `/` menu, which can't be checked from the command line. The Copilot CLI is not installed (the `copilot` command is VS Code's shim). | Files present (hash-verified); not checked from inside Copilot. | **INSTALLED — discovery NOT TESTED** |
| OpenAI Codex | **Yes, by search.** OpenAI's docs list `$HOME/.agents/skills`; the official page redirected to learn.chatgpt.com and was not fetched directly. | Installer behaviour tested in a temporary home only. | **NOT TESTED** (not installed: no `codex` command, no `~/.codex`). | — | **NOT INSTALLED / NOT TESTED** |
| Gemini CLI | **Yes.** Official docs, geminicli.com/docs/cli/skills (fetched). | Installer behaviour tested in a temporary home only (`~/.agents/skills`, or `~/.gemini/skills` with `-Native`). | **NOT TESTED** (not installed: no `gemini` command; `~/.gemini` belongs to Google Antigravity). | — | **NOT INSTALLED / NOT TESTED** |
| Cursor | **Partly.** Search results quoting cursor.com/docs/skills; the page redirected off-site and was not fetched. Its global `~/.cursor/skills` path is unconfirmed, so the installer uses the documented `~/.claude/skills`. | Installer behaviour tested in a temporary home only. | **NOT TESTED** (not installed). | — | **NOT INSTALLED / NOT TESTED** |

## Shared-folder map used by the installer

| folder | read by |
| --- | --- |
| `~/.claude/skills` | Claude Code; OpenCode (verified); Cursor (docs); Copilot CLI (docs) |
| `~/.agents/skills` | Codex (docs); Gemini CLI alias (docs); OpenCode (verified); Copilot CLI (docs) |
| `~/.copilot/skills` | GitHub Copilot (VS Code Copilot sessions, Copilot CLI) |
| `~/.config/opencode/skills` | OpenCode only (used with `-Native`) |
| `~/.gemini/skills` | Gemini CLI only (used with `-Native`) |

**Known overlap.** If both `~/.claude/skills` and `~/.agents/skills` hold the skill (for example Claude Code plus Codex), OpenCode and the Copilot CLI see the same ID twice. The content is identical; OpenCode keeps the later source. This is documented in the adapters.

## Manual use (any other agent)

An agent without Agent Skills support can still follow the workflow: point it at `SKILL.md`. That is **manual use**, not native support, and it is not listed as compatible above.
