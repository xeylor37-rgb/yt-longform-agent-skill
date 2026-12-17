#!/usr/bin/env python3
"""Unit and integration tests for the yt-longform 3.1 layers (Python 3.9+, stdlib unittest).

Usage: python3 tests/test_v31.py [-v]
Each test copies examples/production_project_example to a temporary folder, changes one thing, and checks that
scripts/validate_project.py or scripts/build_timeline.py reports exactly that problem. The integration tests
generate a short test-tone WAV (not narration) and need FFmpeg; without it they are skipped, never passed.
"""
import copy, json, math, os, re, shutil, struct, subprocess, sys, tempfile, unittest, wave

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import ytl_project as yp  # noqa: E402
import validate_project as vp  # noqa: E402
import build_timeline as bt  # noqa: E402

EXAMPLE = os.path.join(ROOT, "examples", "production_project_example")
HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


class ProjectCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ytl31-")
        self.dir = os.path.join(self.tmp, "film")
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def path(self, key):
        return yp.project_path(self.dir, key)

    def load(self, key):
        return yp.load_json(self.path(key))

    def save(self, key, data):
        yp.write_json(self.path(key), data)

    def change(self, key, fn):
        data = self.load(key)
        fn(data)
        self.save(key, data)

    def results(self, gate="plan"):
        return {i["id"]: i for i in vp.run(self.dir, gate).items}

    def assertStatus(self, cid, status, gate="plan", contains=None):
        r = self.results(gate)
        self.assertIn(cid, r, f"check {cid} did not run")
        self.assertEqual(r[cid]["status"], status, f"{cid}: {r[cid]['detail']}")
        if contains:
            self.assertIn(contains, r[cid]["detail"])

    def rebuild(self):
        tl, srt, prov = bt.build(self.dir)
        self.save("timeline", tl)
        with open(self.path("captions_provisional" if prov else "captions"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(srt + "\n")
        return tl


# ---------------------------------------------------------------- baseline
class TestExampleBaseline(ProjectCase):
    def test_example_passes_plan_gate(self):
        fails = [i for i in vp.run(self.dir, "plan").items if i["status"] == "FAIL"]
        self.assertEqual(fails, [])

    def test_all_example_files_match_their_schemas(self):
        for key in yp.SCHEMA_FOR:
            self.assertEqual(yp.validate(self.load(key), yp.load_schema(yp.SCHEMA_FOR[key])), [], key)

    def test_timeline_build_is_deterministic(self):
        self.assertEqual(bt.build(self.dir)[0], self.load("timeline"))

    def test_render_gate_refuses_unapproved_example(self):
        r = self.results("render")
        self.assertEqual(r["V5"]["status"], "FAIL")
        self.assertEqual(r["A2"]["status"], "FAIL")  # narration media is never bundled


# ---------------------------------------------------------------- visual anchor
class TestVisualAnchor(ProjectCase):
    def test_anchor_manifest_schema_rejects_bad_level(self):
        self.change("anchors", lambda d: d["anchors"][0].update(level="hero"))
        self.assertStatus("S.anchors", "FAIL")

    def test_missing_anchor_manifest_detected(self):
        os.remove(self.path("anchors"))
        self.assertStatus("S.anchors", "WARN", "plan", "missing")
        self.assertStatus("S.anchors", "FAIL", "render", "missing")

    def test_two_primary_anchors_fail(self):
        self.change("anchors", lambda d: d["anchors"].append(dict(copy.deepcopy(d["anchors"][0]), id="primary2")))
        self.assertStatus("V3", "FAIL", contains="2 primary anchors")

    def test_missing_parent_fails(self):
        self.change("anchors", lambda d: d["anchors"][1].update(parent="nope"))
        self.assertStatus("V3", "FAIL", contains="does not exist")

    def test_scene_under_character_fails(self):
        self.change("anchors", lambda d: d["anchors"][-1].update(parent="cast_sheet"))
        self.assertStatus("V3", "FAIL", contains="scene anchor must sit under")

    def test_environment_claimed_twice_fails(self):
        self.change("anchors", lambda d: d["anchors"][2]["applies_to"].update(environments=["courtyard_dawn"]))
        self.assertStatus("V3", "FAIL", contains="claimed by")

    def test_scene_beat_in_other_environment_fails(self):
        self.change("anchors", lambda d: d["anchors"][-1]["applies_to"].update(beats=["B002"]))
        self.assertStatus("V3", "FAIL", contains="another environment")

    def test_character_reference_must_be_approved_sheet(self):
        self.change("anchors", lambda d: d["anchors"][4].update(image="visual/anchors/redrawn_cast.png"))
        self.assertStatus("V4", "FAIL", contains="approved reference must be")

    def test_character_reference_hash_checked(self):
        self.change("anchors", lambda d: d["anchors"][4].update(sha256="0" * 64))
        self.assertStatus("V4", "FAIL", contains="does not match the bundled approved sheet")

    def test_character_anchor_unknown_cast_id(self):
        self.change("anchors", lambda d: d["anchors"][4]["applies_to"]["characters"].append("dj_with_headphones"))
        self.assertStatus("V4", "FAIL", contains="not a cast id")

    def test_style_configuration_validated(self):
        self.change("visual_style", lambda d: d["palette"]["colors"][0].update(hex="amber"))
        self.assertStatus("S.visual_style", "FAIL")
        self.change("visual_style", lambda d: (d["palette"]["colors"][0].update(hex="#D6971B"), d.update(applies_to="thumbnail")))
        self.assertStatus("S.visual_style", "FAIL")

    def test_unfilled_template_fails(self):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "init_project.py"), os.path.join(self.tmp, "new"),
                        "--title", "t", "--narration", "audio/n.wav"], check=True, capture_output=True)
        r = {i["id"]: i["status"] for i in vp.run(os.path.join(self.tmp, "new")).items}
        self.assertEqual(r["S.visual_style"], "FAIL")

    def test_approval_state_requires_owner_record(self):
        self.change("anchors", lambda d: d.update(status="approved"))
        self.assertStatus("V5", "FAIL", contains="without a recorded owner approval")

    def test_approve_script_refuses_without_owner_confirmation(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "anchors.py"), self.dir, "approve"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.load("anchors")["status"], "proposed")

    def test_freeze_then_style_drift_detected(self):
        s = os.path.join(ROOT, "scripts", "anchors.py")
        subprocess.run([sys.executable, s, self.dir, "approve", "--owner-confirmed", "--note", "owner approved in test chat"], check=True, capture_output=True)
        subprocess.run([sys.executable, s, self.dir, "freeze"], check=True, capture_output=True)
        self.assertStatus("V5", "PASS")
        self.change("visual_style", lambda d: d.update(lighting="Flat studio light everywhere, no motivation."))
        self.assertStatus("V5", "FAIL", contains="style drift")

    def test_failed_anchor_check_fails(self):
        self.change("anchors", lambda d: d["anchors"][1]["checks"].update(identity="fail"))
        self.assertStatus("V6", "FAIL", contains="identity failed")


