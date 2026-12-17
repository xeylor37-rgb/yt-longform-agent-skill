#!/usr/bin/env python3
"""Adopt the yt-longform 3.1 data layers in a film project: new or existing (3.0) projects.

Usage: python3 scripts/init_project.py <project folder> --title "<film title>" --narration <path> [--narration <path> ...]
                                       [--fps 30] [--no-visual-anchor] [--no-beats] [--no-vo-first]

It only ADDS files that do not exist yet; it never overwrites, moves or deletes anything. That makes it the
migration path from a 3.0 project: existing scene blocks, shot data, film code and media are untouched.
Created when absent:
  project.json                     narration files listed by path (never copied, never modified)
  visual/visual_style.json         template to fill in (fails validation until filled; that is intended)
  visual/visual_style_guide.md     template
  visual/anchors.json              status 'draft', no approval recorded
  production/beat_manifest.json    one section, no beats yet: add beats from the script
The narration paths are recorded as given. Analyse them with scripts/analyze_narration.py.
"""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402

QC = {k: "not_run" for k in ("identity", "palette", "environment", "drift", "text", "historical", "unwanted_changes")}


def templates(title, narration, fps, feats):
    return {
        "project": {
            "schema_version": "3.1", "title": title, "fps": fps, "resolution": {"width": 1920, "height": 1080},
            "features": feats,
            "narration": {"policy": "original_only", "files": [
                {"id": f"narration_{i + 1:02d}", "path": p.replace("\\", "/"), "sha256": None, "source": "original_recording"}
                for i, p in enumerate(narration)]},
            "timeline": {"head_ms": 0, "tail_ms": 0}, "captions": {"max_chars": 84},
        },
        "visual_style": {
            "_doc": "Fill every field before anchor approval (references/VISUAL_ANCHOR_SYSTEM.md). This is the film's style, not the thumbnail's.",
            "schema_version": "3.1", "applies_to": "film", "identity": "", "palette": {"colors": [], "rules": ""},
            "lighting": "", "environment_treatment": "", "materials": "", "camera_language": "",
            "character_integration": "", "historical_treatment": "", "typography_captions": "", "exclusions": [],
        },
        "anchors": {
            "schema_version": "3.1", "status": "draft",
            "approval": {"decision": "none", "by": "none", "at": None, "note": ""},
            "frozen_style_sha256": None,
            "anchors": [{"id": "primary", "level": "primary", "parent": None, "applies_to": {}, "image": None,
                         "source": "planned", "description": "Master anchor frame: to be rendered and reviewed.", "checks": dict(QC)}],
        },
        "beat_manifest": {"schema_version": "3.1", "sections": [{"id": "S01", "title": "Opening hook"}], "beats": [], "production": {}},
    }


GUIDE = """# Visual style guide: {title}

The film's visual design definition. `visual_style.json` holds the same decisions as structured data; this page
explains them for the people reviewing the anchor frames. It is not the thumbnail design.

## Visual identity
## Colour palette and grading
## Lighting philosophy
## Environment treatment
## Texture and material language
## Camera language
## Character integration (SEX DIARY cast, character bible rules)
## Historical reference treatment and honesty overlays
## Typography and captions
## Exclusions and negative constraints
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--title", required=True)
    ap.add_argument("--narration", action="append", required=True, help="path of an original narration file (repeatable, in film order)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--no-visual-anchor", action="store_true")
    ap.add_argument("--no-beats", action="store_true")
    ap.add_argument("--no-vo-first", action="store_true")
    a = ap.parse_args()
    feats = {"visual_anchor": not a.no_visual_anchor, "beats": not a.no_beats, "vo_first_timeline": not a.no_vo_first}
    os.makedirs(a.project, exist_ok=True)
    t = templates(a.title, a.narration, a.fps, feats)
    wanted = ["project"] + (["visual_style", "anchors"] if feats["visual_anchor"] else []) + (["beat_manifest"] if feats["beats"] else [])
    for key in wanted:
        path = yp.project_path(a.project, key)
        if os.path.exists(path):
            print(f"kept     {yp.PATHS[key]} (already exists)")
        else:
            yp.write_json(path, t[key])
            print(f"created  {yp.PATHS[key]}")
    if feats["visual_anchor"]:
        guide = yp.project_path(a.project, "visual_style_guide")
        if os.path.exists(guide):
            print(f"kept     {yp.PATHS['visual_style_guide']} (already exists)")
        else:
            with open(guide, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(GUIDE.format(title=a.title))
            print(f"created  {yp.PATHS['visual_style_guide']}")
    print("next: scripts/analyze_narration.py for each narration file, then fill the visual style and beats.")


if __name__ == "__main__":
    main()
