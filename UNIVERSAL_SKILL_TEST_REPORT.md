# Universal skill test report — yt-longform 3.2.0

## 3.2.0 results (2026-12-17)

**Run by:** Claude Opus 5.5 in Claude Code, on Windows 11 with Python 3 and FFmpeg 9.0.1. The skill has no model-specific content.

| test | result |
| --- | --- |
| `python tests/test_skill.py`: the 61 checks from 3.1, unchanged, plus 14 new 3.2 checks | **PASS**, 75/75 |
| `python tests/test_v31.py`: 67 tests for the 3.1 layers, unchanged | **PASS**, 67/67, 0 skipped |
| `python tests/test_v32.py`: 34 tests (licence policy, schemas, episode folders, fetch with canned responses, AS and PV checks, backward compatibility, FFmpeg integration) | **PASS**, 32/32 offline with 2 skipped; with `YTL_NETWORK_TESTS=1`, **PASS** 34/34 including live search and download from Wikimedia Commons, Openverse and Poly Haven |
| `python tests/test_skill.py --render`: Lemo-Opuscar character consistency render, 5 stills | **PASS**, 76/76 |
| SSIM of the new stills against `expected_output/` | 0.9896, 0.9885, 0.9910, 0.9946, 0.9948. Identical to 3.0.0 and 3.1.0, so the character system is unchanged. |
| Manual end-to-end run: an episode with a test-tone narration, owner-supplied test images, a live Openverse CC BY image, a live Commons CC BY video and a live Poly Haven CC0 texture; then optimise, timeline, preview and validate | **PASS**: 885/885 frames; narration unchanged; AS1–AS5 and PV1 PASS; a CC BY-NC file refused |
| 50X preview benchmark: a synthetic 16-minute film, 160 beats, image and video assets | **PASS**: 28,800/28,800 frames in 15.6 s, **61.7x real time** (50x profile, 640x360). The review profile (1280x720) measured 22.9x. |

**Not tested:** a full SEX DIARY episode built from real narration (none was supplied for this release); Openverse
and Commons search quality beyond the queries above.

The 3.1.0 report follows unchanged.

## 3.1.0 results (2026-12-17)

**Run by:** Claude Opus 5.5 in Claude Code. The skill has no model-specific content. Full detail is in the library's `V3.1.0_UPGRADE_REPORT.md`.

| test | result |
| --- | --- |
| `python tests/test_skill.py`: the original 43 checks, plus 18 new | **PASS**, 61/61 |
| `python tests/test_v31.py`: 67 unit and integration tests (visual anchor, beats, VO-first timeline, backward compatibility), including 2 with FFmpeg-generated test-tone audio | **PASS**, 67/67, 0 skipped |
| `python tests/test_skill.py --render`: Lemo-Opuscar character consistency render, 5 stills | **PASS**, 62/62 |
| SSIM of the new stills against `expected_output/` | 0.9896, 0.9885, 0.9910, 0.9946, 0.9948. Identical to 3.0.0, so the character system is unchanged. |
| PowerShell installer, temporary home, all 6 agents: install, then verify | **PASS**: 3 destinations, 99/99 files each |
| POSIX `install-universal.sh`, temporary home: install, then verify | **PASS** |
| Real installs | Claude Code **PASS**; OpenCode **PASS**; GitHub Copilot copy **MISMATCH** (still 3.0.0, not updated on purpose) |

The 3.0.0 report follows unchanged.

# Universal skill test report — yt-longform 3.0.0

**Date:** 2026-12-16
**Machine:** Windows 11, Git Bash plus PowerShell 5.1, Python 3, Node v24.22.2, FFmpeg 9.0.1, Lemo-Opuscar library `439b98a`.
**Source:** canonical package `youtube-agent-skills/yt-longform`, built from yt-longform 2.0.0 (local commit `0419e716ff971bc4b176e5693e532949f635aa73`).
**Model note:** these tests were run by Claude (Opus 5.5) in Claude Code. The requested DeepSeek V4.1 Flash-1214 model was not available in this session. The skill contains nothing model-specific.

## 1. Static validation — `python tests/test_skill.py`