# ---------------------------------------------------------------- beats
class TestBeats(ProjectCase):
    def test_beat_schema_rejects_missing_field(self):
        self.change("beat_manifest", lambda d: d["beats"][1].pop("focal_point"))
        self.assertStatus("S.beat_manifest", "FAIL")

    def test_beat_schema_rejects_bad_id(self):
        self.change("beat_manifest", lambda d: d["beats"][1].update(id="beat-2"))
        self.assertStatus("S.beat_manifest", "FAIL")

    def test_duplicate_beat_ids(self):
        self.change("beat_manifest", lambda d: d["beats"][2].update(id="B002"))
        self.assertStatus("B2", "FAIL", contains="B002")

    def test_missing_narration_detected(self):
        self.change("beat_manifest", lambda d: d["beats"][1].update(narration_text="  "))
        self.assertStatus("B3", "FAIL", contains="without narration_text")

    def test_missing_visual_purpose_detected(self):
        self.change("beat_manifest", lambda d: d["beats"][2].update(visual_concept="TBD - something nice"))
        self.assertStatus("B4", "FAIL", contains="placeholder")

    def test_decorative_visual_rejected(self):
        self.change("beat_manifest", lambda d: d["beats"][2]["continuity"].update(adds_information=False))
        self.assertStatus("B4", "FAIL", contains="decoration")

    def test_unknown_section(self):
        self.change("beat_manifest", lambda d: d["beats"][3].update(section_id="S09"))
        self.assertStatus("B5", "FAIL", contains="unknown section")

    def test_non_contiguous_section(self):
        self.change("beat_manifest", lambda d: d["beats"][5].update(section_id="S01"))
        self.assertStatus("B5", "FAIL", contains="not contiguous")

    def test_empty_section(self):
        self.change("beat_manifest", lambda d: d["sections"].append({"id": "S03", "title": "empty"}))
        self.assertStatus("B5", "FAIL", contains="has no beats")

    def test_character_must_come_from_cast_and_rig(self):
        self.change("beat_manifest", lambda d: d["beats"][1]["characters"][0].update(pose="moonwalk"))
        self.assertStatus("B6", "FAIL", contains="pose 'moonwalk'")

    def test_throat_clearing_opening_warned(self):
        self.change("beat_manifest", lambda d: d["beats"][1].update(narration_text="In this video we will explore the Kama Sutra."))
        self.assertStatus("B7", "WARN")

    def test_beat_without_production_record(self):
        self.change("beat_manifest", lambda d: d["production"].pop("B003"))
        self.assertStatus("B9", "FAIL", contains="no production record")

    def test_unassigned_narration_segment(self):
        self.change("beat_manifest", lambda d: d["beats"][5].update(alignment_segments=["A005"]))
        self.assertStatus("B9", "FAIL", contains="'A006' belongs to no beat")

    def test_produced_stage_without_outputs(self):
        self.change("beat_manifest", lambda d: d["production"]["B002"]["stages"]["visual"].update(status="produced"))
        self.assertStatus("B9", "FAIL", contains="lists no outputs")

    def test_produced_outputs_must_exist(self):
        self.change("beat_manifest", lambda d: d["production"]["B002"]["stages"]["visual"].update(status="produced", outputs=["out/b002.mp4"]))
        self.assertStatus("B9", "FAIL", contains="outputs not found")

    def test_stale_beat_detected_and_stamp_clears_it(self):
        os.makedirs(os.path.join(self.dir, "out"))
        open(os.path.join(self.dir, "out", "b003.png"), "wb").close()
        script = os.path.join(ROOT, "scripts", "beat_regen.py")
        self.change("beat_manifest", lambda d: d["production"]["B003"]["stages"]["visual"].update(status="produced", outputs=["out/b003.png"]))
        subprocess.run([sys.executable, script, self.dir, "stamp", "B003", "--note", "test build"], check=True, capture_output=True)
        self.assertStatus("B10", "PASS")
        self.change("beat_manifest", lambda d: d["beats"][2].update(camera="static wide"))
        self.assertStatus("B10", "WARN", "plan", "B003")
        self.assertStatus("B10", "FAIL", "render", "B003")
        subprocess.run([sys.executable, script, self.dir, "stamp", "B003", "--note", "rebuilt"], check=True, capture_output=True)
        self.assertStatus("B10", "PASS")
        log = open(self.path("regeneration_log"), encoding="utf-8").read().splitlines()
        self.assertEqual(len(log), 2)
        self.assertEqual(self.load("beat_manifest")["production"]["B003"]["revision"], 2)

    def test_mark_only_touches_named_beat(self):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "beat_regen.py"), self.dir, "mark", "B004",
                        "--stage", "visual", "--reason", "lamp colour drift"], check=True, capture_output=True)
        prod = self.load("beat_manifest")["production"]
        self.assertEqual(prod["B004"]["stages"]["visual"]["status"], "needs_regen")
        self.assertTrue(all(prod[b]["stages"]["visual"]["status"] == "planned" for b in prod if b != "B004"))


