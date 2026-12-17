#!/usr/bin/env python3
"""Measure an original narration file without modifying it (VO-first timeline, phase 3).

Usage:
  python3 scripts/analyze_narration.py <audio file> --id <file id> --out <project>/audio/audio_analysis.json
          [--noise -40] [--min-silence 0.35]

It reads the file only: it hashes the file before and after analysis and fails if anything changed. Results:
  - container, codec, duration, sample rate, channels, bit depth (ffprobe);
  - integrated loudness, loudness range and true peak (ffmpeg ebur128), sample peak (volumedetect);
  - silence regions (ffmpeg silencedetect), with the speech regions as their complement.
If the output file exists, the entry with the same id is replaced and other files' entries are kept.
Needs FFmpeg and FFprobe on PATH. Without them it exits with code 3 and names what is missing; it never guesses.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def tool_version(exe):
    out = run([exe, "-version"]).stdout.splitlines()
    return out[0] if out else "unknown"


def probe(path, ffprobe):
    r = run([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    if r.returncode:
        raise SystemExit(f"ffprobe could not read {path}: {r.stderr.strip()[-300:]}")
    data = json.loads(r.stdout)
    audio = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if not audio:
        raise SystemExit(f"{path} has no audio stream")
    return data["format"], audio[0]


def measure(path, ffmpeg, noise_db, min_silence):
    r = run([ffmpeg, "-hide_banner", "-nostats", "-i", path, "-vn",
             "-af", f"ebur128=peak=true,volumedetect,silencedetect=noise={noise_db}dB:d={min_silence}", "-f", "null", "-"])
    err = r.stderr
    if r.returncode:
        raise SystemExit(f"ffmpeg analysis failed: {err.strip()[-300:]}")
    summary = err[err.rfind("Summary:"):] if "Summary:" in err else ""

    def num(pattern, text):
        m = re.search(pattern, text)
        return float(m.group(1)) if m else None

    lufs = num(r"I:\s+(-?[\d.]+|-inf) LUFS", summary)
    lra = num(r"LRA:\s+(-?[\d.]+) LU", summary)
    tpk = num(r"Peak:\s+(-?[\d.]+) dBFS", summary)
    peak = num(r"max_volume:\s+(-?[\d.]+) dB", err)
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*(-?[\d.]+)", err)]
    return lufs, lra, tpk, peak, starts, ends


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("--id", required=True, help="narration file id, as in project.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--noise", type=float, default=-40.0, help="silence threshold in dB (default -40)")
    ap.add_argument("--min-silence", type=float, default=0.35, help="shortest silence in seconds (default 0.35)")
    a = ap.parse_args()

    ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not (ffmpeg and ffprobe):
        print("NOT RUN: " + ", ".join(n for n, p in (("ffmpeg", ffmpeg), ("ffprobe", ffprobe)) if not p) + " not on PATH")
        sys.exit(3)
    src = os.path.abspath(a.audio)
    if not os.path.isfile(src):
        sys.exit(f"narration file not found: {a.audio}")
    if os.path.abspath(a.out) == src:
        sys.exit("refusing: --out is the narration file itself")

    before = yp.sha256_file(src)
    size = os.path.getsize(src)
    fmt, st = probe(src, ffprobe)
    duration_ms = int(round(float(st.get("duration") or fmt["duration"]) * 1000))
    lufs, lra, tpk, peak, s_starts, s_ends = measure(src, ffmpeg, a.noise, a.min_silence)
    after = yp.sha256_file(src)

    silences = []
    for i, s in enumerate(s_starts):
        e = s_ends[i] if i < len(s_ends) else duration_ms / 1000.0
        silences.append({"start_ms": max(0, int(round(s * 1000))), "end_ms": min(duration_ms, int(round(e * 1000)))})
    speech, cursor = [], 0
    for sp in silences:
        if sp["start_ms"] > cursor:
            speech.append({"start_ms": cursor, "end_ms": sp["start_ms"]})
        cursor = max(cursor, sp["end_ms"])
    if cursor < duration_ms:
        speech.append({"start_ms": cursor, "end_ms": duration_ms})

    entry = {
        "id": a.id, "path": a.audio.replace("\\", "/"), "sha256": before, "size_bytes": size,
        "container": fmt.get("format_name", "unknown"), "codec": st.get("codec_name", "unknown"),
        "duration_ms": duration_ms, "sample_rate": int(st.get("sample_rate", 0)), "channels": int(st.get("channels", 0)),
        "bit_depth": int(st["bits_per_raw_sample"]) if str(st.get("bits_per_raw_sample", "")).isdigit()
                     else (int(st["bits_per_sample"]) if st.get("bits_per_sample") else None),
        "integrated_lufs": lufs, "loudness_range_lu": lra, "true_peak_dbtp": tpk, "peak_dbfs": peak,
        "silences": silences, "speech_regions": speech,
        "speech_detection": f"complement of ffmpeg silencedetect ({a.noise:g} dB, {a.min_silence:g} s); not a speech classifier",
        "unchanged_after_analysis": before == after,
    }
    data = yp.load_json(a.out) if os.path.isfile(a.out) else {"schema_version": yp.SCHEMA_VERSION, "files": []}
    data["files"] = [f for f in data.get("files", []) if f.get("id") != a.id] + [entry]
    data["tools"] = {"ffprobe": tool_version(ffprobe), "ffmpeg": tool_version(ffmpeg)}
    data["analysed_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    problems = yp.validate(data, yp.load_schema("audio_analysis"))
    if problems:
        sys.exit("analysis does not match schemas/audio_analysis.schema.json: " + "; ".join(problems[:5]))
    yp.write_json(a.out, data)
    print(f"{a.id}: {duration_ms} ms, {entry['sample_rate']} Hz, {entry['channels']} ch, {entry['codec']}, "
          f"I={lufs} LUFS, TP={tpk} dBTP, {len(silences)} silences; source unchanged: {before == after}")
    if before != after:
        sys.exit("FAIL: the narration file changed during analysis")


if __name__ == "__main__":
    main()
