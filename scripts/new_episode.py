#!/usr/bin/env python3
"""Create the project folder for one episode, set up for asset-first production (references/ASSET_FIRST_PRODUCTION.md).

Usage: python3 scripts/new_episode.py --root <episodes folder> --number 2 --title "<episode title>"
                                      --narration <original recording> [--narration ...] [--series "SEX DIARY"] [--fps 30]
                                      [--allow-share-alike] [--custom-environment]

Creates <root>/<series-slug>_ep<NN>_<title-slug>/ with:
  project.json                  schema 3.2: asset_first and fast_first_output on, FAST_FIRST_OUTPUT_MODE 50X
  audio/  visual/  production/  captions/  preview/  final/  scenes/  notes/
  assets/raw/<kind>/            downloads and owner-supplied files, kept exactly as received
  assets/optimized/<kind>/      production copies made by scripts/asset_optimize.py
  assets/asset_manifest.json    empty manifest; assets/ATTRIBUTION.md
  visual/visual_style.json, visual/visual_style_guide.md, visual/anchors.json, production/beat_manifest.json (templates)
  README.md                     the episode's production order
The narration files are recorded by path, never copied, converted or modified. An existing folder is never overwritten:
only missing files are added. Prints the folder path on the last line.
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402
import init_project  # noqa: E402

SUBDIRS = ["audio", "visual/anchor_frames", "production", "captions", "preview", "final", "scenes", "notes",
           "assets/optimized"] + [f"assets/raw/{k}" for k in ("image", "video", "audio", "hdri", "texture", "model")]

README = """# {series}, episode {number:02d}: {title}

Asset-first production (yt-longform 3.2). Work in this order; each step has its gate in references/QUALITY_CONTROL.md.

1. Narration: analyse the original recording, never replace it.
   `python3 <skill>/scripts/analyze_narration.py . <narration file>`
2. Beats: write production/beat_manifest.json from the script. Give every beat a `visual_source`.
3. Assets: search and download licensed assets, then optimise them.
   `python3 <skill>/scripts/asset_fetch.py search --provider commons --kind image --query "..."`
   `python3 <skill>/scripts/asset_fetch.py get . --provider commons --id "File:..."`
   `python3 <skill>/scripts/asset_optimize.py .`
4. Alignment and timeline: `python3 <skill>/scripts/build_timeline.py .`
5. FAST FIRST OUTPUT (50X): render the complete first-pass preview and review it before any polish.
   `python3 <skill>/scripts/build_preview.py .`
6. Visual anchors: approve and freeze the look (owner only).
7. Polish: characters, custom 3D only where a beat's justification says no asset can carry it, grade, sound.
8. Validate: `python3 <skill>/scripts/validate_project.py . --gate render`

Credits for the video description are in assets/ATTRIBUTION.md. The owner uploads and schedules the video manually.
"""


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "episode"


def build(root, series, number, title, narration, fps=30, allow_sa=False, custom_env=False):
    folder = os.path.join(root, f"{slug(series)}_ep{number:02d}_{slug(title)[:48].strip('-')}")
    created = []
    for d in SUBDIRS:
        os.makedirs(os.path.join(folder, d), exist_ok=True)
    feats = {"visual_anchor": True, "beats": True, "vo_first_timeline": True, "asset_first": True, "fast_first_output": True}
    t = init_project.templates(title, narration, fps, feats)
    t["project"]["schema_version"] = "3.2"
    t["project"]["episode"] = {"series": series, "number": number, "slug": slug(title)[:48].strip("-")}
    t["project"]["production"] = {"mode": "custom_environment" if custom_env else "asset_first",
                                  "fast_first_output_mode": "50X", "custom_3d_policy": "only_when_necessary"}
    t["project"]["asset_policy"] = {"allow_share_alike": bool(allow_sa), "providers": ["commons", "openverse", "polyhaven", "local"],
                                    "max_download_mb": 300}
    t["asset_manifest"] = {"schema_version": "3.2", "policy": {"allow_share_alike": bool(allow_sa)}, "assets": []}
    problems = yp.validate(t["project"], yp.load_schema("project"))
    if problems:
        raise SystemExit("internal error, project.json would be invalid: " + "; ".join(problems))
    for key in ("project", "visual_style", "anchors", "beat_manifest", "asset_manifest"):
        path = yp.project_path(folder, key)
        if not os.path.exists(path):
            yp.write_json(path, t[key])
            created.append(yp.PATHS[key])
    extra = {yp.PATHS["visual_style_guide"]: init_project.GUIDE.format(title=title),
             "README.md": README.format(series=series, number=number, title=title),
             yp.PATHS["attribution"]: "# Asset credits\n\nNo assets yet. Rebuilt by scripts/asset_fetch.py.\n"}
    for rel, text in extra.items():
        path = os.path.join(folder, rel)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            created.append(rel)
    return folder, created


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True)
    ap.add_argument("--series", default="SEX DIARY")
    ap.add_argument("--number", type=int, required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--narration", action="append", required=True)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--allow-share-alike", action="store_true", help="the owner accepts CC BY-SA assets")
    ap.add_argument("--custom-environment", action="store_true", help="opt out of asset-first (not the default)")
    a = ap.parse_args()
    folder, created = build(a.root, a.series, a.number, a.title, a.narration, a.fps, a.allow_share_alike, a.custom_environment)
    for c in created:
        print(f"created  {c}")
    print(folder)


if __name__ == "__main__":
    main()