# ---------------------------------------------------------------- VO-first timeline
class TestTimeline(ProjectCase):
    def test_audio_duration_must_be_positive(self):
        self.change("audio_analysis", lambda d: d["files"][0].update(duration_ms=0))
        self.assertStatus("S.audio_analysis", "FAIL")

    def test_timeline_duration_against_original_narration(self):
        self.change("timeline", lambda d: d["narration"][0].update(duration_ms=25000, film_end_ms=27000))
        self.assertStatus("T6", "FAIL", contains="!= measured 26000")

    def test_film_must_not_end_before_narration(self):
        self.change("timeline", lambda d: d.update(film_duration_ms=27000))
        self.assertStatus("T6", "FAIL", contains="before the narration ends")

    def test_negative_timestamp(self):
        self.change("timeline", lambda d: d["beats"][1]["captions"][0].update(start_ms=-40))
        self.assertStatus("T2", "FAIL")

    def test_invalid_start_end(self):
        self.change("timeline", lambda d: d["beats"][3].update(audio_end_ms=d["beats"][3]["audio_start_ms"]))
        self.assertStatus("T3", "FAIL", contains="audio end is not after start")

    def test_timeline_continuity_gap(self):
        self.change("timeline", lambda d: d["beats"][2].update(visual_start_frame=d["beats"][2]["visual_start_frame"] + 3))
        self.assertStatus("T4", "FAIL", contains="gap or overlap")

    def test_frame_rounding_validated(self):
        self.change("timeline", lambda d: d["beats"][2].update(visual_start_ms=d["beats"][2]["visual_start_ms"] + 7))
        self.assertStatus("T4", "FAIL", contains="does not match its frame")
        self.change("timeline", lambda d: (d["beats"][2].update(visual_start_ms=d["beats"][2]["visual_start_ms"] - 7), d.update(total_frames=d["total_frames"] + 1)))
        self.assertStatus("T4", "FAIL", contains="ceil(")

    def test_unintended_overlap_detected(self):
        self.change("timeline", lambda d: d["beats"][2].update(audio_start_ms=d["beats"][1]["audio_end_ms"] - 200))
        self.assertStatus("T5", "FAIL", contains="overlap")

    def test_intentional_overlap_allowed(self):
        self.change("timeline", lambda d: d["beats"][2].update(audio_start_ms=d["beats"][1]["audio_end_ms"] - 200, overlap_intentional=True))
        self.assertStatus("T5", "PASS")

    def test_overlap_in_alignment_refused_by_builder(self):
        self.change("alignment", lambda d: d["segments"][2].update(start_ms=6000))
        with self.assertRaises(bt.BuildError):
            bt.build(self.dir)
        self.assertStatus("A3", "FAIL", contains="overlaps")

    def test_caption_bounds(self):
        self.change("timeline", lambda d: d["beats"][1]["captions"][-1].update(end_ms=d["beats"][2]["audio_start_ms"] + 500))
        self.assertStatus("T9", "FAIL", contains="outside its beat's speech window")

    def test_aligned_label_needs_word_alignment(self):
        self.change("timeline", lambda d: d["beats"][1]["captions"][0].update(timing="aligned"))
        self.assertStatus("T9", "FAIL", contains="without word-level alignment")

    def test_scene_to_beat_alignment(self):
        self.change("timeline", lambda d: d["beats"].insert(2, d["beats"].pop(3)))
        self.assertStatus("T10", "FAIL")

    def test_cut_inside_speech_detected(self):
        def move(d):
            b, n = d["beats"][1], d["beats"][2]
            f = yp.ms_to_frame(b["audio_end_ms"] - 1000, 30)
            b["visual_end_frame"] = n["visual_start_frame"] = f
            b["visual_end_ms"] = n["visual_start_ms"] = yp.frame_to_ms(f, 30)
        self.change("timeline", move)
        self.assertStatus("T8", "FAIL", contains="inside speech")

    def test_beat_audio_must_match_alignment(self):
        self.change("timeline", lambda d: d["beats"][3].update(audio_start_ms=d["beats"][3]["audio_start_ms"] + 100))
        self.assertStatus("T7", "FAIL")

    def test_stale_timeline_detected(self):
        self.change("alignment", lambda d: d["segments"][3].update(end_ms=17000))
        self.assertStatus("T13", "WARN", "plan")

    def test_provisional_alignment_cannot_carry_word_times(self):
        def prov(d):
            d.update(method="provisional_script", confidence="provisional", granularity="word")
        self.change("alignment", prov)
        self.assertStatus("A3", "FAIL", contains="manufactured")

    def test_provisional_timeline_plans_but_fails_timeline_gate(self):
        self.change("alignment", lambda d: d.update(method="provisional_script", confidence="provisional"))
        tl = self.rebuild()
        self.assertEqual(tl["status"], "provisional")
        self.assertTrue(all(c["timing"] == "provisional" for b in tl["beats"] for c in b["captions"]))
        self.assertTrue(os.path.isfile(self.path("captions_provisional")))
        self.assertStatus("T12", "WARN", "plan")
        self.assertStatus("T12", "FAIL", "timeline")
        self.assertStatus("A4", "FAIL", "timeline")

    def test_visual_only_beat_must_fit_natural_pause(self):
        self.change("beat_manifest", lambda d: d["beats"][4].update(hold_ms=5000))
        with self.assertRaises(bt.BuildError) as cm:
            bt.build(self.dir)
        self.assertIn("pause is only", str(cm.exception))

    def test_alignment_from_other_audio_refused(self):
        self.change("alignment", lambda d: d["files"][0].update(sha256="f" * 64))
        with self.assertRaises(bt.BuildError):
            bt.build(self.dir)
        self.assertStatus("A3", "FAIL", contains="does not match the analysed narration")

    def test_sfx_timed_from_alignment(self):
        tl = self.load("timeline")
        b6 = next(b for b in tl["beats"] if b["beat_id"] == "B006")
        al = {s["id"]: s for s in self.load("alignment")["segments"]}
        self.assertEqual(b6["sfx"][0]["at_ms"], tl["narration"][0]["film_offset_ms"] + al["A006"]["start_ms"])


