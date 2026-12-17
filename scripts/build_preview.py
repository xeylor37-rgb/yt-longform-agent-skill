#!/usr/bin/env python3
"""FAST_FIRST_OUTPUT_MODE = 50X: render a complete first-pass preview of the whole film from the timeline and the
beats' existing assets, before any final polish (references/ASSET_FIRST_PRODUCTION.md, "Fast first output").

Usage: python3 scripts/build_preview.py <project> [--profile 50x|review] [--out preview/first_pass_preview.mp4]

Every beat on production/timeline.json gets picture for exactly its frames:
  image assets   a slow pan across the image (scaled once, then looped); several images split the beat evenly
  video assets   the clip, looped if shorter than the beat
  no asset yet   a dark card naming the beat and its visual source, so gaps are visible, never hidden
The original narration files are placed at their timeline offsets, untouched (hashed before and after). Captions are
added as a soft subtitle track. Profiles: 50x = 640x360, x264 ultrafast; review = 1280x720, x264 veryfast.
Many beats are rendered per FFmpeg call (CHUNK sources), then joined without re-encoding.
Writes preview/preview_report.json: coverage, placeholders, frame count check, narration hashes, render time and the
measured speed factor (film duration / render time). A provisional timeline is allowed: the preview says so.
Needs FFmpeg 7 or later and ffprobe on PATH (exit code 3 without them). The 1920x1080 master is not this script's job.
"""
import argparse, datetime, json, os, shutil, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402

PROFILES = {"50x": {"w": 640, "h": 360, "preset": "ultrafast", "crf": "32", "target_speed": 50.0},
            "review": {"w": 1280, "h": 720, "preset": "veryfast", "crf": "26", "target_speed": None}}
FONTS = ["C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"]
CHUNK = 40  # sources per FFmpeg call: bounds the command length and the number of open inputs


class PreviewError(Exception):
    pass


def ff(args, cwd=None):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + args, capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        raise PreviewError(r.stderr.strip()[-500:])


def probe_frames_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets:format=duration", "-of", "json", path], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    frames = int(d.get("streams", [{}])[0].get("nb_read_packets", 0))
    return frames, int(round(float(d.get("format", {}).get("duration", 0)) * 1000))


def font_option():
    for f in FONTS:
        if os.path.isfile(f):
            return "fontfile='" + f.replace(":", "\\:") + "':"
    return None


def encode_args(p, fps):
    return ["-c:v", "libx264", "-preset", p["preset"], "-crf", p["crf"], "-pix_fmt", "yuv420p", "-r", str(fps), "-an"]


def filter_for(k, item, fps, p, font):
    """Filter chain for input k. Images are scaled ONCE, then looped: most of the 50X speed comes from this."""
    W, H, fr = p["w"], p["h"], item["frames"]
    if item["type"] == "image":
        bw, bh = int(W * 1.12) // 2 * 2, int(H * 1.12) // 2 * 2
        span = max(fr - 1, 1)
        x = f"(in_w-out_w)*n/{span}" if item["direction"] == 0 else f"(in_w-out_w)*(1-n/{span})"
        return (f"[{k}:v]scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},setsar=1,"
                f"loop=loop={fr - 1}:size=1:start=0,setpts=N/({fps}*TB),crop={W}:{H}:x='{x}':y='(in_h-out_h)/2',"
                f"trim=end_frame={fr},format=yuv420p[s{k}]")
    if item["type"] == "video":
        return (f"[{k}:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
                f"trim=end_frame={fr},setpts=N/({fps}*TB),format=yuv420p[s{k}]")
    text = ""
    if font is not None:
        text = (f",drawtext={font}textfile={item['textfile']}:fontcolor=0xd8d2c4:fontsize={max(14, H // 22)}:"
                f"line_spacing=6:x=(w-tw)/2:y=(h-th)/2")
    return f"[{k}:v]trim=end_frame={fr},setpts=N/({fps}*TB){text},setsar=1,format=yuv420p[s{k}]"


def input_for(item, fps, p):
    if item["type"] == "image":
        return ["-i", item["path"]]
    if item["type"] == "video":
        return ["-stream_loop", "-1", "-i", item["path"]]
    return ["-f", "lavfi", "-i", f"color=c=0x1b1b22:s={p['w']}x{p['h']}:r={fps}"]


