#!/usr/bin/env python3
"""Portable validation for the yt-longform Agent Skill (Python 3.9+, stdlib only).
Usage: python3 tests/test_skill.py [skill_dir] [--render]   (--render also runs the Lemo-Opuscar consistency test)
Each check prints PASS / FAIL / SKIP; exit code 1 if any FAIL."""
import hashlib, json, os, re, shutil, subprocess, sys

ROOT = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith("--")), os.path.join(os.path.dirname(__file__), "..")))
RESULTS = []

def check(name, ok, detail=""):
    RESULTS.append((name, "PASS" if ok is True else ("SKIP" if ok is None else "FAIL"), detail))

def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()

def all_files():
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in {".git", "__pycache__", "out", "node_modules"}]
        for f in fs:
            yield os.path.join(d, f)

# ---- 1-3. frontmatter (Agent Skills specification: agentskills.io/specification) ----
def parse_frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    fm, key = {}, None
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z0-9_-]+:", line):
            key, _, val = line.partition(":")
            key = key.strip(); val = val.strip()
            fm[key] = {} if val == "" else val.strip('"').strip("'")
        elif key and line.startswith("  ") and isinstance(fm.get(key), dict):
            k, _, v = line.strip().partition(":")
            fm[key][k.strip()] = v.strip().strip('"')
        elif key and line.startswith("  "):
            fm[key] = (fm[key] + " " + line.strip()).strip()
    return fm

skill = read("SKILL.md")
fm = parse_frontmatter(skill)
check("frontmatter present", fm is not None)
fm = fm or {}
name, desc = fm.get("name", ""), fm.get("description", "")
check("name: 1-64 chars, a-z0-9 and single hyphens, no edge hyphen",
      bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name)) and 1 <= len(name) <= 64, name)
check("name matches directory (installed copies are named yt-longform)",
      name == "yt-longform" and (os.path.basename(ROOT) == name or os.path.isfile(os.path.join(ROOT, "VERSION"))), os.path.basename(ROOT))
check("description 1-1024 chars", 1 <= len(desc) <= 1024, f"{len(desc)} chars")
check("compatibility <= 500 chars", len(fm.get("compatibility", "")) <= 500, f"{len(fm.get('compatibility', ''))} chars")
check("metadata is a string map", isinstance(fm.get("metadata", {}), dict))
allowed = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
check("only specification fields", set(fm) <= allowed, ",".join(sorted(set(fm) - allowed)))
check("SKILL.md under 500 lines", skill.count("\n") < 500, f"{skill.count(chr(10))} lines")
check("VERSION matches metadata.version", read("VERSION").strip() == fm.get("metadata", {}).get("version"), read("VERSION").strip())

# ---- 4. internal links ----
broken = []
for p in all_files():
    if not p.endswith(".md"):
        continue
    text = open(p, encoding="utf-8").read()
    for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text):
        if re.match(r"^[a-z]+:", target):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), target))):
            broken.append(f"{os.path.relpath(p, ROOT)} -> {target}")
check("all relative markdown links resolve", not broken, "; ".join(broken[:8]))

# backticked package paths mentioned in SKILL.md and references must exist
missing = []
for rel in ["SKILL.md"] + ["references/" + f for f in os.listdir(os.path.join(ROOT, "references"))]:
    for path in re.findall(r"`((?:references|character_system|examples|scripts|assets|tests|adapters|installers|schemas)/[^`*<>\s]+)`", read(rel)):
        if not os.path.exists(os.path.join(ROOT, path.rstrip("/"))):
            missing.append(f"{rel}: {path}")
check("backticked package paths exist", not missing, "; ".join(missing[:8]))

