#!/usr/bin/env python3
"""Record the visual anchor approval state (references/VISUAL_ANCHOR_SYSTEM.md).

Usage:
  python3 scripts/anchors.py <project> status
  python3 scripts/anchors.py <project> propose
  python3 scripts/anchors.py <project> approve --owner-confirmed --note "<where and how the owner approved>"
  python3 scripts/anchors.py <project> request-changes --note "<what the owner asked to change>"
  python3 scripts/anchors.py <project> freeze

Run 'approve' only after the owner has actually approved the anchor frames in this conversation or in writing.
It records the decision; it never infers one. 'freeze' stores the visual style's hash so later edits show as drift.
To change a frozen style, edit it, then propose and approve again.
"""
import argparse, datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("action", choices=["status", "propose", "approve", "request-changes", "freeze"])
    ap.add_argument("--note", default="")
    ap.add_argument("--owner-confirmed", action="store_true")
    a = ap.parse_args()
    path = yp.project_path(a.project, "anchors")
    anc = yp.load_json(path)
    if a.action == "status":
        print(f"status {anc['status']}; approval {anc['approval']['decision']} by {anc['approval']['by']} at {anc['approval']['at']}")
        for x in anc["anchors"]:
            fails = [k for k, v in x["checks"].items() if v != "pass"]
            print(f"  {x['level']:11} {x['id']:20} parent={x['parent']} image={x['image']} not-passed={fails or '-'}")
        return
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    if a.action == "propose":
        anc.update(status="proposed", frozen_style_sha256=None)
        anc["approval"] = {"decision": "none", "by": "none", "at": None, "note": a.note}
    elif a.action == "approve":
        if not a.owner_confirmed or len(a.note.strip()) < 10:
            sys.exit("refused: approval needs --owner-confirmed and a --note saying where the owner approved")
        anc["status"] = "approved"
        anc["approval"] = {"decision": "approved", "by": "owner", "at": now, "note": a.note}
    elif a.action == "request-changes":
        anc["status"] = "draft"
        anc["approval"] = {"decision": "changes_requested", "by": "owner", "at": now, "note": a.note}
    elif a.action == "freeze":
        if anc["status"] not in ("approved", "frozen"):
            sys.exit(f"refused: anchors are '{anc['status']}', only owner-approved anchors can be frozen")
        style = yp.project_path(a.project, "visual_style")
        if not os.path.isfile(style):
            sys.exit("refused: no visual/visual_style.json")
        anc.update(status="frozen", frozen_style_sha256=yp.sha256_file(style))
    yp.write_json(path, anc)
    print(f"anchors: {anc['status']}")


if __name__ == "__main__":
    main()