# ---------------------------------------------------------------- integration with real audio (FFmpeg)
def write_tone_wav(path, spans_ms, total_ms, rate=48000):
    """A test tone where spans_ms are 'speech' (440 Hz) and the rest is silence. Not narration."""
    frames = bytearray()
    for i in range(int(total_ms * rate / 1000)):
        t = i * 1000.0 / rate
        on = any(a <= t < b for a, b in spans_ms)
        frames += struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate)) if on else 0)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(frames))


@unittest.skipUnless(HAVE_FFMPEG, "FFmpeg/FFprobe not on PATH")
class TestIntegrationAudio(ProjectCase):
    def test_analyse_align_build_validate_with_real_audio(self):
        spans = [(300, 3100), (3500, 6600), (7400, 13400), (14100, 17200), (19400, 24100), (24400, 25500)]  # every silence >= 0.25 s
        wav = os.path.join(self.dir, "audio", "narration_original.wav")
        write_tone_wav(wav, spans, 26000)
        before = yp.sha256_file(wav)
        out = self.path("audio_analysis")
        os.remove(out)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_narration.py"), wav, "--id", "narration_01",
                            "--out", out, "--min-silence", "0.25"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(yp.sha256_file(wav), before, "analysis modified the narration file")
        f = self.load("audio_analysis")["files"][0]
        self.assertEqual(f["sha256"], before)
        self.assertTrue(f["unchanged_after_analysis"])
        self.assertTrue(abs(f["duration_ms"] - 26000) <= 1, f["duration_ms"])
        self.assertEqual((f["sample_rate"], f["channels"]), (48000, 1))
        self.assertIsNotNone(f["integrated_lufs"])
        self.assertEqual(len(f["speech_regions"]), len(spans))
        for (a, b), sp in zip(spans, f["speech_regions"]):
            self.assertLess(abs(sp["start_ms"] - a), 60)
            self.assertLess(abs(sp["end_ms"] - b), 60)
        # manual audio-assisted alignment from the measured speech regions (honestly labelled)
        def align(d):
            d.update(method="manual_audio_assisted", tool="test: speech regions from analyze_narration.py", confidence="medium")
            d["files"][0]["sha256"] = before
            for seg, sp in zip(d["segments"], f["speech_regions"]):
                seg.update(start_ms=sp["start_ms"], end_ms=sp["end_ms"])
            # A005/A006 are separated by a 300 ms pause in the tone
        self.change("alignment", align)
        self.change("project", lambda d: d["narration"]["files"][0].update(sha256=before))
        tl = self.rebuild()
        self.assertEqual(tl["status"], "final")
        self.assertEqual(tl["narration"][0]["duration_ms"], f["duration_ms"])
        r = {i["id"]: i for i in vp.run(self.dir, "timeline").items}
        self.assertEqual(r["A2"]["status"], "PASS", r["A2"]["detail"])
        self.assertEqual([i for i in r.values() if i["status"] == "FAIL"], [])
        # replacing the narration after analysis is caught
        write_tone_wav(wav, spans[:3], 26000)
        self.assertStatus("A2", "FAIL", "timeline", "modified or replaced")

    def test_two_narration_files_with_visual_only_gap(self):
        a = os.path.join(self.dir, "audio", "part1.wav")
        b = os.path.join(self.dir, "audio", "part2.wav")
        write_tone_wav(a, [(200, 1800)], 2000)
        write_tone_wav(b, [(100, 2600)], 3000)
        out = self.path("audio_analysis")
        os.remove(out)
        for fid, p in (("part1", a), ("part2", b)):
            subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_narration.py"), p, "--id", fid, "--out", out],
                           check=True, capture_output=True)
        an = {x["id"]: x for x in self.load("audio_analysis")["files"]}
        self.change("project", lambda d: d["narration"].update(files=[
            {"id": "part1", "path": "audio/part1.wav", "sha256": an["part1"]["sha256"], "source": "original_recording"},
            {"id": "part2", "path": "audio/part2.wav", "sha256": an["part2"]["sha256"], "source": "original_recording"}]))

        def man(d):
            keep = [x for x in d["beats"] if x["id"] in ("B002", "B005", "B006")]
            keep[0].update(alignment_segments=["P1"], narration_text="Part one.")
            keep[2].update(alignment_segments=["P2"], narration_text="Part two.")
            keep[1].update(section_id="S01"); keep[2].update(section_id="S01")
            keep[2]["sound"]["sfx"] = []
            d["beats"] = keep
            d["sections"] = [{"id": "S01", "title": "one"}]
            d["production"] = {k: v for k, v in d["production"].items() if k in ("B002", "B005", "B006")}
        self.change("beat_manifest", man)
        self.change("anchors", lambda d: (d["anchors"][-1]["applies_to"].update(beats=["B006"]),
                                          d["anchors"][0]["applies_to"].update(sections=["S01"])))
        self.save("alignment", {"schema_version": "3.1", "method": "manual_audio_assisted", "tool": "test", "confidence": "medium",
                                "granularity": "sentence",
                                "files": [{"id": k, "sha256": an[k]["sha256"]} for k in ("part1", "part2")],
                                "segments": [{"id": "P1", "file": "part1", "start_ms": 200, "end_ms": 1800, "text": "Part one."},
                                             {"id": "P2", "file": "part2", "start_ms": 100, "end_ms": 2600, "text": "Part two."}]})
        tl = self.rebuild()
        n = {x["file"]: x for x in tl["narration"]}
        self.assertEqual(n["part2"]["film_offset_ms"], n["part1"]["film_end_ms"] + 800)  # B005 hold fills the gap exactly
        self.assertEqual(tl["film_duration_ms"], n["part2"]["film_end_ms"] + tl["tail_ms"])
        fails = [i for i in vp.run(self.dir, "timeline").items if i["status"] == "FAIL"]
        self.assertEqual(fails, [])