# ---- 5. character system ----
core = ["narrator", "vatsyayana", "king", "queen", "courtesan", "householder", "student"]
support = ["pandit", "vaidya", "jyotishi", "sakha", "sakhi", "pati", "patni"]
miss = [c for c in core if not os.path.isfile(os.path.join(ROOT, "character_system/core_characters", c + ".md"))]
miss += [c for c in support if not os.path.isfile(os.path.join(ROOT, "character_system/supporting_characters", c + ".md"))]
check("14 character sheets present", not miss, ",".join(miss))
cast = read("character_system/rig/cast.js")
check("cast.js defines all 14 ids", all(re.search(rf"\b{c}: \{{", cast) for c in core + support))
rig = read("character_system/rig/chibi_rig.js")
expr = re.search(r"EXPRESSIONS = \{(.*?)\n\};", rig, re.S).group(1)
poses = re.search(r"POSES = \{(.*?)\n\};", rig, re.S).group(1)
n_expr = len(re.findall(r"^\s{2}(\w+):", expr, re.M)); n_pose = len(re.findall(r"^\s{2}(\w+):", poses, re.M))
check("10 expressions in rig", n_expr == 10, str(n_expr))
check("16 poses in rig", n_pose == 16, str(n_pose))
for f in ["references/CHARACTER_DESIGN_BIBLE.md", "character_system/rig/three_actor.js",
          "character_system/animation_rules/2D_IN_3D_INTEGRATION.md", "character_system/expressions/EXPRESSIONS.md",
          "character_system/poses/POSES_AND_ACTIONS.md", "character_system/costumes/COSTUME_RULES.md",
          "character_system/color_guide/COLOR_GUIDE.md", "examples/character_scene_examples/consistency_test/index.html",
          "assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png"]:
    check(f"exists: {f}", os.path.isfile(os.path.join(ROOT, f)))
node = shutil.which("node")
if node:
    bad = [f for f in ["cast.js", "chibi_rig.js", "three_actor.js"]
           if subprocess.run([node, "--check", os.path.join(ROOT, "character_system/rig", f)], capture_output=True).returncode]
    check("rig JavaScript parses (node --check)", not bad, ",".join(bad))
    try:
        json.loads(read("examples/character_scene_examples/scene_cast_example.json")); check("scene_cast_example.json parses", True)
    except ValueError as e:
        check("scene_cast_example.json parses", False, str(e))
else:
    check("rig JavaScript parses (node --check)", None, "node not on PATH")

# ---- mandatory character rules ----
check("Narrator forbids headphones in cast.js", "forbidden: ['headphones', 'headset'" in cast)
check("rig never draws headphones", not re.search(r"headphone|headset|earbud", rig, re.I))
check("Astrologer uses ear studs, not ear-discs", "small gold ear studs" in cast)
bible = read("references/CHARACTER_DESIGN_BIBLE.md")
check("bible: Vatsyayana is a reconstruction", "ARTISTIC RECONSTRUCTION — NOT A PORTRAIT" in bible)
check("bible: style-panel hat excluded", "hat with a red crown is not used" in bible)
check("bible: adults, fully clothed", "Adults only. Fully clothed." in bible)

# ---- 6-8. Lemo-Opuscar references, private paths, tool-specific commands in the core ----
lemo = read("references/LEMO_OPUSCAR_WORKFLOW.md")
check("Lemo-Opuscar doc names official repo and is not redistributed",
      "github.com/lemomo-ai/lemo-opuscar" in lemo and "does **not** copy or redistribute" in lemo)
check("no Lemo-Opuscar source bundled", not any("lemo-opuscar" in p.lower() and p.endswith((".mjs", ".sh"))
                                                 for p in all_files() if "/adapters/" not in p.replace(os.sep, "/")))
private = []
pat = re.compile(r"[A-Z]:\\(?:nayem|Users)|[A-Z]:/(?:nayem|Users)|/h/nayem|saklain|@gmail\.com", re.I)
for p in all_files():
    if p.endswith((".png", ".jpg")) or os.path.basename(p) in {"SHA256_MANIFEST.txt", "test_skill.py"}:
        continue
    if pat.search(open(p, encoding="utf-8", errors="ignore").read()):
        private.append(os.path.relpath(p, ROOT))
check("no private absolute paths or personal data", not private, ",".join(private))
core_text = skill + "".join(read("references/" + f) for f in os.listdir(os.path.join(ROOT, "references")))
tool_specific = [t for t in ["~/.claude/skills", "mcp__", "Composio", "/reload-skills", "@skill", "activate_skill",
                             "claude plugin", "opencode.json", "Claude Code", "OpenCode", "Codex", "Gemini CLI", "Copilot", "Cursor"]
                 if t in core_text]
check("no agent-specific commands in SKILL.md or references", not tool_specific, ",".join(tool_specific))

# ---- 10. secrets ----
secret_re = re.compile(r"(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}"
                       r"|xox[abp]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|[?&](X-Amz-Signature|sig|token)=[A-Za-z0-9%]{16,})")
