#!/usr/bin/env python3
"""Validate a yt-longform production project (3.0, 3.1 or 3.2) at a quality gate.

Usage: python3 scripts/validate_project.py <project folder> [--gate plan|timeline|render] [--require-v31] [--json]

Gates (references/QUALITY_CONTROL.md, section F):
  plan      the data is valid; open items are warnings (default)
  timeline  also: the original narration is present and unchanged, the alignment is measured (not provisional),
            the timeline is final and up to date
  render    also: visual anchors approved by the owner and frozen, no style drift, every beat's assets current
            (no stale beats), and no failed or unrun visual QC check

3.2 asset-first checks (AS*, PV*) run when project.json switches on features.asset_first / fast_first_output:
  every asset licence allowed and credited, files unchanged, beats' asset references valid, custom 3D justified,
  and before the render gate a complete, current first-pass preview (FAST_FIRST_OUTPUT_MODE 50X).
A folder without project.json is a 3.0 project: it passes, and the 3.1 checks are reported as NOT RUN.
Each result is PASS, FAIL, WARN or NOT RUN. The exit code is 1 if anything FAILs.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402
from asset_license import classify  # noqa: E402

GATES = ("plan", "timeline", "render")
PLACEHOLDER = re.compile(r"^\s*(tbd|todo|none|n/?a|decorative|placeholder|\.\.\.)\b", re.I)
THROAT_CLEARING = re.compile(r"\b(in this video|today we('| a)re going to|welcome back|let'?s dive in)\b", re.I)


class Results:
    def __init__(self):
        self.items = []

    def add(self, cid, name, status, detail=""):
        self.items.append({"id": cid, "check": name, "status": status, "detail": detail})

    def ok(self, cid, name, problems, detail_ok="", fail="FAIL"):
        self.add(cid, name, fail if problems else "PASS", "; ".join(problems[:6]) if problems else detail_ok)

    def status(self, cid):
        return next((i["status"] for i in self.items if i["id"] == cid), None)


def run(project_dir, gate="plan", require_v31=False):
    R = Results()
    G = GATES.index(gate)
    P = lambda k: yp.project_path(project_dir, k)  # noqa: E731
    if not os.path.isfile(P("project")):
        stray = [yp.PATHS[k] for k in ("beat_manifest", "anchors", "timeline") if os.path.isfile(P(k))]
        if require_v31:
            R.add("P0", "project.json present (3.1 project)", "FAIL", "missing project.json")
        elif stray:
            R.add("P0", "project format", "WARN", "3.1 files found without project.json: " + ", ".join(stray) +
                  " (run scripts/init_project.py to adopt 3.1)")
        else:
            R.add("P0", "project format", "PASS", "3.0 project: no project.json, v3.1 layers not used")
        R.add("P1", "v3.1 checks", "NOT RUN", "3.0 project")
        return R

    data, schema_problems = {}, {}
    schemas = dict(yp.SCHEMA_FOR, **yp.SCHEMA_FOR_V32)
    for key in schemas:
        if os.path.isfile(P(key)):
            try:
                data[key] = yp.load_json(P(key))
                schema_problems[key] = yp.validate(data[key], yp.load_schema(schemas[key]))
            except ValueError as e:
                schema_problems[key] = [f"not valid JSON: {e}"]
    proj = data.get("project")
    R.ok("P0", "project.json matches schema", schema_problems.get("project", []),
         f"schema {proj.get('schema_version') if isinstance(proj, dict) else '?'}")
    if not proj or schema_problems.get("project"):
        return R
    feat = proj["features"]
    fps = proj["fps"]
    R.ok("P2", "delivery format 1920x1080 at the project fps",
         [] if (proj["resolution"]["width"], proj["resolution"]["height"]) == (1920, 1080) else
         [f"{proj['resolution']['width']}x{proj['resolution']['height']} is not the channel's 1920x1080 master"], f"{fps} fps")

    def present(key, needed_from_gate, feature=True, label=None, early="NOT RUN"):
        """needed_from_gate: the first gate at which a missing file FAILs; before it, 'early' (WARN or NOT RUN)."""
        label = label or yp.PATHS[key]
        if not feature:
            R.add(f"S.{key}", f"{label} present", "NOT RUN", "feature switched off in project.json")
            return False
        if key not in data:
            st = "FAIL" if G >= needed_from_gate else early
            R.add(f"S.{key}", f"{label} present", st, "missing")
            return False
        R.ok(f"S.{key}", f"{label} matches schema", schema_problems[key])
        return not schema_problems[key]

    man_ok = present("beat_manifest", 0, feat["beats"])
    man = data.get("beat_manifest") if man_ok else None
    beats = man["beats"] if man else []
    beat_ids = [b["id"] for b in beats]
    check_beats(R, man) if man else None

    style_ok = present("visual_style", 2, feat["visual_anchor"], early="WARN")
    if feat["visual_anchor"]:
        R.ok("V1", "visual_style_guide.md present",
             [] if os.path.isfile(P("visual_style_guide")) else ["missing " + yp.PATHS["visual_style_guide"]],
             fail="FAIL" if G >= 2 else "WARN")
    anchors_ok = present("anchors", 2, feat["visual_anchor"], early="WARN")
    if anchors_ok:
        check_anchors(R, project_dir, data["anchors"], man, style_ok and P("visual_style"), G)

    vo = feat["vo_first_timeline"]
    aa_ok = present("audio_analysis", 1, vo)
    al_ok = present("alignment", 1, vo)
    tl_ok = present("timeline", 1, vo)
    if vo:
        check_audio(R, project_dir, proj, data.get("audio_analysis") if aa_ok else None, G)
        if al_ok and aa_ok:
            check_alignment(R, data["alignment"], data["audio_analysis"], man, G)
        if tl_ok and aa_ok and al_ok and man:
            check_timeline(R, project_dir, proj, data["timeline"], data["audio_analysis"], data["alignment"], man, G)

    if man:
        check_traceability(R, project_dir, man, data.get("alignment") if al_ok else None,
                           data.get("timeline") if tl_ok else None, G)

    asset_first = feat.get("asset_first", False)
    am_ok = present("asset_manifest", 1, asset_first, early="WARN")
    if asset_first:
        check_assets(R, project_dir, proj, data["asset_manifest"] if am_ok else None, man, G)
    if feat.get("fast_first_output", False):
        check_preview(R, project_dir, data.get("timeline") if tl_ok else None, G)
    else:
        R.add("PV1", "first-pass preview (FAST_FIRST_OUTPUT_MODE)", "NOT RUN", "fast_first_output not switched on")
    return R


# ---------------------------------------------------------------- 3.2 assets and preview
def check_assets(R, project_dir, proj, am, man, G):
    prod = proj.get("production", {})
    mode = prod.get("mode", "asset_first")
    R.ok("AS0", "production mode", [] if prod else ["project.json has no 'production' block (3.2)"],
         f"{mode}; FAST_FIRST_OUTPUT_MODE {prod.get('fast_first_output_mode', 'off')}; custom 3D {prod.get('custom_3d_policy', '?')}",
         fail="WARN")
    allow_sa = bool(proj.get("asset_policy", {}).get("allow_share_alike", False))
    assets = {a["id"]: a for a in am["assets"]} if am else {}
    live = [a for a in assets.values() if a["status"] != "rejected"]
    if am is not None:
        ids = [a["id"] for a in am["assets"]]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        probs = [f"duplicate asset id {d}" for d in dup]
        for a in live:
            lic = classify(a["license"]["raw"], allow_sa)
            if lic["category"] != "allowed":
                probs.append(f"{a['id']}: {lic['id']} not allowed ({lic['reason']})")
            if a["provider"] == "local" and lic["id"] == "OWNER" and not a.get("owner_confirmed_rights"):
                probs.append(f"{a['id']}: owner-supplied without owner_confirmed_rights")
        R.ok("AS1", "every asset licence is allowed for this production", probs, f"{len(live)} asset(s) checked")

        probs = []
        credits = ""
        if os.path.isfile(yp.project_path(project_dir, "attribution")):
            with open(yp.project_path(project_dir, "attribution"), encoding="utf-8") as fh:
                credits = fh.read()
        elif live:
            probs.append("missing " + yp.PATHS["attribution"])
        for a in live:
            if a["license"]["attribution_required"] or classify(a["license"]["raw"], allow_sa)["attribution_required"]:
                if len(a["attribution"].strip()) < 10 or not a["creator"].strip():
                    probs.append(f"{a['id']}: credit line or creator missing")
                elif credits and a["attribution"] not in credits:
                    probs.append(f"{a['id']}: not in ATTRIBUTION.md (run asset_fetch.py attribution)")
        R.ok("AS2", "attribution recorded for every asset that requires it", probs)

        missing, changed = [], []
        for a in live:
            if a["status"] == "planned":
                continue
            for rel, h, label in ((a["raw_path"], a["sha256"], "raw"), (a.get("optimized_path"), a.get("optimized_sha256"), "optimized")):
                if not rel or (label == "optimized" and rel == a["raw_path"]):
                    continue
                full = os.path.join(project_dir, rel)
                if not os.path.exists(full):
                    missing.append(f"{a['id']} {label}")
                elif h and yp.sha256_path(full) != h:
                    changed.append(f"{a['id']} {label}")
        planned = [a["id"] for a in live if a["status"] == "planned"]
        if changed:
            R.add("AS3", "asset files present and unchanged", "FAIL", "changed since registration: " + ", ".join(changed[:6]))
        elif missing or planned:
            R.add("AS3", "asset files present and unchanged", "FAIL" if G >= 1 else "WARN",
                  "; ".join(filter(None, ["missing: " + ", ".join(missing[:6]) if missing else "",
                                          "not downloaded yet: " + ", ".join(planned[:6]) if planned else ""])))
        else:
            R.add("AS3", "asset files present and unchanged", "PASS", f"{len(live)} asset(s), hashes match")
    beats = man["beats"] if man else []
    if not beats:
        R.add("AS4", "beats name their visual source", "NOT RUN", "no beats")
        return
    probs, unset, kinds = [], [], {}
    for b in beats:
        vs = b.get("visual_source")
        if not vs:
            unset.append(b["id"])
            continue
        kinds[vs["type"]] = kinds.get(vs["type"], 0) + 1
        for aid in vs.get("assets", []):
            if aid not in assets:
                probs.append(f"{b['id']}: asset {aid} not in the manifest")
            elif assets[aid]["status"] == "rejected":
                probs.append(f"{b['id']}: asset {aid} was rejected")
        if vs["type"] in ("asset", "asset_with_characters", "archival") and not vs.get("assets"):
            probs.append(f"{b['id']}: {vs['type']} beat lists no assets")
    if probs:
        R.add("AS4", "beats name their visual source", "FAIL", "; ".join(probs[:6]))
    elif unset:
        R.add("AS4", "beats name their visual source", "FAIL" if G >= 2 else "WARN",
              f"no visual_source for {len(unset)} beat(s): " + ", ".join(unset[:8]))
    else:
        R.add("AS4", "beats name their visual source", "PASS", ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
    probs = [f"{b['id']}: custom_3d needs a custom_3d_justification (why no asset can carry it)"
             for b in beats if (b.get("visual_source") or {}).get("type") == "custom_3d"
             and len((b["visual_source"].get("custom_3d_justification") or "").strip()) < 20]
    n3d = kinds.get("custom_3d", 0)
    R.ok("AS5", "custom 3D only where justified", probs, f"{n3d} custom 3D beat(s) of {len(beats)}")


def check_preview(R, project_dir, tl, G):
    name = "complete first-pass preview, current (FAST_FIRST_OUTPUT_MODE 50X)"
    rp = yp.project_path(project_dir, "preview_report")
    late = "FAIL" if G >= 2 else "WARN"
    if not os.path.isfile(rp):
        R.add("PV1", name, late if G >= 1 else "NOT RUN", "no preview yet: run scripts/build_preview.py")
        return
    rep = yp.load_json(rp)
    out = os.path.join(project_dir, rep.get("output", ""))
    probs = []
    if not os.path.isfile(out):
        probs.append("preview file missing")
    elif yp.sha256_file(out) != rep.get("output_sha256"):
        probs.append("preview file differs from its report")
    if not rep.get("complete"):
        probs.append(f"incomplete: {rep.get('rendered_frames')}/{rep.get('expected_frames')} frames")
    if not all(n.get("unchanged") for n in rep.get("narration", [])):
        probs.append("narration changed during the preview build")
    if os.path.isfile(yp.project_path(project_dir, "timeline")) and \
            yp.sha256_file(yp.project_path(project_dir, "timeline")) != rep.get("timeline_sha256"):
        probs.append("timeline changed since the preview: rebuild it")
    hard = [p for p in probs if "narration" in p]
    R.add("PV1", name, "FAIL" if hard else (late if probs else "PASS"),
          "; ".join(probs) if probs else f"{rep['rendered_frames']} frames, {rep['beats_with_assets']}/{rep['beats_total']} beats "
          f"with assets, timeline {rep['timeline_status']}")
    sp, tgt = rep.get("speed_factor"), rep.get("target_speed_factor")
    if tgt:
        R.add("PV2", "preview speed factor (50X target)", "PASS" if rep.get("target_met") else "WARN",
              f"{sp}x real time, target {tgt}x ({rep.get('profile')} profile)")
    else:
        R.add("PV2", "preview speed factor (50X target)", "NOT RUN", f"{rep.get('profile')} profile has no speed target; measured {sp}x")


# ---------------------------------------------------------------- beats
def check_beats(R, man):
    beats, sections = man["beats"], [s["id"] for s in man["sections"]]
    ids = [b["id"] for b in beats]
    dup = sorted({i for i in ids if ids.count(i) > 1}) + sorted({s for s in sections if sections.count(s) > 1})
    R.ok("B2", "beat and section ids unique", dup, f"{len(ids)} beats, {len(sections)} sections")

    probs = [f"{b['id']}: narration beat without narration_text" for b in beats
             if b["kind"] == "narration" and not b["narration_text"].strip()]
    probs += [f"{b['id']}: visual-only beat has narration_text" for b in beats if b["kind"] == "visual_only" and b["narration_text"].strip()]
    probs += [f"{b['id']}: visual-only beat needs hold_ms" for b in beats if b["kind"] == "visual_only" and not b.get("hold_ms")]
    R.ok("B3", "narration present on narration beats", probs)

    probs = []
    for b in beats:
        for f in ("purpose", "visual_concept", "focal_point", "key_information"):
            if PLACEHOLDER.match(b[f]):
                probs.append(f"{b['id']}: {f} is a placeholder ({b[f]!r})")
        if not b["continuity"]["adds_information"]:
            probs.append(f"{b['id']}: visual adds no information (decoration only)")
    R.ok("B4", "every beat has a visual purpose that adds information", probs)

    probs = [f"{b['id']}: unknown section '{b['section_id']}'" for b in beats if b["section_id"] not in sections]
    seen, order = [], []
    for b in beats:
        if not order or order[-1] != b["section_id"]:
            if b["section_id"] in order:
                probs.append(f"{b['id']}: section '{b['section_id']}' resumes after another section (not contiguous)")
            order.append(b["section_id"])
        seen.append(b["section_id"])
    probs += [f"section '{s}' has no beats" for s in sections if s not in seen]
    expected = [s for s in sections if s in order]
    if [s for s in order if s in sections] != expected:
        probs.append(f"beats run through sections as {order}, manifest order is {sections}")
    R.ok("B5", "sections and beats relate correctly", probs)

    cast, poses, exprs = set(yp.cast_ids()), set(yp.rig_poses()), set(yp.rig_expressions())
    probs = []
    for b in beats:
        ids_in = [c["id"] for c in b["characters"]]
        probs += [f"{b['id']}: '{i}' is not in character_system/rig/cast.js" for i in ids_in if i not in cast]
        probs += [f"{b['id']}: '{i}' appears twice" for i in set(ids_in) if ids_in.count(i) > 1]
        probs += [f"{b['id']}: pose '{c['pose']}' not in rig" for c in b["characters"] if c["pose"] not in poses]
        probs += [f"{b['id']}: expression '{c['expression']}' not in rig" for c in b["characters"] if c["expression"] not in exprs]
    R.ok("B6", "beat characters come from the character system (cast, poses, expressions)", probs,
         f"{len(cast)} cast ids, {len(poses)} poses, {len(exprs)} expressions")

    first = next((b for b in beats if b["kind"] == "narration"), None)
    if first is not None:
        R.ok("B7", "opening beat starts inside the story (no throat-clearing)",
             [f"{first['id']}: generic opening"] if THROAT_CLEARING.search(first["narration_text"][:200]) else [], fail="WARN")
    open_src = [b["id"] for b in beats for e in b["evidence"] if "NEEDS SOURCE" in e["source"]]
    R.ok("B8", "evidence has sources", [f"open [NEEDS SOURCE] in {', '.join(sorted(set(open_src)))}"] if open_src else [], fail="WARN")


# ---------------------------------------------------------------- visual anchors
def check_anchors(R, project_dir, anc, man, style_path, G):
    anchors = anc["anchors"]
    by_id = {a["id"]: a for a in anchors}
    ids = [a["id"] for a in anchors]
    probs = [f"duplicate anchor id '{i}'" for i in sorted({i for i in ids if ids.count(i) > 1})]
    primaries = [a for a in anchors if a["level"] == "primary"]
    if len(primaries) != 1:
        probs.append(f"{len(primaries)} primary anchors (exactly one required)")
    for a in anchors:
        par = by_id.get(a["parent"]) if a["parent"] else None
        if a["level"] == "primary":
            if a["parent"] is not None:
                probs.append(f"{a['id']}: primary anchor cannot have a parent")
        elif par is None:
            probs.append(f"{a['id']}: parent '{a['parent']}' does not exist")
        elif a["level"] in ("environment", "character") and par["level"] != "primary":
            probs.append(f"{a['id']}: {a['level']} anchor must sit under the primary anchor")
        elif a["level"] == "scene" and par["level"] not in ("primary", "environment"):
            probs.append(f"{a['id']}: scene anchor must sit under the primary or an environment anchor")
    env_claims, beat_claims = {}, {}
    for a in anchors:
        if a["level"] == "environment":
            for e in a["applies_to"].get("environments", []):
                env_claims.setdefault(e, []).append(a["id"])
        if a["level"] == "scene":
            for b in a["applies_to"].get("beats", []):
                beat_claims.setdefault(b, []).append(a["id"])
            par = by_id.get(a["parent"])
            if par and par["level"] == "environment" and man:
                envs = set(par["applies_to"].get("environments", []))
                wrong = [b["id"] for b in man["beats"] if b["id"] in a["applies_to"].get("beats", []) and b["environment"] not in envs]
                if wrong:
                    probs.append(f"{a['id']}: beats {wrong} are in another environment than parent {par['id']}")
    probs += [f"environment '{e}' claimed by {v}" for e, v in env_claims.items() if len(v) > 1]
    probs += [f"beat '{b}' claimed by scene anchors {v}" for b, v in beat_claims.items() if len(v) > 1]
    if man:
        sec = {s["id"] for s in man["sections"]}
        bid = {b["id"] for b in man["beats"]}
        for a in anchors:
            probs += [f"{a['id']}: unknown section '{s}'" for s in a["applies_to"].get("sections", []) if s not in sec]
            probs += [f"{a['id']}: unknown beat '{b}'" for b in a["applies_to"].get("beats", []) if b not in bid]
    R.ok("V3", "anchor hierarchy is consistent (primary > environment/character > scene, no conflicts)", probs,
         f"{len(anchors)} anchors")
    if man:
        uncovered = sorted({b["environment"] for b in man["beats"]} - set(env_claims))
        R.ok("V3b", "every environment has an environment anchor",
             [f"no environment anchor for {uncovered}; those beats fall back to the primary anchor"] if uncovered else [], fail="WARN")

    cast, sheet = set(yp.cast_ids()), os.path.join(yp.SKILL_ROOT, yp.APPROVED_SHEET)
    sheet_sha = yp.sha256_file(sheet) if os.path.isfile(sheet) else None
    probs = []
    for a in anchors:
        if a["level"] != "character":
            continue
        chars = a["applies_to"].get("characters", [])
        if not chars:
            probs.append(f"{a['id']}: character anchor names no characters")
        probs += [f"{a['id']}: '{c}' is not a cast id" for c in chars if c not in cast]
        if a["source"] == "approved_reference":
            if a["image"] != "skill:" + yp.APPROVED_SHEET:
                probs.append(f"{a['id']}: approved reference must be skill:{yp.APPROVED_SHEET}")
            elif a.get("sha256") != sheet_sha:
                probs.append(f"{a['id']}: recorded sha256 does not match the bundled approved sheet")
    R.ok("V4", "character anchors preserve the approved character reference", probs,
         "approved sheet " + (sheet_sha[:16] + "…" if sheet_sha else "MISSING"))

    probs, st, appr = [], anc["status"], anc["approval"]
    if st in ("approved", "frozen") and not (appr["decision"] == "approved" and appr["by"] == "owner" and appr["at"]):
        probs.append(f"status '{st}' without a recorded owner approval (decision, by owner, at)")
    if st in ("draft", "proposed") and appr["decision"] == "approved":
        probs.append("an approval is recorded but the status is still " + st)
    if st == "frozen" and style_path:
        if anc["frozen_style_sha256"] != yp.sha256_file(style_path):
            probs.append("visual_style.json changed after the anchors were frozen (style drift)")
    if st == "frozen" and not style_path:
        probs.append("frozen without a valid visual_style.json")
    if probs:
        R.add("V5", "anchor approval state is consistent", "FAIL", "; ".join(probs))
    elif G >= 2 and st != "frozen":
        R.add("V5", "anchor approval state is consistent", "FAIL", f"render gate needs owner-approved, frozen anchors; status is '{st}'")
    else:
        R.add("V5", "anchor approval state is consistent", "PASS" if st in ("approved", "frozen") else "WARN",
              f"status '{st}'" + ("" if st in ("approved", "frozen") else ": not approved yet (no approval is assumed)"))

    probs, unrun = [], []
    for a in anchors:
        fails = [k for k, v in a["checks"].items() if v == "fail"]
        if fails:
            probs.append(f"{a['id']}: {', '.join(fails)} failed")
        if any(v == "not_run" for v in a["checks"].values()):
            unrun.append(a["id"])
        if a["image"] and a["source"] != "planned" and not os.path.isfile(yp.resolve(project_dir, a["image"])):
            (probs if G >= 2 else unrun).append(f"{a['id']}: image {a['image']} not found")
        if G >= 2 and a["source"] == "planned":
            probs.append(f"{a['id']}: still planned (no image) at the render gate")
    if G >= 2 and unrun:
        probs.append("QC not run for " + ", ".join(map(str, unrun)))
    R.ok("V6", "anchor visual QC (identity, palette, environment, drift, text, history, unwanted changes)", probs,
         ("not yet run: " + ", ".join(map(str, unrun))) if unrun else "all checks pass")


# ---------------------------------------------------------------- audio
def check_audio(R, project_dir, proj, aa, G):
    files = proj["narration"]["files"]
    if aa is None:
        R.add("A1", "original narration analysed", "FAIL" if G >= 1 else "NOT RUN", "audio/audio_analysis.json missing or invalid")
        return
    by_id = {f["id"]: f for f in aa["files"]}
    probs = [f"'{f['id']}' not analysed" for f in files if f["id"] not in by_id]
    probs += [f"'{f['id']}': project sha256 differs from the analysed file" for f in files
              if f["id"] in by_id and f.get("sha256") and f["sha256"] != by_id[f["id"]]["sha256"]]
    probs += [f"'{i}': source changed during analysis" for i, f in by_id.items() if not f["unchanged_after_analysis"]]
    for i, f in by_id.items():
        spans = f["silences"] + f["speech_regions"]
        if any(s["end_ms"] <= s["start_ms"] or s["end_ms"] > f["duration_ms"] for s in spans):
            probs.append(f"'{i}': a silence or speech region is empty or beyond the file")
    R.ok("A1", "original narration analysed (duration, rate, channels, loudness, silences)", probs,
         ", ".join(f"{i} {f['duration_ms']} ms {f['sample_rate']} Hz {f['channels']} ch" for i, f in by_id.items()))
    probs, missing = [], []
    for f in files:
        path = yp.resolve(project_dir, f["path"])
        if not os.path.isfile(path):
            missing.append(f["id"])
        elif f["id"] in by_id and yp.sha256_file(path) != by_id[f["id"]]["sha256"]:
            probs.append(f"'{f['id']}': the file on disk is not the analysed original (modified or replaced)")
    if probs:
        R.add("A2", "original narration present and unchanged", "FAIL", "; ".join(probs))
    elif missing:
        R.add("A2", "original narration present and unchanged", "FAIL" if G >= 1 else "NOT RUN",
              f"narration recording not available: {', '.join(missing)}" + (" (required from the timeline gate)" if G < 1 else ""))
    else:
        R.add("A2", "original narration present and unchanged", "PASS", "sha256 matches the analysis")


def check_alignment(R, al, aa, man, G):
    durs = {f["id"]: f["duration_ms"] for f in aa["files"]}
    shas = {f["id"]: f["sha256"] for f in aa["files"]}
    probs = []
    prov_method, prov_conf = al["method"] == "provisional_script", al["confidence"] == "provisional"
    if prov_method != prov_conf:
        probs.append("method 'provisional_script' and confidence 'provisional' must go together")
    if prov_method and (al["granularity"] in ("word", "phrase") or any(s.get("words") for s in al["segments"])):
        probs.append("word or phrase timings cannot come from a script estimate (manufactured timestamps)")
    if al["granularity"] == "word" and not all(s.get("words") for s in al["segments"]):
        probs.append("granularity 'word' but some segments have no word timings")
    probs += [f"alignment file '{f['id']}' sha256 does not match the analysed narration" for f in al["files"]
              if shas.get(f["id"]) != f["sha256"]]
    last = {}
    for s in al["segments"]:
        if s["file"] not in durs:
            probs.append(f"{s['id']}: unknown narration file '{s['file']}'")
            continue
        if s["start_ms"] < 0 or s["end_ms"] <= s["start_ms"]:
            probs.append(f"{s['id']}: invalid interval {s['start_ms']}-{s['end_ms']} ms")
        if s["end_ms"] > durs[s["file"]]:
            probs.append(f"{s['id']}: ends after the narration file ({durs[s['file']]} ms)")
        if s["start_ms"] < last.get(s["file"], 0):
            probs.append(f"{s['id']}: overlaps or precedes the previous segment")
        last[s["file"]] = s["end_ms"]
        prev = s["start_ms"]
        for w in s.get("words") or []:
            if w["start_ms"] < prev or w["end_ms"] < w["start_ms"] or w["end_ms"] > s["end_ms"]:
                probs.append(f"{s['id']}: word '{w['w']}' timing is out of order or outside the segment")
                break
            prev = w["start_ms"]
    R.ok("A3", "alignment timing is valid and honestly labelled", probs,
         f"{al['method']}, confidence {al['confidence']}, {al['granularity']} level, {len(al['segments'])} segments")
    if prov_method:
        R.add("A4", "alignment measured from the audio", "FAIL" if G >= 1 else "WARN",
              "provisional script estimate: planning only")
    else:
        R.add("A4", "alignment measured from the audio", "PASS", al["method"])
    if man:
        norm = lambda t: re.sub(r"[^a-z0-9']+", " ", t.lower()).strip()  # noqa: E731
        segs = {s["id"]: s for s in al["segments"]}
        diff = [b["id"] for b in man["beats"] if b["kind"] == "narration" and b.get("alignment_segments")
                and all(i in segs for i in b["alignment_segments"])
                and norm(" ".join(segs[i]["text"] for i in b["alignment_segments"])) != norm(b["narration_text"])]
        R.ok("A5", "beat narration_text matches the aligned transcript",
             [f"text differs in {diff} (check the recording against the script)"] if diff else [], fail="WARN")


# ---------------------------------------------------------------- timeline
def check_timeline(R, project_dir, proj, tl, aa, al, man, G):
    fps, film = tl["fps"], tl["film_duration_ms"]
    one_frame = 1000.0 / fps
    tb = tl["beats"]
    probs = [] if fps == proj["fps"] else [f"timeline fps {fps} differs from project fps {proj['fps']}"]
    R.ok("T1", "timeline fps matches the project", probs, f"{fps} fps")

    neg = []
    for b in tb:
        for k in ("audio_start_ms", "audio_end_ms", "visual_start_ms", "visual_end_ms", "visual_start_frame", "visual_end_frame"):
            if b[k] is not None and b[k] < 0:
                neg.append(f"{b['beat_id']}.{k}")
        neg += [f"{c['id']}" for c in b["captions"] if c["start_ms"] < 0 or c["end_ms"] < 0]
        neg += [f"{s['id']}" for s in b["sfx"] if s["at_ms"] < 0]
    neg += [f"narration {n['file']}" for n in tl["narration"] if n["film_offset_ms"] < 0]
    R.ok("T2", "no negative timestamps", neg)

    probs = []
    for b in tb:
        if b["kind"] == "narration" and not (b["audio_start_ms"] is not None and b["audio_end_ms"] is not None
                                             and b["audio_end_ms"] > b["audio_start_ms"]):
            probs.append(f"{b['beat_id']}: audio end is not after start")
        if b["visual_end_frame"] <= b["visual_start_frame"]:
            probs.append(f"{b['beat_id']}: visual end frame is not after start")
        probs += [f"{c['id']}: caption end is not after start" for c in b["captions"] if c["end_ms"] <= c["start_ms"]]
    R.ok("T3", "every start is before its end", probs)

    probs = []
    if tl["total_frames"] != yp.total_frames(film, fps):
        probs.append(f"total_frames {tl['total_frames']} != ceil({film} ms x {fps} fps) = {yp.total_frames(film, fps)}")
    expect = 0
    for b in tb:
        if b["visual_start_frame"] != expect:
            probs.append(f"{b['beat_id']}: starts at frame {b['visual_start_frame']}, expected {expect} (gap or overlap)")
        expect = b["visual_end_frame"]
        for k in ("start", "end"):
            if b[f"visual_{k}_ms"] != yp.frame_to_ms(b[f"visual_{k}_frame"], fps):
                probs.append(f"{b['beat_id']}: visual_{k}_ms does not match its frame")
    if tb and expect != tl["total_frames"]:
        probs.append(f"picture ends at frame {expect}, film has {tl['total_frames']} frames")
    R.ok("T4", "picture timeline is continuous and frame-exact", probs, f"{tl['total_frames']} frames")

    probs, prev = [], None
    for b in tb:
        if b["kind"] != "narration":
            continue
        if prev and b["audio_start_ms"] < prev["audio_end_ms"] and not b.get("overlap_intentional"):
            probs.append(f"{prev['beat_id']} and {b['beat_id']} overlap ({b['audio_start_ms']} < {prev['audio_end_ms']} ms)")
        prev = b
    R.ok("T5", "narration beats do not overlap (unless marked intentional)", probs)

    durs = {f["id"]: f["duration_ms"] for f in aa["files"]}
    probs, end_prev = [], -1
    for n in tl["narration"]:
        if n["duration_ms"] != durs.get(n["file"]):
            probs.append(f"{n['file']}: timeline duration {n['duration_ms']} ms != measured {durs.get(n['file'])} ms")
        if n["film_end_ms"] - n["film_offset_ms"] != n["duration_ms"]:
            probs.append(f"{n['file']}: placed length differs from its duration (stretched or trimmed)")
        if n["film_offset_ms"] < end_prev:
            probs.append(f"{n['file']}: overlaps the previous narration file")
        end_prev = n["film_end_ms"]
    if film < end_prev:
        probs.append(f"film ends at {film} ms, before the narration ends at {end_prev} ms")
    if [n["file"] for n in tl["narration"]] != [f["id"] for f in proj["narration"]["files"]]:
        probs.append("narration files are not in project order")
    R.ok("T6", "original narration duration preserved; film does not end before the narration", probs,
         f"narration {sum(durs.values())} ms, film {film} ms")

    offs = {n["file"]: (n["film_offset_ms"], n["film_end_ms"]) for n in tl["narration"]}
    segs = {s["id"]: s for s in al["segments"]}
    mb = {b["id"]: b for b in man["beats"]}
    probs = []
    for b in tb:
        if b["kind"] != "narration" or b["file"] not in offs:
            continue
        o, e = offs[b["file"]]
        if not (o <= b["audio_start_ms"] and b["audio_end_ms"] <= e):
            probs.append(f"{b['beat_id']}: audio lies outside narration file {b['file']}")
        ids = mb.get(b["beat_id"], {}).get("alignment_segments") or []
        if ids and all(i in segs for i in ids) and (b["audio_start_ms"], b["audio_end_ms"]) != (o + segs[ids[0]]["start_ms"], o + segs[ids[-1]]["end_ms"]):
            probs.append(f"{b['beat_id']}: audio interval does not match its alignment segments")
    R.ok("T7", "beat audio intervals come from the alignment", probs)

    probs = []
    narr = [i for i, b in enumerate(tb) if b["kind"] == "narration"]
    for k in range(1, len(narr)):
        p, q = tb[narr[k - 1]], tb[narr[k]]
        lo, hi = p["audio_end_ms"] - one_frame, q["audio_start_ms"] + one_frame
        if q.get("overlap_intentional"):
            continue
        for x in tb[narr[k - 1] + 1:narr[k] + 1]:
            if not (lo <= x["visual_start_ms"] <= hi):
                probs.append(f"cut into {x['beat_id']} at {x['visual_start_ms']} ms falls inside speech ({p['audio_end_ms']}-{q['audio_start_ms']} ms pause)")
    for b in tb:
        dur = b["visual_end_ms"] - b["visual_start_ms"]
        if b["transition"]["duration_ms"] > dur:
            probs.append(f"{b['beat_id']}: transition {b['transition']['duration_ms']} ms is longer than the beat ({dur} ms)")
    R.ok("T8", "picture cuts fall in natural pauses, not mid-statement", probs)

    probs, all_caps = [], []
    starts = [b["audio_start_ms"] for b in tb if b["kind"] == "narration"]
    for i, b in enumerate(tb):
        if b["kind"] != "narration":
            probs += [f"{c['id']}: caption on a visual-only beat" for c in b["captions"]]
            continue
        nxt = next((s for s in starts if s > b["audio_start_ms"]), film)
        for c in b["captions"]:
            if c["start_ms"] < b["audio_start_ms"] or c["end_ms"] > nxt or c["end_ms"] > film:
                probs.append(f"{c['id']}: outside its beat's speech window")
            if c["timing"] == "aligned" and al["granularity"] != "word":
                probs.append(f"{c['id']}: labelled 'aligned' without word-level alignment")
            if tl["status"] == "provisional" and c["timing"] != "provisional":
                probs.append(f"{c['id']}: provisional timeline caption not labelled provisional")
            all_caps.append(c)
    for a, b2 in zip(all_caps, all_caps[1:]):
        if b2["start_ms"] < a["end_ms"]:
            probs.append(f"{a['id']} and {b2['id']} overlap")
    R.ok("T9", "captions stay inside the narration they caption", probs, f"{len(all_caps)} captions")

    probs = []
    if [(b["beat_id"], b["kind"]) for b in tb] != [(b["id"], b["kind"]) for b in man["beats"]]:
        probs.append("timeline beats do not match the beat manifest (order, ids or kinds)")
    R.ok("T10", "every planned beat has exactly one place on the timeline", probs)

    probs = [f"{s['id']}: at {s['at_ms']} ms, outside the film" for b in tb for s in b["sfx"] if not 0 <= s["at_ms"] <= film]
    probs += [f"{s['id']}: no trigger" for b in tb for s in b["sfx"] if len(s["trigger"].strip()) < 3]
    R.ok("T11", "sound effects sit inside the film and have a trigger", probs)

    provisional = al["method"] == "provisional_script" or al["confidence"] == "provisional"
    if provisional != (tl["status"] == "provisional"):
        R.add("T12", "timeline status is final", "FAIL", f"timeline status '{tl['status']}' does not match the alignment")
    elif tl["status"] != "final":
        R.add("T12", "timeline status is final", "FAIL" if G >= 1 else "WARN",
              "provisional: final timing needs an alignment measured from the original narration")
    else:
        R.add("T12", "timeline status is final", "PASS", "final")

    try:
        import build_timeline
        rebuilt, _, _ = build_timeline.build(project_dir)
        same = rebuilt == tl
        R.add("T13", "timeline is up to date with beats, alignment and analysis", "PASS" if same else ("FAIL" if G >= 1 else "WARN"),
              "" if same else "rerun scripts/build_timeline.py")
    except Exception as e:  # BuildError or bad data
        R.add("T13", "timeline is up to date with beats, alignment and analysis", "FAIL", f"cannot rebuild: {e}")

    srt = yp.project_path(project_dir, "captions_provisional" if tl["status"] == "provisional" else "captions")
    n_caps = len(all_caps)
    if os.path.isfile(srt):
        cues = len(re.findall(r"^\d+\s*\n\d\d:\d\d:\d\d,\d{3} --> ", open(srt, encoding="utf-8").read(), re.M))
        R.ok("T14", "caption file matches the timeline", [] if cues == n_caps else [f"{cues} cues in file, {n_caps} in timeline"])
    else:
        R.add("T14", "caption file matches the timeline", "FAIL" if G >= 1 and n_caps else "NOT RUN", "no caption file yet")


# ---------------------------------------------------------------- traceability and regeneration
def check_traceability(R, project_dir, man, al, tl, G):
    beats, prod = man["beats"], man["production"]
    ids = {b["id"] for b in beats}
    probs = [f"{b['id']}: no production record" for b in beats if b["id"] not in prod]
    probs += [f"production record '{k}' has no beat" for k in prod if k not in ids]
    if al:
        segs = {s["id"] for s in al["segments"]}
        used = []
        for b in beats:
            if b["kind"] != "narration":
                continue
            if not b.get("alignment_segments"):
                probs.append(f"{b['id']}: no alignment_segments (cannot trace to the narration)")
                continue
            probs += [f"{b['id']}: unknown segment '{s}'" for s in b["alignment_segments"] if s not in segs]
            used += b["alignment_segments"]
        probs += [f"segment '{s}' used by two beats" for s in sorted({s for s in used if used.count(s) > 1})]
        order = [s["id"] for s in al["segments"]]
        if [s for s in order if s in used] != [s for s in used if s in segs]:
            probs.append("beats use alignment segments out of narration order")
        probs += [f"narration segment '{s}' belongs to no beat" for s in order if s not in used]
    for bid, rec in prod.items():
        for stage, st in rec["stages"].items():
            if st["status"] in ("produced", "approved"):
                if not st["outputs"]:
                    probs.append(f"{bid}.{stage}: {st['status']} but lists no outputs")
                missing = [o for o in st["outputs"] if not os.path.exists(yp.resolve(project_dir, o))]
                if missing:
                    probs.append(f"{bid}.{stage}: outputs not found {missing[:2]}")
    if tl:
        tids = [b["beat_id"] for b in tl["beats"]]
        probs += [f"{b['id']}: not on the timeline" for b in beats if b["id"] not in tids]
    R.ok("B9", "beat-to-asset traceability (narration segment, timing, outputs)", probs,
         f"{len(prod)} production records")

    stale, blocked, qc_fail, qc_unrun = [], [], [], []
    for b in beats:
        rec = prod.get(b["id"])
        if not rec:
            continue
        built = any(s["status"] in ("produced", "approved") for s in rec["stages"].values())
        if built and rec["inputs_sha256"] != yp.canonical_sha256(b):
            stale.append(b["id"])
        blocked += [f"{b['id']}.{k}" for k, s in rec["stages"].items() if s["status"] in ("needs_regen", "failed")]
        qc_fail += [f"{b['id']}.{k}" for k, v in rec["qc"].items() if v == "fail"]
        qc_unrun += [b["id"]] if any(v == "not_run" for v in rec["qc"].values()) else []
    R.add("B10", "no stale beats (assets built from the current beat definition)",
          "PASS" if not (stale or blocked) else ("FAIL" if G >= 2 else "WARN"),
          "; ".join(filter(None, [("edited since build, regenerate: " + ", ".join(stale)) if stale else "",
                                  ("marked for regeneration: " + ", ".join(blocked)) if blocked else ""])))
    if qc_fail:
        R.add("B11", "beat visual QC", "FAIL", "failed: " + ", ".join(qc_fail))
    elif qc_unrun:
        R.add("B11", "beat visual QC", "FAIL" if G >= 2 else "WARN", f"not run for {len(qc_unrun)} beat(s): " + ", ".join(qc_unrun[:8]))
    else:
        R.add("B11", "beat visual QC", "PASS", "all checks pass")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--gate", choices=GATES, default="plan")
    ap.add_argument("--require-v31", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not os.path.isdir(a.project):
        sys.exit(f"not a folder: {a.project}")
    R = run(a.project, a.gate, a.require_v31)
    if a.json:
        print(json.dumps({"gate": a.gate, "results": R.items}, indent=2, ensure_ascii=False))
    else:
        w = max(len(i["check"]) for i in R.items)
        for i in R.items:
            print(f"{i['status']:7}  {i['id']:6} {i['check'].ljust(w)}  {i['detail']}")
        counts = {s: sum(i["status"] == s for i in R.items) for s in ("PASS", "FAIL", "WARN", "NOT RUN")}
        print(f"\ngate '{a.gate}': " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    sys.exit(1 if any(i["status"] == "FAIL" for i in R.items) else 0)


if __name__ == "__main__":
    main()
