#!/usr/bin/env python3
"""Beat-level regeneration records (references/BEAT_STORYTELLING.md, "Regenerating one beat").

Usage:
  python3 scripts/beat_regen.py <project> list
  python3 scripts/beat_regen.py <project> mark  <beat id> [<beat id> ...] --stage visual|animation|captions|sound|all --reason "..."
  python3 scripts/beat_regen.py <project> stamp <beat id> [<beat id> ...] --note "what was rebuilt"

list   shows each beat, whether its assets were built from its current definition, and stage states.
mark   sets stages to needs_regen (for example after a QC failure) without touching other beats.
stamp  records that the beat's assets were rebuilt from its current definition: stores the beat hash and
       raises the revision. Stamp only after the outputs were actually rebuilt and checked.
Every mark and stamp is appended to production/regeneration_log.jsonl, the record of what was redone and why.
"""
import argparse, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402

STAGES = ["visual", "animation", "captions", "sound"]


def log(project, entry):
    path = yp.project_path(project, "regeneration_log")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("action", choices=["list", "mark", "stamp"])
    ap.add_argument("beats", nargs="*")
    ap.add_argument("--stage", default="all")
    ap.add_argument("--reason", default="")
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    path = yp.project_path(a.project, "beat_manifest")
    man = yp.load_json(path)
    by_id = {b["id"]: b for b in man["beats"]}
    if a.action == "list":
        for b in man["beats"]:
            rec = man["production"].get(b["id"])
            if not rec:
                print(f"{b['id']:6} NO RECORD")
                continue
            cur = rec["inputs_sha256"] == yp.canonical_sha256(b)
            states = " ".join(f"{k}={v['status']}" for k, v in rec["stages"].items())
            print(f"{b['id']:6} rev {rec['revision']:<3} {'current' if cur else 'STALE  '}  {states}")
        return
    unknown = [x for x in a.beats if x not in by_id]
    if not a.beats or unknown:
        sys.exit(f"give beat ids that exist in the manifest (unknown: {unknown})")
    stages = STAGES if a.stage == "all" else [a.stage]
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    for bid in a.beats:
        rec = man["production"][bid]
        if a.action == "mark":
            if not a.reason:
                sys.exit("mark needs --reason")
            for s in stages:
                rec["stages"][s]["status"] = "needs_regen"
            log(a.project, {"at": now, "beat": bid, "action": "mark", "stages": stages, "reason": a.reason})
        else:
            rec["inputs_sha256"] = yp.canonical_sha256(by_id[bid])
            rec["revision"] += 1
            log(a.project, {"at": now, "beat": bid, "action": "stamp", "revision": rec["revision"],
                            "inputs_sha256": rec["inputs_sha256"], "note": a.note})
    yp.write_json(path, man)
    print(f"{a.action}: {', '.join(a.beats)}")


if __name__ == "__main__":
    main()