```text
PASS  frontmatter present                                                                 
PASS  name: 1-64 chars, a-z0-9 and single hyphens, no edge hyphen                         yt-longform
PASS  name matches directory (installed copies are named yt-longform)                     yt-longform
PASS  description 1-1024 chars                                                            279 chars
PASS  compatibility <= 500 chars                                                          158 chars
PASS  metadata is a string map                                                            
PASS  only specification fields                                                           
PASS  SKILL.md under 500 lines                                                            227 lines
PASS  VERSION matches metadata.version                                                    3.0.0
PASS  all relative markdown links resolve                                                 
PASS  backticked package paths exist                                                      
PASS  14 character sheets present                                                         
PASS  cast.js defines all 14 ids                                                          
PASS  10 expressions in rig                                                               10
PASS  16 poses in rig                                                                     16
PASS  exists: references/CHARACTER_DESIGN_BIBLE.md                                        
PASS  exists: character_system/rig/three_actor.js                                         
PASS  exists: character_system/animation_rules/2D_IN_3D_INTEGRATION.md                    
PASS  exists: character_system/expressions/EXPRESSIONS.md                                 
PASS  exists: character_system/poses/POSES_AND_ACTIONS.md                                 
PASS  exists: character_system/costumes/COSTUME_RULES.md                                  
PASS  exists: character_system/color_guide/COLOR_GUIDE.md                                 
PASS  exists: examples/character_scene_examples/consistency_test/index.html               
PASS  exists: assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png  
PASS  rig JavaScript parses (node --check)                                                
PASS  scene_cast_example.json parses                                                      
PASS  Narrator forbids headphones in cast.js                                              
PASS  rig never draws headphones                                                          
PASS  Astrologer uses ear studs, not ear-discs                                            
PASS  bible: Vatsyayana is a reconstruction                                               
PASS  bible: style-panel hat excluded                                                     
PASS  bible: adults, fully clothed                                                        
PASS  Lemo-Opuscar doc names official repo and is not redistributed                       
PASS  no Lemo-Opuscar source bundled                                                      
PASS  no private absolute paths or personal data                                          
PASS  no agent-specific commands in SKILL.md or references                                
PASS  no secrets, tokens or signed URLs                                                   
PASS  no video or audio files                                                             
PASS  files match SHA256_MANIFEST.txt                                                     changed:[] unlisted:[] missing:[]
PASS  no-publishing rule present in SKILL, README, delivery doc and every adapter         
PASS  no automated publishing step enabled                                                
PASS  scripts/hookscore.py runs                                                           
PASS  scripts/deadair.py runs                                                             

43 checks: 43 pass, 0 fail, 0 skip
```

These checks cover requested items 1–12:

- frontmatter against the Agent Skills specification;
- the name matching the folder name;
- description length and required fields;
- internal links;
- character assets and scripts;
- Lemo-Opuscar references;
- hard-coded private paths;
- agent-specific commands in the core;
- the bundled scripts;
- secrets and private data;
- the manifest;
- the no-publishing policy.

## 2. Render test — `python tests/test_skill.py --render`

- **Result:** PASS. It ran Lemo-Opuscar's `still.mjs` on `examples/character_scene_examples/consistency_test` and rendered 5 stills.
- **Comparison:** each new still was compared with `expected_output/` using SSIM (the new still scaled to 1280 px). The differences come from JPEG recompression; no visual change.

| still | SSIM |
| --- | --- |
| 01 cast line-up | 0.9896 |
| 02 expressions | 0.9885 |
| 03 poses | 0.9910 |
| 04 2D-in-3D (a) | 0.9946 |
| 05 2D-in-3D (b) | 0.9948 |

## 3. Installer tests

**PowerShell, in a temporary home (`-HomeDir`), every agent selected:**

- one copy each in `.claude/skills` (Claude Code, OpenCode, Cursor), `.agents/skills` (Codex, Gemini CLI) and `.copilot/skills` (Copilot);
- each copy verified 64/64 files;
- a re-run reported **UP TO DATE**;
- a locally edited copy was **SKIPPED** and not overwritten, and `verify` reported **MISMATCH**;
- `-Force` backed up the edited copy, then replaced it;
- uninstall made a backup;
- `-Link` created a junction, and uninstall removed only the link (the canonical package was untouched);
- removing a folder another detected agent still uses was refused (**KEPT**) without `-Force`.

**POSIX sh, in a temporary home** (`install`, `verify`, `update` on a modified copy, `--force`, `uninstall`):

- the same behaviour, including the shared `.agents/skills` folder handled once.

**Bugs found and fixed during testing:**

1. The `-Link` switch was overwritten by a loop variable; PowerShell names are case-insensitive.
2. A single reused folder was unwrapped to a string, giving a relative `C\yt-longform` destination.
   - The stray copy it created inside the package was deleted.
   - The installer now refuses any relative destination.

## 4. Real installation on this machine

| agent (detected) | destination | mode | verification |
| --- | --- | --- | --- |
| Claude Code | `~/.claude/skills/yt-longform` | existing junction to the canonical package, kept | 64/64 OK |
| OpenCode 2.3.2 | reuses `~/.claude/skills/yt-longform` | shared | 64/64 OK; `opencode api skill.list` shows one `yt-longform` with 3.0.0 content |
| GitHub Copilot (VS Code 1.147.0) | `~/.copilot/skills/yt-longform` | copy | 64/64 OK |
| Codex, Gemini CLI, Cursor | — | not installed on this machine, so skipped | — |

**One correction during the run.** OpenCode briefly had a second copy in `~/.config/opencode/skills`. It was installed because a `--standalone` discovery query answered before scanning finished. Once the background service showed that OpenCode reads `~/.claude/skills`, that copy was backed up and removed, and the installer was corrected so there is no duplicate ID.

**Backups** are in `~/.yt-longform-backups/<timestamp>/`.

## 5. Not tested

- GitHub Copilot discovery inside VS Code chat. It needs the interactive `/` menu.
- Codex, Gemini CLI and Cursor. They are not installed here.
- A full episode render. Not needed; the character consistency render ran instead.

## 6. Policy

The rule that the agent never uploads, schedules or publishes SEX DIARY videos is present in:

- `SKILL.md`;
- `README.md`;
- `references/DELIVERY_AND_PUBLISHING.md`;
- all six adapters.

No automated publishing step remains; the tests check both.
