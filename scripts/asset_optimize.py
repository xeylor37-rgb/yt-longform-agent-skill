#!/usr/bin/env python3
"""Make production copies of downloaded assets (references/ASSET_FIRST_PRODUCTION.md, "Organisation and optimisation").

Usage: python3 scripts/asset_optimize.py <project> [--id ASSET ...] [--max-width 2560] [--force]

  image    -> assets/optimized/image/<id>.jpg   longest side at most --max-width (never upscaled), quality 2, no metadata
  video    -> assets/optimized/video/<id>.mp4   H.264 yuv420p, at most 1920 wide, project fps, no audio track
  audio    -> assets/optimized/audio/<id>.wav   48 kHz stereo PCM
  hdri, texture, model, other                   used as downloaded (optimized_path = raw_path)

The raw file is never modified: its SHA-256 is checked before and after. Width, height and duration are read with
ffprobe and written to the manifest. Needs FFmpeg and ffprobe on PATH (exit code 3 without them).
"""
import argparse, json, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402
import asset_fetch  # noqa: E402


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                          "-of", "json", path], capture_output=True, text=True)
    if out.returncode:
        return None, None, None
    d = json.loads(out.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    dur = d.get("format", {}).get("duration")
    return v.get("width"), v.get("height"), int(round(float(dur) * 1000)) if dur not in (None, "N/A") else None


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + args, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[-400:])


def optimize(project, entry, max_width=2560, fps=30):
    raw = os.path.join(project, entry["raw_path"])
    before = yp.sha256_path(raw)
    if before != entry["sha256"]:
        raise RuntimeError(f"{entry['id']}: raw file changed since download (sha256 mismatch); not optimising")
    kind = entry["kind"]
    if kind in ("image", "video", "audio"):
        os.makedirs(os.path.join(project, "assets", "optimized", kind), exist_ok=True)
    if kind == "image":
        rel = f"assets/optimized/image/{entry['id']}.jpg"
        ffmpeg(["-i", raw, "-frames:v", "1", "-map_metadata", "-1",
                "-vf", f"scale='if(gte(iw,ih),min(iw,{max_width}),-2)':'if(gte(iw,ih),-2,min(ih,{max_width}))',format=yuvj444p",
                "-q:v", "2", "-update", "1", os.path.join(project, rel)])
    elif kind == "video":
        rel = f"assets/optimized/video/{entry['id']}.mp4"
        ffmpeg(["-i", raw, "-map_metadata", "-1", "-an", "-vf", f"scale='min(iw,1920)':-2,fps={fps},format=yuv420p",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-movflags", "+faststart", os.path.join(project, rel)])
    elif kind == "audio":
        rel = f"assets/optimized/audio/{entry['id']}.wav"
        ffmpeg(["-i", raw, "-map_metadata", "-1", "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", os.path.join(project, rel)])
    else:
        rel = entry["raw_path"]
    if yp.sha256_path(raw) != before:
        raise RuntimeError(f"{entry['id']}: raw file changed during optimisation")
    out = os.path.join(project, rel)
    if kind in ("image", "video", "audio"):
        w, h, dur = probe(out)
        entry["width"], entry["height"] = w, h
        entry["duration_ms"] = dur if kind != "image" else None
    entry["optimized_path"] = rel
    entry["optimized_sha256"] = yp.sha256_path(out) if os.path.isfile(out) else None
    entry["status"] = "optimized"
    return entry


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--id", action="append", help="only these asset ids (repeatable)")
    ap.add_argument("--max-width", type=int, default=2560)
    ap.add_argument("--force", action="store_true", help="redo assets that are already optimised")
    a = ap.parse_args()
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("FFmpeg and ffprobe are needed on PATH", file=sys.stderr)
        sys.exit(3)
    proj = yp.load_json(yp.project_path(a.project, "project"))
    man = asset_fetch.load_manifest(a.project)
    done, failed = 0, 0
    for e in man["assets"]:
        if e["status"] == "rejected" or (a.id and e["id"] not in a.id) or (e["status"] == "optimized" and not a.force):
            continue
        try:
            optimize(a.project, e, a.max_width, proj.get("fps", 30))
            done += 1
            print(f"optimized {e['id']:40} -> {e['optimized_path']}")
        except RuntimeError as err:
            failed += 1
            print(f"FAILED    {e['id']}: {err}", file=sys.stderr)
    asset_fetch.save_manifest(a.project, man)
    print(f"{done} optimised, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