def render_chunk(items, out_name, fps, p, font, tmp):
    args, chains = [], []
    for k, it in enumerate(items):
        args += input_for(it, fps, p)
        chains.append(filter_for(k, it, fps, p, font))
    graph = ";\n".join(chains) + ";\n" + "".join(f"[s{k}]" for k in range(len(items))) + f"concat=n={len(items)}:v=1:a=0[c];\n[c]setpts=N/({fps}*TB)[v]"  # renumber: no frame dropped at joins
    with open(os.path.join(tmp, out_name + ".graph"), "w", encoding="utf-8") as fh:
        fh.write(graph)
    total = sum(it["frames"] for it in items)
    ff(args + ["-/filter_complex", out_name + ".graph", "-map", "[v]", "-frames:v", str(total)] + encode_args(p, fps) + [out_name],
       cwd=tmp)


def usable_assets(beat, assets, project):
    vs = beat.get("visual_source") or {}
    out = []
    for aid in vs.get("assets", []):
        a = assets.get(aid)
        if not a or a["status"] == "rejected" or a["kind"] not in ("image", "video"):
            continue
        rel = a.get("optimized_path") or a.get("raw_path")
        path = os.path.join(project, rel) if rel else None
        if path and os.path.isfile(path):
            out.append((a["kind"], path, aid))
    return out[:4]