# ---------------------------------------------------------------- backward compatibility
class TestBackwardCompatibility(unittest.TestCase):
    def test_3_0_project_without_project_json_passes(self):
        tmp = tempfile.mkdtemp(prefix="ytl30-")
        try:
            os.makedirs(os.path.join(tmp, "src"))
            with open(os.path.join(tmp, "index.html"), "w") as fh:
                fh.write("<!doctype html>")
            shutil.copy(os.path.join(ROOT, "examples", "character_scene_examples", "scene_cast_example.json"), tmp)
            items = vp.run(tmp, "render").items
            self.assertFalse([i for i in items if i["status"] == "FAIL"], items)
            self.assertEqual({i["id"]: i["status"] for i in items}["P1"], "NOT RUN")
            self.assertEqual([i["status"] for i in vp.run(tmp, "plan", require_v31=True).items][0], "FAIL")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_init_project_never_overwrites(self):
        tmp = tempfile.mkdtemp(prefix="ytlinit-")
        try:
            film = os.path.join(tmp, "film")
            shutil.copytree(EXAMPLE, film)
            before = {k: yp.sha256_file(yp.project_path(film, k)) for k in ("project", "visual_style", "anchors", "beat_manifest")}
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "init_project.py"), film, "--title", "x",
                                "--narration", "audio/other.wav"], capture_output=True, text=True, check=True)
            self.assertIn("kept", r.stdout)
            after = {k: yp.sha256_file(yp.project_path(film, k)) for k in before}
            self.assertEqual(before, after)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_features_can_be_switched_off(self):
        tmp = tempfile.mkdtemp(prefix="ytloff-")
        try:
            subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "init_project.py"), tmp, "--title", "x", "--narration", "a.wav",
                            "--no-visual-anchor", "--no-beats", "--no-vo-first"], check=True, capture_output=True)
            items = vp.run(tmp, "render").items
            self.assertFalse([i for i in items if i["status"] == "FAIL"], items)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_character_system_unchanged(self):
        self.assertEqual(len(yp.cast_ids()), 14)
        self.assertEqual(len(yp.rig_poses()), 16)
        self.assertEqual(len(yp.rig_expressions()), 10)
        sheet = yp.sha256_file(os.path.join(ROOT, yp.APPROVED_SHEET))
        self.assertTrue(sheet.startswith("7d62db31dcb7003dfae9"), sheet)
        bible = open(os.path.join(ROOT, "references", "CHARACTER_DESIGN_BIBLE.md"), encoding="utf-8").read()
        self.assertIn(sheet[:20], bible)

    def test_scene_cast_example_still_valid(self):
        d = json.load(open(os.path.join(ROOT, "examples", "character_scene_examples", "scene_cast_example.json"), encoding="utf-8"))
        cast, poses, exprs = set(yp.cast_ids()), set(yp.rig_poses()), set(yp.rig_expressions())
        for shot in d["shots"]:
            for c in shot["cast"]:
                self.assertIn(c["id"], cast)
                self.assertIn(c["pose"], poses)
                self.assertIn(c["expr"], exprs)

    def test_six_adapters_structurally_valid(self):
        for a in ["claude-code", "codex", "opencode", "gemini-cli", "cursor", "github-copilot"]:
            text = open(os.path.join(ROOT, "adapters", a, "README.md"), encoding="utf-8").read()
            self.assertRegex(text, r"^# Adapter: ", a)
            for row in ("| install |", "| verify discovery |", "| invoke |", "## Capability mapping", "## yt-longform 3.1 production layers"):
                self.assertIn(row, text, f"{a}: {row}")
            self.assertRegex(text, r"never uploads, schedules or publishes SEX DIARY videos", a)
            self.assertNotRegex(text, r"(?i)\b(deepseek|ATLASCLOUD|xai tts)\b", a)

    def test_no_publishing_or_narration_synthesis_introduced(self):
        bad = re.compile(r"(?i)(videos\.insert|youtube_upload|schedule (the )?upload|tts\.generate|clone the (narrator'?s )?voice|"
                         r"ATLASCLOUD_API_KEY|seedream|omni flash|minimax)")
        allowed = {"references/VOX_TECHNIQUE_ADOPTION_ANALYSIS.md", "tests/test_v31.py", "tests/test_skill.py"}
        hits = []
        for d, dirs, fs in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in {".git", "__pycache__", "out", "node_modules"}]
            for f in fs:
                rel = os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/")
                if rel in allowed or not f.endswith((".md", ".py", ".json", ".js", ".ps1", ".sh", ".html")):
                    continue
                if bad.search(open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()):
                    hits.append(rel)
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