hits = [os.path.relpath(p, ROOT) for p in all_files() if not p.endswith((".png", ".jpg"))
        and os.path.basename(p) != "test_skill.py" and secret_re.search(open(p, encoding="utf-8", errors="ignore").read())]
check("no secrets, tokens or signed URLs", not hits, ",".join(hits))
media = [os.path.relpath(p, ROOT) for p in all_files() if p.lower().endswith((".mp4", ".mov", ".mkv", ".wav", ".mp3", ".m4a", ".flac"))]
check("no video or audio files", not media, ",".join(media))

# ---- 11. manifest ----
man = os.path.join(ROOT, "SHA256_MANIFEST.txt")
if os.path.isfile(man):
    bad, listed = [], set()
    for line in open(man, encoding="utf-8"):
        h, rel = line.rstrip("\n").split("  ", 1); listed.add(rel)
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != h:
            bad.append(rel)
    actual = {os.path.relpath(p, ROOT).replace(os.sep, "/") for p in all_files()} - {"SHA256_MANIFEST.txt", ".yt-longform-install.json"}
    actual = {a for a in actual if not a.endswith(".pyc")}
    check("files match SHA256_MANIFEST.txt", not bad and actual == listed,
          f"changed:{bad[:5]} unlisted:{sorted(actual - listed)[:5]} missing:{sorted(listed - actual)[:5]}")
else:
    check("files match SHA256_MANIFEST.txt", False, "manifest missing")

# ---- 12. no-publishing policy everywhere ----
policy_files = ["SKILL.md", "README.md", "references/DELIVERY_AND_PUBLISHING.md"] + \
               [f"adapters/{a}/README.md" for a in ["claude-code", "codex", "opencode", "gemini-cli", "cursor", "github-copilot"]]
weak = [f for f in policy_files if not os.path.isfile(os.path.join(ROOT, f)) or
        not re.search(r"never (upload|uploads), schedul\w*,? (or|and) publish", read(f), re.I)]
check("no-publishing rule present in SKILL, README, delivery doc and every adapter", not weak, ",".join(weak))
enabling = [f for f in policy_files if os.path.isfile(os.path.join(ROOT, f))
            and re.search(r"(private upload|schedule at the exact time|youtube_upload|videos\.insert)", read(f), re.I)]
check("no automated publishing step enabled", not enabling, ",".join(enabling))

# ---- scripts ----
py = sys.executable
r = subprocess.run([py, os.path.join(ROOT, "scripts", "hookscore.py"), "--help"], capture_output=True, text=True)
check("scripts/hookscore.py runs", r.returncode in (0, 1, 2) and "Traceback" not in r.stderr, r.stderr[-200:])
r = subprocess.run([py, os.path.join(ROOT, "scripts", "deadair.py"), "--help"], capture_output=True, text=True)
check("scripts/deadair.py runs", r.returncode in (0, 1, 2) and "Traceback" not in r.stderr, r.stderr[-200:])

# ---- 3.1: schemas, references, scripts and their unit/integration tests ----
schemas = ["project", "visual_style", "anchors", "beat", "beat_manifest", "audio_analysis", "alignment", "timeline"]
bad = []
for n in schemas:
    try:
        json.loads(read(f"schemas/{n}.schema.json"))
    except (OSError, ValueError) as e:
        bad.append(f"{n}: {e}")
check("3.1 schemas present and parse (8)", not bad, "; ".join(bad))
for f in ["references/VISUAL_ANCHOR_SYSTEM.md", "references/BEAT_STORYTELLING.md", "references/VO_FIRST_TIMELINE.md",
          "references/VOX_TECHNIQUE_ADOPTION_ANALYSIS.md", "scripts/validate_project.py", "scripts/build_timeline.py",
          "scripts/analyze_narration.py", "scripts/init_project.py", "scripts/anchors.py", "scripts/beat_regen.py",
          "scripts/ytl_project.py", "examples/production_project_example/project.json", "tests/test_v31.py"]:
    check(f"exists: {f}", os.path.isfile(os.path.join(ROOT, f)))
check("original-narration policy stated in SKILL.md",
      bool(re.search(r"Never replace the narrator", skill)) and "never generates, clones, substitutes or alters" in skill)