def build(project, profile="50x", out_rel=None):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise FileNotFoundError("FFmpeg and ffprobe are needed on PATH")
    p = PROFILES[profile]
    proj = yp.load_json(yp.project_path(project, "project"))
    fps = proj["fps"]
    tl_path = yp.project_path(project, "timeline")
    if not os.path.isfile(tl_path):
        raise PreviewError("no production/timeline.json: run scripts/build_timeline.py first")
    tl = yp.load_json(tl_path)
    man = yp.load_json(yp.project_path(project, "beat_manifest"))
    beats = {b["id"]: b for b in man["beats"]}
    am_path = yp.project_path(project, "asset_manifest")
    assets = {a["id"]: a for a in yp.load_json(am_path)["assets"]} if os.path.isfile(am_path) else {}
    files = {f["id"]: f for f in proj["narration"]["files"]}
    narr = []
    for n in tl["narration"]:
        path = yp.resolve(project, files[n["file"]]["path"]) if n["file"] in files else None
        if not path or not os.path.isfile(path):
            raise PreviewError(f"narration {n['file']} not found: the preview uses the original recording only")
        narr.append((n, os.path.abspath(path), yp.sha256_file(path)))

    out_rel = out_rel or yp.PATHS["preview"]
    out_path = os.path.abspath(os.path.join(project, out_rel))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tlb = sorted(tl["beats"], key=lambda b: b["visual_start_frame"])
    font = font_option()
    t0 = time.time()
    coverage, placeholders, cursor = [], [], 0
    with tempfile.TemporaryDirectory(prefix="ytl_preview_") as tmp:
        items = []

        def card(frames, label):
            tf = f"card_{len(items):05d}.txt"
            with open(os.path.join(tmp, tf), "w", encoding="utf-8") as fh:
                fh.write(label)
            items.append({"type": "card", "frames": frames, "textfile": tf})

        for i, tb in enumerate(tlb):
            if tb["visual_start_frame"] > cursor:  # a gap the timeline leaves uncovered: show it, never hide it
                card(tb["visual_start_frame"] - cursor, "gap in the timeline")
            start = max(tb["visual_start_frame"], cursor)
            frames = tb["visual_end_frame"] - start
            if frames <= 0:
                continue
            beat = beats.get(tb["beat_id"], {})
            srcs = usable_assets(beat, assets, project)
            if srcs:
                n = len(srcs)
                parts = [frames // n + (1 if k < frames % n else 0) for k in range(n)]
                for k, ((kind, path, aid), fr) in enumerate(zip(srcs, parts)):
                    if fr > 0:
                        items.append({"type": kind, "frames": fr, "path": os.path.abspath(path), "direction": (i + k) % 2})
                coverage.append({"beat_id": tb["beat_id"], "frames": frames, "source": "assets", "assets": [s[2] for s in srcs]})
            else:
                vs = (beat.get("visual_source") or {}).get("type", "not chosen")
                card(frames, f"{tb['beat_id']}  ({vs})\n{(beat.get('visual_concept') or '')[:60]}")
                coverage.append({"beat_id": tb["beat_id"], "frames": frames, "source": "placeholder", "visual_source": vs})
                placeholders.append(tb["beat_id"])
            cursor = tb["visual_end_frame"]
        if tl["total_frames"] > cursor:
            card(tl["total_frames"] - cursor, "end of film")
        segs = []
        for c in range(0, len(items), CHUNK):
            name = f"chunk_{c // CHUNK:04d}.mp4"
            render_chunk(items[c:c + CHUNK], name, fps, p, font, tmp)
            segs.append(name)
        with open(os.path.join(tmp, "list.txt"), "w", encoding="utf-8") as fh:
            fh.writelines(f"file '{s}'\n" for s in segs)
        ff(["-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "video.mp4"], cwd=tmp)

        args = ["-i", "video.mp4"]
        for _, path, _ in narr:
            args += ["-i", path]
        chains = [f"[{k + 1}:a]aresample=48000,adelay={n['film_offset_ms']}:all=1[a{k}]" for k, (n, _, _) in enumerate(narr)]
        mix = "".join(f"[a{k}]" for k in range(len(narr))) + f"amix=inputs={len(narr)}:normalize=0:duration=longest[aout]"
        cap = yp.project_path(project, "captions") if tl["status"] == "final" else yp.project_path(project, "captions_provisional")
        sub = []
        if os.path.isfile(cap):
            args += ["-i", os.path.abspath(cap)]
            sub = ["-map", f"{len(narr) + 1}:s", "-c:s", "mov_text"]
        dur_s = f"{tl['film_duration_ms'] / 1000:.3f}"
        ff(args + ["-filter_complex", ";".join(chains + [mix]), "-map", "0:v", "-map", "[aout]"] + sub +
           ["-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-t", dur_s, "-movflags", "+faststart", out_path], cwd=tmp)
    render_s = time.time() - t0
    frames_out, dur_out = probe_frames_duration(out_path)
    after = [(n["file"], h, yp.sha256_file(path)) for n, path, h in narr]
    speed = (tl["film_duration_ms"] / 1000.0) / render_s if render_s > 0 else None
    report = {
        "schema": "yt-longform preview report 3.2",
        "created_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "mode": "FAST_FIRST_OUTPUT_MODE=50X", "profile": profile, "width": p["w"], "height": p["h"], "fps": fps,
        "output": out_rel.replace("\\", "/"), "output_sha256": yp.sha256_file(out_path),
        "timeline_status": tl["status"], "timeline_sha256": yp.sha256_file(tl_path),
        "beat_manifest_sha256": yp.sha256_file(yp.project_path(project, "beat_manifest")),
        "film_duration_ms": tl["film_duration_ms"], "expected_frames": tl["total_frames"], "rendered_frames": frames_out,
        "rendered_duration_ms": dur_out, "frames_match": frames_out == tl["total_frames"],
        "beats_total": len(tlb), "beats_with_assets": len(tlb) - len(placeholders), "placeholder_beats": placeholders,
        "complete": frames_out == tl["total_frames"] and len(coverage) == len(tlb),
        "narration": [{"file": f, "sha256_before": b, "sha256_after": a, "unchanged": a == b} for f, b, a in after],
        "render_seconds": round(render_s, 3), "speed_factor": round(speed, 2) if speed else None,
        "target_speed_factor": p["target_speed"],
        "target_met": (speed >= p["target_speed"]) if (speed and p["target_speed"]) else None,
        "coverage": coverage,
        "limitations": ["first-pass preview: no characters, custom 3D, grade, BGM or SFX; not the 1920x1080 master",
                        "the speed factor includes FFmpeg start-up, so short test films measure lower than long ones"]
                       + (["timeline is PROVISIONAL (script estimate): timing will change"] if tl["status"] != "final" else []),
    }
    yp.write_json(yp.project_path(project, "preview_report"), report)
    if not all(x["unchanged"] for x in report["narration"]):
        raise PreviewError("narration file changed during the preview build")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--profile", choices=sorted(PROFILES), default="50x")
    ap.add_argument("--out")
    a = ap.parse_args()
    try:
        r = build(a.project, a.profile, a.out)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(3)
    except PreviewError as e:
        print(f"preview failed: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"preview  {r['output']}  {r['rendered_frames']}/{r['expected_frames']} frames  "
          f"{r['beats_with_assets']}/{r['beats_total']} beats with assets  "
          f"rendered in {r['render_seconds']} s ({r['speed_factor']}x real time"
          + (f", 50X target {'met' if r['target_met'] else 'NOT met'}" if r["target_met"] is not None else "") + ")")
    if r["placeholder_beats"]:
        print("placeholders: " + ", ".join(r["placeholder_beats"]))
    sys.exit(0 if r["complete"] else 1)


if __name__ == "__main__":
    main()
