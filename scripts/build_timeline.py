#!/usr/bin/env python3
"""Build the VO-first master timeline from the original narration (phase 4, beat alignment).

Usage: python3 scripts/build_timeline.py <project folder> [--head-ms N] [--tail-ms N] [--max-chars N]

Reads project.json, production/beat_manifest.json, audio/audio_analysis.json and audio/alignment.json, and writes:
  - production/timeline.json;
  - captions/captions.srt, or captions/captions.PROVISIONAL.srt when the alignment is only an estimate.
The previous timeline is kept as production/timeline.prev.json.

Rules it applies (references/VO_FIRST_TIMELINE.md):
  - the narration files are placed untouched, in project order: never trimmed, stretched or padded inside;
  - a narration beat's audio interval is its alignment segments' real interval;
  - picture cuts fall in natural pauses: the midpoint of the pause, or around the visual-only beats that fill it;
  - picture boundaries are whole frames (fps from project.json); audio times stay in milliseconds;
  - captions come from the alignment. Word timings are grouped into phrases; segment-level text longer than
    --max-chars is split with interpolated times and labelled 'interpolated'. Nothing is called 'aligned'
    unless words were aligned;
  - a provisional alignment gives a provisional timeline, which fails the render gate.
The output has no timestamps, so the same inputs always give the same file.
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402


class BuildError(Exception):
    pass


def split_text(text, max_chars):
    """Split at clause punctuation first, then at spaces, into chunks of at most max_chars."""
    clauses = [c.strip() for c in re.split(r"(?<=[,;:.!?—])\s+", text.strip()) if c.strip()]
    chunks = []
    for clause in clauses:
        if chunks and len(chunks[-1]) + 1 + len(clause) <= max_chars:
            chunks[-1] += " " + clause
            continue
        line = ""
        for word in clause.split():
            if line and len(line) + 1 + len(word) > max_chars:
                chunks.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        if line:
            chunks.append(line)
    return chunks


def captions_for(beat, segs, offset, granularity, provisional, max_chars):
    out = []
    for seg_id in beat.get("alignment_segments", []):
        seg = segs[seg_id]
        words = seg.get("words") or []
        if granularity == "word" and words and not provisional:
            group = []
            for w in words:
                text = " ".join(x["w"] for x in group + [w])
                if group and (len(text) > max_chars or
                              (re.search(r"[.!?;:,—]$", group[-1]["w"]) and len(" ".join(x["w"] for x in group)) >= max_chars // 2)):
                    out.append((group[0]["start_ms"], group[-1]["end_ms"], " ".join(x["w"] for x in group), "aligned"))
                    group = []
                group.append(w)
            if group:
                out.append((group[0]["start_ms"], group[-1]["end_ms"], " ".join(x["w"] for x in group), "aligned"))
            continue
        label = "provisional" if provisional else "segment"
        text = seg["text"].strip()
        if len(text) <= max_chars:
            out.append((seg["start_ms"], seg["end_ms"], text, label))
            continue
        chunks = split_text(text, max_chars)
        total = sum(len(c) for c in chunks)
        t, span = seg["start_ms"], seg["end_ms"] - seg["start_ms"]
        for i, c in enumerate(chunks):
            end = seg["end_ms"] if i == len(chunks) - 1 else t + int(round(span * len(c) / total))
            out.append((t, end, c, "provisional" if provisional else "interpolated"))
            t = end
    return [{"id": f"{beat['id']}-C{i + 1:02d}", "start_ms": s + offset, "end_ms": e + offset, "text": txt, "timing": lab}
            for i, (s, e, txt, lab) in enumerate(out)]


def build(project_dir, head_ms=None, tail_ms=None, max_chars=None):
    P = lambda k: yp.project_path(project_dir, k)  # noqa: E731
    for key in ("project", "beat_manifest", "audio_analysis", "alignment"):
        if not os.path.isfile(P(key)):
            raise BuildError(f"missing {yp.PATHS[key]}")
    proj, man = yp.load_json(P("project")), yp.load_json(P("beat_manifest"))
    aa, al = yp.load_json(P("audio_analysis")), yp.load_json(P("alignment"))
    for key, data in (("project", proj), ("beat_manifest", man), ("audio_analysis", aa), ("alignment", al)):
        problems = yp.validate(data, yp.load_schema(yp.SCHEMA_FOR[key]))
        if problems:
            raise BuildError(f"{yp.PATHS[key]} is not valid: " + "; ".join(problems[:4]))

    fps = proj["fps"]
    tl_cfg = proj.get("timeline", {})
    head = tl_cfg.get("head_ms", 0) if head_ms is None else head_ms
    tail = tl_cfg.get("tail_ms", 0) if tail_ms is None else tail_ms
    max_chars = max_chars or proj.get("captions", {}).get("max_chars", 84)
    order = [f["id"] for f in proj["narration"]["files"]]
    analysed = {f["id"]: f for f in aa["files"]}
    aligned_sha = {f["id"]: f["sha256"] for f in al["files"]}
    for fid in order:
        if fid not in analysed:
            raise BuildError(f"narration file '{fid}' has not been analysed (scripts/analyze_narration.py)")
        if aligned_sha.get(fid) != analysed[fid]["sha256"]:
            raise BuildError(f"alignment for '{fid}' was made from a different audio file (sha256 mismatch)")
    provisional = al["method"] == "provisional_script" or al["confidence"] == "provisional"
    segs = {s["id"]: s for s in al["segments"]}
    beats = man["beats"]

    # 1. each narration beat: its file and file-relative speech interval
    rel = {}
    for b in beats:
        if b["kind"] != "narration":
            continue
        ids = b.get("alignment_segments") or []
        if not ids:
            raise BuildError(f"{b['id']}: narration beat has no alignment_segments")
        unknown = [i for i in ids if i not in segs]
        if unknown:
            raise BuildError(f"{b['id']}: unknown alignment segments {unknown}")
        files = {segs[i]["file"] for i in ids}
        if len(files) != 1:
            raise BuildError(f"{b['id']}: segments span several narration files")
        fid = files.pop()
        rel[b["id"]] = (fid, segs[ids[0]]["start_ms"], segs[ids[-1]]["end_ms"],
                        sum(segs[i]["end_ms"] - segs[i]["start_ms"] for i in ids))

    # 2. place narration files untouched, in project order; visual-only beats between files make the gap
    narr_idx = [i for i, b in enumerate(beats) if b["kind"] == "narration"]
    if not narr_idx:
        raise BuildError("no narration beats")
    file_seq = []
    for i in narr_idx:
        fid = rel[beats[i]["id"]][0]
        if not file_seq or file_seq[-1] != fid:
            if fid in file_seq:
                raise BuildError(f"beats of narration file '{fid}' are not contiguous")
            file_seq.append(fid)
    if file_seq != order:
        raise BuildError(f"beats use narration files in order {file_seq}, project.json lists {order}")
    hold = lambda b: b.get("hold_ms", 0)  # noqa: E731
    lead_hold = sum(hold(b) for b in beats[:narr_idx[0]])
    offset = {order[0]: lead_hold + head}
    for k in range(1, len(narr_idx)):
        p, q = narr_idx[k - 1], narr_idx[k]
        fa, fb = rel[beats[p]["id"]][0], rel[beats[q]["id"]][0]
        if fa != fb:
            offset[fb] = offset[fa] + analysed[fa]["duration_ms"] + sum(hold(b) for b in beats[p + 1:q])
    last_file = order[-1]
    last_file_end = offset[last_file] + analysed[last_file]["duration_ms"]
    trail_hold = sum(hold(b) for b in beats[narr_idx[-1] + 1:])
    film_ms = last_file_end + trail_hold + tail

    a_start, a_end = {}, {}
    for i in narr_idx:
        fid, s, e, _ = rel[beats[i]["id"]]
        if e > analysed[fid]["duration_ms"] or s < 0 or e <= s:
            raise BuildError(f"{beats[i]['id']}: alignment interval {s}-{e} ms is outside narration file '{fid}'")
        a_start[i], a_end[i] = offset[fid] + s, offset[fid] + e

    # 3. picture boundaries (ms), one per beat start, then the film end
    bounds = [0.0] * len(beats)
    t = 0.0
    for i in range(narr_idx[0]):
        bounds[i] = t
        t += hold(beats[i])
    bounds[narr_idx[0]] = t
    for k in range(1, len(narr_idx)):
        p, q = narr_idx[k - 1], narr_idx[k]
        a, b = a_end[p], a_start[q]
        if b < a and not beats[q].get("overlap_intentional"):
            raise BuildError(f"{beats[p]['id']} and {beats[q]['id']} overlap in the narration")
        H = sum(hold(x) for x in beats[p + 1:q])
        if b - a < H:
            raise BuildError(f"visual-only beats after {beats[p]['id']} need {H} ms; the pause is only {b - a} ms")
        x = a + (b - a - H) / 2.0
        for i in range(p + 1, q):
            bounds[i] = x
            x += hold(beats[i])
        bounds[q] = x
    t = float(last_file_end)
    for i in range(narr_idx[-1] + 1, len(beats)):
        bounds[i] = t
        t += hold(beats[i])
    frames = [yp.ms_to_frame(ms, fps) for ms in bounds] + [yp.total_frames(film_ms, fps)]
    for i in range(len(beats)):
        if frames[i + 1] <= frames[i]:
            raise BuildError(f"{beats[i]['id']} would be shorter than one frame")

    # 4. assemble
    out_beats, srt, n = [], [], 0
    for i, b in enumerate(beats):
        vs, ve = frames[i], frames[i + 1]
        entry = {"beat_id": b["id"], "kind": b["kind"], "file": None, "audio_start_ms": None, "audio_end_ms": None,
                 "speech_ms": 0, "pause_after_ms": 0, "visual_start_frame": vs, "visual_end_frame": ve,
                 "visual_start_ms": yp.frame_to_ms(vs, fps), "visual_end_ms": yp.frame_to_ms(ve, fps),
                 "transition": dict(b["transition"]), "captions": [], "bgm": b["sound"]["bgm"], "sfx": []}
        if b.get("overlap_intentional"):
            entry["overlap_intentional"] = True
        if b["kind"] == "narration":
            fid, _, _, speech = rel[b["id"]]
            nxt = next((j for j in narr_idx if j > i), None)
            entry.update(file=fid, audio_start_ms=a_start[i], audio_end_ms=a_end[i], speech_ms=speech,
                         pause_after_ms=(a_start[nxt] if nxt is not None else film_ms) - a_end[i])
            if b["captions"]["mode"] == "narration":
                entry["captions"] = captions_for(b, segs, offset[fid], al["granularity"], provisional, max_chars)
        for s in b["sound"]["sfx"]:
            cue = s.get("cue", "visual_start")
            if cue == "visual_start":
                at = entry["visual_start_ms"]
            elif cue in b.get("alignment_segments", []):
                at = offset[rel[b["id"]][0]] + segs[cue]["start_ms"]
            else:
                raise BuildError(f"{b['id']}: sfx '{s['id']}' cue '{cue}' is not one of this beat's segments or 'visual_start'")
            entry["sfx"].append({"id": s["id"], "at_ms": at + s.get("offset_ms", 0), "event": s["event"], "trigger": s["trigger"]})
        for c in entry["captions"]:
            n += 1
            srt.append(f"{n}\n{yp.srt_time(c['start_ms'])} --> {yp.srt_time(c['end_ms'])}\n{c['text']}\n")
        out_beats.append(entry)

    limitations = list(al.get("limitations", []))
    if provisional:
        limitations.append("PROVISIONAL: timings are estimated from the script, not measured from the audio. Planning only; not valid for render or captions.")
    elif al["granularity"] != "word":
        limitations.append(f"Captions are timed per {al['granularity']} from the alignment, not per word.")
    n_interp = sum(c["timing"] == "interpolated" for b in out_beats for c in b["captions"])
    if n_interp:
        limitations.append(f"{n_interp} caption chunk(s) split from a longer segment have interpolated (not measured) times.")
    timeline = {
        "schema_version": yp.SCHEMA_VERSION, "status": "provisional" if provisional else "final", "fps": fps,
        "alignment": {"method": al["method"], "confidence": al["confidence"], "granularity": al["granularity"]},
        "head_ms": head, "tail_ms": tail, "film_duration_ms": film_ms, "total_frames": frames[-1],
        "narration": [{"file": fid, "sha256": analysed[fid]["sha256"], "film_offset_ms": offset[fid],
                       "duration_ms": analysed[fid]["duration_ms"],
                       "film_end_ms": offset[fid] + analysed[fid]["duration_ms"]} for fid in order],
        "beats": out_beats, "limitations": limitations,
    }
    return timeline, "\n".join(srt), provisional


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--head-ms", type=int)
    ap.add_argument("--tail-ms", type=int)
    ap.add_argument("--max-chars", type=int)
    a = ap.parse_args()
    try:
        timeline, srt, provisional = build(a.project, a.head_ms, a.tail_ms, a.max_chars)
    except BuildError as e:
        sys.exit(f"FAIL: {e}")
    path = yp.project_path(a.project, "timeline")
    if os.path.isfile(path):
        old = yp.load_json(path)
        if old != timeline:
            yp.write_json(os.path.join(os.path.dirname(path), "timeline.prev.json"), old)
    yp.write_json(path, timeline)
    cap = yp.project_path(a.project, "captions_provisional" if provisional else "captions")
    os.makedirs(os.path.dirname(cap), exist_ok=True)
    with open(cap, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(srt + ("\n" if srt else ""))
    m, s = divmod(timeline["film_duration_ms"] / 1000.0, 60)
    print(f"{timeline['status'].upper()} timeline: {len(timeline['beats'])} beats, {int(m)}:{s:06.3f}, "
          f"{timeline['total_frames']} frames at {timeline['fps']} fps -> {yp.PATHS['timeline']}, {os.path.relpath(cap, a.project)}")
    for line in timeline["limitations"]:
        print("  limitation:", line)


if __name__ == "__main__":
    main()