narr_bad = [f for f in ["SKILL.md"] + ["references/" + x for x in os.listdir(os.path.join(ROOT, "references"))]
            if re.search(r"(?i)generate (the )?narration with (tts|text-to-speech)|use (a )?tts (voice|track) as (the )?narration", read(f))]
check("no narration-synthesis instruction in SKILL.md or references", not narr_bad, ",".join(narr_bad))
r = subprocess.run([py, os.path.join(ROOT, "tests", "test_v31.py")], capture_output=True, text=True)
tail = (r.stderr.strip().splitlines() or [""])
ran = next((l for l in tail if l.startswith("Ran ")), "")
skipped = re.search(r"skipped=(\d+)", r.stderr)
check("3.1 unit and integration tests (tests/test_v31.py)", r.returncode == 0,
      f"{ran}; {tail[-1]}" + (f" ({skipped.group(1)} skipped: FFmpeg missing)" if skipped else ""))
r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "validate_project.py"),
                    os.path.join(ROOT, "examples", "production_project_example")], capture_output=True, text=True)
check("example project passes the plan gate", r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:])

# ---- 3.2: asset-first production ----
try:
    json.loads(read("schemas/asset_manifest.schema.json")); check("3.2 asset manifest schema parses", True)
except (OSError, ValueError) as e:
    check("3.2 asset manifest schema parses", False, str(e))
for f in ["references/ASSET_FIRST_PRODUCTION.md", "scripts/new_episode.py", "scripts/asset_fetch.py", "scripts/asset_license.py",
          "scripts/asset_optimize.py", "scripts/build_preview.py", "examples/asset_first_example/asset_manifest.json",
          "examples/asset_first_example/beat_visual_sources.json", "tests/test_v32.py"]:
    check(f"exists: {f}", os.path.isfile(os.path.join(ROOT, f)))
check("asset-first is the stated default, custom 3D only when necessary",
      "**Asset-first is the default**" in skill and "custom_3d_justification" in skill and "FAST_FIRST_OUTPUT_MODE = 50X" in skill)
fetch_src = read("scripts/asset_fetch.py")
check("asset tools need no API key or paid provider",
      not re.search(r"(?i)api[_-]?key|authorization:|bearer ", fetch_src) and "pexels.com" not in fetch_src and "pixabay.com" not in fetch_src)
check("asset tools never touch narration or publishing",
      not re.search(r"(?i)youtube|tts|text-to-speech|elevenlabs|cartesia", fetch_src + read("scripts/build_preview.py")))
r = subprocess.run([py, os.path.join(ROOT, "tests", "test_v32.py")], capture_output=True, text=True)
tail = (r.stderr.strip().splitlines() or [""])
ran = next((l for l in tail if l.startswith("Ran ")), "")
skipped = re.search(r"skipped=(\d+)", r.stderr)
check("3.2 unit and integration tests (tests/test_v32.py)", r.returncode == 0,
      f"{ran}; {tail[-1]}" + (f" ({skipped.group(1)} skipped: live network tests need YTL_NETWORK_TESTS=1, others FFmpeg)" if skipped else ""))

if "--render" in sys.argv:
    sh = shutil.which("sh") or shutil.which("bash")
    if sh:
        out = os.path.join(ROOT, "examples", "character_scene_examples", "consistency_test", "out")
        r = subprocess.run([sh, os.path.join(ROOT, "examples/character_scene_examples/consistency_test/run_test.sh"), out], capture_output=True, text=True)
        n = len([f for f in os.listdir(out) if f.startswith("t_")]) if os.path.isdir(out) else 0
        check("Lemo-Opuscar consistency render (5 stills)", r.returncode == 0 and n == 5, (r.stdout + r.stderr)[-300:])
    else:
        check("Lemo-Opuscar consistency render (5 stills)", None, "no sh on PATH")

w = max(len(n) for n, _, _ in RESULTS)
for n, s, d in RESULTS:
    print(f"{s:4}  {n.ljust(w)}  {d}")
fails = sum(s == "FAIL" for _, s, _ in RESULTS)
print(f"\n{len(RESULTS)} checks: {sum(s == 'PASS' for _, s, _ in RESULTS)} pass, {fails} fail, {sum(s == 'SKIP' for _, s, _ in RESULTS)} skip")
sys.exit(1 if fails else 0)
