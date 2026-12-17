#!/usr/bin/env python3
"""Unit and integration tests for the yt-longform 3.2 asset-first layers (Python 3.9+, stdlib unittest).

Usage: python3 tests/test_v32.py [-v]
  - Unit tests use canned provider responses: no network.
  - Integration tests need FFmpeg (generated test tones and test-pattern images, never real media); without it they
    are skipped, never passed.
  - Live provider tests run only with YTL_NETWORK_TESTS=1 (they download a few small CC0/CC BY files to a temp folder).
"""
import copy, io, json, os, shutil, subprocess, sys, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402
import validate_project as vp  # noqa: E402
import build_timeline as bt  # noqa: E402
import asset_fetch as af  # noqa: E402
import asset_optimize as ao  # noqa: E402
import build_preview as bp  # noqa: E402
import new_episode as ne  # noqa: E402
from asset_license import classify  # noqa: E402
from test_v31 import write_tone_wav  # noqa: E402

EXAMPLE = os.path.join(ROOT, "examples", "production_project_example")
AF_EXAMPLE = os.path.join(ROOT, "examples", "asset_first_example")
HAVE_FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
NETWORK = os.environ.get("YTL_NETWORK_TESTS") == "1"
SPANS = [(300, 3100), (3500, 6600), (7400, 13400), (14100, 17200), (19400, 24100), (24400, 25500)]


def quiet(fn, *a, **k):
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        return fn(*a, **k)


# ---------------------------------------------------------------- licences
class TestLicence(unittest.TestCase):
    CASES = [("CC0", "allowed", False), ("CC0 1.0", "allowed", False), ("Public domain", "allowed", False),
             ("Public Domain Mark", "allowed", False), ("PD-old-100", "allowed", False), ("No restrictions", "allowed", False),
             ("CC BY 4.0", "allowed", True), ("CC BY 2.0", "allowed", True), ("Attribution 3.0", "allowed", True),
             ("CC BY-SA 4.0", "conditional", True), ("CC BY-SA 3.0", "conditional", True),
             ("CC BY-NC 4.0", "rejected", True), ("CC BY-NC-SA 2.0", "rejected", True), ("CC BY-ND 4.0", "rejected", True),
             ("CC BY-NC-ND 3.0", "rejected", True), ("GFDL", "rejected", False), ("", "rejected", False),
             ("All rights reserved", "rejected", False), ("some custom terms", "rejected", False), ("owner", "allowed", False)]

    def test_policy_table(self):
        for raw, cat, attrib in self.CASES:
            d = classify(raw)
            self.assertEqual(d["category"], cat, f"{raw!r}: {d}")
            if cat != "rejected":
                self.assertEqual(d["attribution_required"], attrib, raw)

    def test_share_alike_needs_owner_opt_in(self):
        self.assertEqual(classify("CC BY-SA 4.0")["category"], "conditional")
        d = classify("CC BY-SA 4.0", allow_share_alike=True)
        self.assertEqual((d["category"], d["share_alike"], d["attribution_required"]), ("allowed", True, True))

    def test_noncommercial_never_allowed_even_with_opt_in(self):
        self.assertEqual(classify("CC BY-NC-SA 4.0", allow_share_alike=True)["category"], "rejected")


# ---------------------------------------------------------------- schemas and examples
class TestSchemas(unittest.TestCase):
    def test_example_asset_manifest_valid(self):
        self.assertEqual(yp.validate(yp.load_json(os.path.join(AF_EXAMPLE, "asset_manifest.json")), yp.load_schema("asset_manifest")), [])

    def test_example_visual_sources_valid(self):
        vs = yp.load_schema("beat")["properties"]["visual_source"]
        for k, v in yp.load_json(os.path.join(AF_EXAMPLE, "beat_visual_sources.json")).items():
            if not k.startswith("_"):
                self.assertEqual(yp.validate(v, vs), [], k)

    def test_visual_source_rejects_unknown_type(self):
        vs = yp.load_schema("beat")["properties"]["visual_source"]
        self.assertTrue(yp.validate({"type": "ai_generated"}, vs))

    def test_project_schema_accepts_31_and_rejects_bad_32(self):
        s = yp.load_schema("project")
        p = yp.load_json(os.path.join(EXAMPLE, "project.json"))
        self.assertEqual(yp.validate(p, s), [])
        bad = copy.deepcopy(p)
        bad["schema_version"] = "3.3"
        self.assertTrue(yp.validate(bad, s))
        bad = copy.deepcopy(p)
        bad.update(schema_version="3.2", production={"mode": "everything_custom", "fast_first_output_mode": "50X",
                                                     "custom_3d_policy": "allowed"})
        self.assertTrue(yp.validate(bad, s))

    def test_manifest_rejects_missing_licence(self):
        m = yp.load_json(os.path.join(AF_EXAMPLE, "asset_manifest.json"))
        del m["assets"][0]["license"]
        self.assertTrue(yp.validate(m, yp.load_schema("asset_manifest")))


# ---------------------------------------------------------------- episode folders
class TestNewEpisode(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ytl32-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_creates_complete_asset_first_project(self):
        folder, created = ne.build(self.tmp, "SEX DIARY", 2, "Who wrote the Kama Sutra?", ["D:/narration/ep02.wav"])
        self.assertEqual(os.path.basename(folder), "sex-diary_ep02_who-wrote-the-kama-sutra")
        for d in ne.SUBDIRS:
            self.assertTrue(os.path.isdir(os.path.join(folder, d)), d)
        p = yp.load_json(yp.project_path(folder, "project"))
        self.assertEqual(yp.validate(p, yp.load_schema("project")), [])
        self.assertEqual((p["schema_version"], p["production"]["mode"], p["production"]["fast_first_output_mode"]),
                         ("3.2", "asset_first", "50X"))
        self.assertTrue(p["features"]["asset_first"] and p["features"]["fast_first_output"])
        self.assertFalse(p["asset_policy"]["allow_share_alike"])
        self.assertEqual(p["narration"]["policy"], "original_only")
        self.assertEqual(p["narration"]["files"][0]["path"], "D:/narration/ep02.wav")
        self.assertEqual(yp.validate(yp.load_json(yp.project_path(folder, "asset_manifest")), yp.load_schema("asset_manifest")), [])
        self.assertIn("README.md", created)
        r = {i["id"]: i["status"] for i in vp.run(folder, "plan").items}
        self.assertNotIn("FAIL", [r.get("P0"), r.get("S.asset_manifest"), r.get("AS1"), r.get("AS2"), r.get("AS3")])

    def test_never_overwrites(self):
        folder, _ = ne.build(self.tmp, "SEX DIARY", 3, "Test", ["n.wav"])
        p = yp.project_path(folder, "project")
        with open(p, "a", encoding="utf-8") as fh:
            fh.write("\n")
        before = yp.sha256_file(p)
        _, created = ne.build(self.tmp, "SEX DIARY", 3, "Test", ["other.wav"])
        self.assertEqual(created, [])
        self.assertEqual(yp.sha256_file(p), before)


# ---------------------------------------------------------------- fetch (canned responses, no network)
COMMONS_PAGE = {"query": {"pages": {"1": {"index": 1, "title": "File:Temple relief.jpg", "imageinfo": [{
    "url": "https://upload.example/orig.jpg", "thumburl": "https://upload.example/2560px.jpg", "width": 5000, "height": 3000,
    "thumbwidth": 2560, "thumbheight": 1536, "size": 9000000, "mime": "image/jpeg",
    "descriptionurl": "https://commons.wikimedia.org/wiki/File:Temple_relief.jpg",
    "extmetadata": {"LicenseShortName": {"value": "CC BY 4.0"}, "LicenseUrl": {"value": "https://creativecommons.org/licenses/by/4.0"},
                    "Artist": {"value": "<a href='//x'>Jane &amp; Doe</a>"}}}]}}}}


class FetchCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ytl32-")
        self.dir, _ = ne.build(self.tmp, "SEX DIARY", 9, "Fetch test", ["n.wav"])
        self._http, self._dl = af.http_json, af.download
        self.downloads = []

        def fake_download(url, dest, max_mb=300, md5=None):
            if "evil" in url:
                raise af.FetchError("bad")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(b"fake-bytes:" + url.encode())
            self.downloads.append(url)
            return 11 + len(url)
        af.download = fake_download

    def tearDown(self):
        af.http_json, af.download = self._http, self._dl
        shutil.rmtree(self.tmp, ignore_errors=True)

    def canned(self, data):
        af.http_json = lambda url, params=None, retries=2: copy.deepcopy(data)

    def manifest(self):
        return yp.load_json(yp.project_path(self.dir, "asset_manifest"))


class TestFetch(FetchCase):
    def test_commons_candidate_parsing(self):
        self.canned(COMMONS_PAGE)
        c = af.commons_get("Temple relief.jpg")
        self.assertEqual(c["creator"], "Jane & Doe")
        self.assertEqual(c["download_url"], "https://upload.example/2560px.jpg")  # wide original fetched at max width
        self.assertEqual((c["width"], c["kind"], c["license_raw"]), (2560, "image", "CC BY 4.0"))

    def test_commons_busy_error_is_reported_not_parsed(self):
        self.canned({"error": {"code": "badvalue", "info": "nope"}})
        with self.assertRaises(af.FetchError):
            af.commons_get("x.jpg")

    def test_register_records_licence_credit_and_hash(self):
        self.canned(COMMONS_PAGE)
        e = af.register(self.dir, af.commons_get("Temple relief.jpg"), "relief")
        m = self.manifest()
        self.assertEqual(yp.validate(m, yp.load_schema("asset_manifest")), [])
        self.assertEqual(m["assets"][0]["id"], "relief")
        self.assertEqual(e["raw_path"], "assets/raw/image/relief.jpg")
        self.assertEqual(e["sha256"], yp.sha256_file(os.path.join(self.dir, e["raw_path"])))
        self.assertTrue(e["license"]["attribution_required"])
        with open(yp.project_path(self.dir, "attribution"), encoding="utf-8") as fh:
            credits = fh.read()
        self.assertIn(e["attribution"], credits)
        self.assertIn("Jane & Doe", e["attribution"])

    def test_noncommercial_refused_and_nothing_written(self):
        page = copy.deepcopy(COMMONS_PAGE)
        page["query"]["pages"]["1"]["imageinfo"][0]["extmetadata"]["LicenseShortName"]["value"] = "CC BY-NC 2.0"
        self.canned(page)
        with self.assertRaises(PermissionError):
            af.register(self.dir, af.commons_get("x.jpg"))
        self.assertEqual(self.downloads, [])
        self.assertEqual(self.manifest()["assets"], [])

    def test_share_alike_needs_project_opt_in(self):
        page = copy.deepcopy(COMMONS_PAGE)
        page["query"]["pages"]["1"]["imageinfo"][0]["extmetadata"]["LicenseShortName"]["value"] = "CC BY-SA 4.0"
        self.canned(page)
        with self.assertRaises(PermissionError):
            af.register(self.dir, af.commons_get("x.jpg"))
        p = yp.load_json(yp.project_path(self.dir, "project"))
        p["asset_policy"]["allow_share_alike"] = True
        yp.write_json(yp.project_path(self.dir, "project"), p)
        e = af.register(self.dir, af.commons_get("x.jpg"))
        self.assertTrue(e["license"]["share_alike"])

    def test_duplicate_refused(self):
        self.canned(COMMONS_PAGE)
        af.register(self.dir, af.commons_get("x.jpg"))
        with self.assertRaises(af.FetchError):
            af.register(self.dir, af.commons_get("x.jpg"))

    def test_polyhaven_texture_set_and_unsafe_names(self):
        info = {"name": "Sandstone", "type": 1, "authors": {"Rob Tuytel": "All"}}
        files = {"Diffuse": {"1k": {"jpg": {"url": "https://dl.example/t/s_diff_1k.jpg", "md5": "a", "size": 5}}},
                 "nor_gl": {"1k": {"jpg": {"url": "https://dl.example/t/s_nor_gl_1k.jpg", "md5": "b", "size": 5}}}}
        af.http_json = lambda url, params=None, retries=2: copy.deepcopy(info if "/info/" in url else files)
        c = af.polyhaven_get("sandstone")
        self.assertEqual((c["kind"], c["license_raw"], len(c["files"])), ("texture", "CC0", 2))
        e = af.register(self.dir, c, "sand")
        self.assertTrue(os.path.isdir(os.path.join(self.dir, e["raw_path"])))
        self.assertEqual(e["sha256"], yp.sha256_path(os.path.join(self.dir, e["raw_path"])))
        c2 = copy.deepcopy(c)
        c2["provider_id"] = "other"
        c2["files"] = [("../../escape.jpg", "https://dl.example/x.jpg", None, 1)]
        with self.assertRaises(af.FetchError):
            af.register(self.dir, c2)

    def test_add_local_needs_owner_confirmation_and_never_moves_source(self):
        src = os.path.join(self.tmp, "still.png")
        with open(src, "wb") as fh:
            fh.write(b"owner-still")
        before = yp.sha256_file(src)
        args = ["add-local", self.dir, "--path", src, "--kind", "image", "--title", "Still", "--creator", "Owner", "--license", "owner"]
        self.assertEqual(quiet(af.main, args), 2)
        self.assertEqual(quiet(af.main, args + ["--owner-confirmed"]), 0)
        self.assertTrue(os.path.isfile(src))
        self.assertEqual(yp.sha256_file(src), before)
        e = self.manifest()["assets"][0]
        self.assertTrue(e["owner_confirmed_rights"])
        self.assertEqual(yp.sha256_file(os.path.join(self.dir, e["raw_path"])), before)
        self.assertEqual(quiet(af.main, ["add-local", self.dir, "--path", src, "--kind", "image", "--title", "x",
                                         "--creator", "y", "--license", "CC BY-ND 4.0"]), 2)


# ---------------------------------------------------------------- validator
class TestValidatorAssets(FetchCase):
    def setUp(self):
        super().setUp()
        self.canned(COMMONS_PAGE)
        af.register(self.dir, af.commons_get("x.jpg"), "relief")
        man = yp.load_json(yp.project_path(self.dir, "beat_manifest"))
        ex = yp.load_json(os.path.join(EXAMPLE, "production", "beat_manifest.json"))
        man.update(sections=ex["sections"], beats=ex["beats"])
        yp.write_json(yp.project_path(self.dir, "beat_manifest"), man)
        self.set_sources({b["id"]: {"type": "asset", "assets": ["relief"]} for b in ex["beats"]})

    def set_sources(self, mapping):
        man = yp.load_json(yp.project_path(self.dir, "beat_manifest"))
        for b in man["beats"]:
            if b["id"] in mapping:
                b["visual_source"] = mapping[b["id"]]
            else:
                b.pop("visual_source", None)
        yp.write_json(yp.project_path(self.dir, "beat_manifest"), man)

    def status(self, cid, gate="plan"):
        r = {i["id"]: i for i in vp.run(self.dir, gate).items}
        self.assertIn(cid, r, f"{cid} did not run")
        return r[cid]["status"], r[cid]["detail"]

    def test_baseline_passes(self):
        for cid in ("AS0", "AS1", "AS2", "AS3", "AS4", "AS5"):
            self.assertEqual(self.status(cid)[0], "PASS", (cid, self.status(cid)))

    def test_rejected_licence_fails(self):
        m = self.manifest()
        m["assets"][0]["license"]["raw"] = "CC BY-NC 4.0"
        yp.write_json(yp.project_path(self.dir, "asset_manifest"), m)
        self.assertEqual(self.status("AS1")[0], "FAIL")

    def test_missing_credit_fails(self):
        with open(yp.project_path(self.dir, "attribution"), "w", encoding="utf-8") as fh:
            fh.write("# Asset credits\n")
        self.assertEqual(self.status("AS2")[0], "FAIL")

    def test_changed_asset_file_fails(self):
        with open(os.path.join(self.dir, "assets/raw/image/relief.jpg"), "ab") as fh:
            fh.write(b"x")
        self.assertEqual(self.status("AS3")[0], "FAIL")

    def test_missing_asset_file_fails_from_timeline_gate(self):
        os.remove(os.path.join(self.dir, "assets/raw/image/relief.jpg"))
        self.assertEqual(self.status("AS3", "plan")[0], "WARN")
        self.assertEqual(self.status("AS3", "timeline")[0], "FAIL")

    def test_unknown_asset_reference_fails(self):
        self.set_sources({"B002": {"type": "asset", "assets": ["nope"]}})
        self.assertEqual(self.status("AS4")[0], "FAIL")

    def test_beat_without_visual_source_warns_then_fails_at_render(self):
        self.set_sources({"B002": {"type": "asset", "assets": ["relief"]}})
        self.assertEqual(self.status("AS4", "plan")[0], "WARN")
        self.assertEqual(self.status("AS4", "render")[0], "FAIL")

    def test_custom_3d_needs_justification(self):
        self.set_sources({"B002": {"type": "custom_3d"}})
        self.assertEqual(self.status("AS5")[0], "FAIL")
        self.set_sources({"B002": {"type": "custom_3d", "custom_3d_justification": "No image of the reconstructed plan exists anywhere."}})
        self.assertEqual(self.status("AS5")[0], "PASS")

    def test_preview_required_before_render(self):
        self.assertEqual(self.status("PV1", "plan")[0], "NOT RUN")
        self.assertEqual(self.status("PV1", "timeline")[0], "WARN")
        self.assertEqual(self.status("PV1", "render")[0], "FAIL")


class TestBackwardCompatibility32(unittest.TestCase):
    def test_31_example_unchanged_and_asset_checks_not_run(self):
        items = vp.run(EXAMPLE, "plan").items
        self.assertEqual([i for i in items if i["status"] == "FAIL"], [])
        r = {i["id"]: i["status"] for i in items}
        self.assertEqual(r["S.asset_manifest"], "NOT RUN")
        self.assertEqual(r["PV1"], "NOT RUN")
        self.assertNotIn("AS1", r)

    def test_30_folder_still_passes(self):
        tmp = tempfile.mkdtemp(prefix="ytl32-")
        try:
            self.assertEqual(vp.run(tmp, "render").items[0]["status"], "PASS")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


# ---------------------------------------------------------------- integration (FFmpeg)
@unittest.skipUnless(HAVE_FFMPEG, "FFmpeg/FFprobe not on PATH")
class TestIntegrationPreview(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ytl32-")
        self.dir = os.path.join(self.tmp, "film")
        shutil.copytree(EXAMPLE, self.dir)
        P = lambda k: yp.project_path(self.dir, k)  # noqa: E731
        self.P = P
        proj = yp.load_json(P("project"))
        proj["schema_version"] = "3.2"
        proj["features"].update(asset_first=True, fast_first_output=True)
        proj["production"] = {"mode": "asset_first", "fast_first_output_mode": "50X", "custom_3d_policy": "only_when_necessary"}
        proj["asset_policy"] = {"allow_share_alike": False}
        self.wav = os.path.join(self.dir, "audio", "narration_original.wav")
        write_tone_wav(self.wav, SPANS, 26000)
        self.narr_hash = yp.sha256_file(self.wav)
        proj["narration"]["files"][0]["sha256"] = self.narr_hash
        yp.write_json(P("project"), proj)
        os.remove(P("audio_analysis"))
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "analyze_narration.py"), self.wav, "--id", "narration_01",
                        "--out", P("audio_analysis"), "--min-silence", "0.25"], check=True, capture_output=True)
        f = yp.load_json(P("audio_analysis"))["files"][0]
        al = yp.load_json(P("alignment"))
        al.update(method="manual_audio_assisted", tool="test: speech regions", confidence="medium")
        al["files"][0]["sha256"] = self.narr_hash
        for seg, sp in zip(al["segments"], f["speech_regions"]):
            seg.update(start_ms=sp["start_ms"], end_ms=sp["end_ms"])
        yp.write_json(P("alignment"), al)
        yp.write_json(P("asset_manifest"), {"schema_version": "3.2", "policy": {"allow_share_alike": False}, "assets": []})
        tl, srt, _ = bt.build(self.dir)
        yp.write_json(P("timeline"), tl)
        with open(P("captions"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(srt + "\n")
        self.timeline = tl
        self.images = []
        for i, src in enumerate(["testsrc2=s=1600x900", "testsrc=s=900x1600", "smptebars=s=1280x720"]):
            img = os.path.join(self.tmp, f"still_{i}.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-frames:v", "1", img], check=True)
            self.assertEqual(quiet(af.main, ["add-local", self.dir, "--path", img, "--kind", "image", "--title", f"Test pattern {i}",
                                             "--creator", "test", "--license", "CC0", "--asset-id", f"img{i}"]), 0)
        clip = os.path.join(self.tmp, "clip.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=25:d=1.5", "-pix_fmt", "yuv420p", clip], check=True)
        self.assertEqual(quiet(af.main, ["add-local", self.dir, "--path", clip, "--kind", "video", "--title", "Test clip",
                                         "--creator", "test", "--license", "CC0", "--asset-id", "clip0"]), 0)
        man = yp.load_json(P("beat_manifest"))
        sources = {"B001": {"type": "asset", "assets": ["clip0"]}, "B002": {"type": "asset", "assets": ["img0", "img1"]},
                   "B003": {"type": "asset_with_characters", "assets": ["img2"]}, "B004": {"type": "characters"},
                   "B005": {"type": "custom_3d", "custom_3d_justification": "No existing image shows the reconstructed plan."}}
        for b in man["beats"]:
            if b["id"] in sources:
                b["visual_source"] = sources[b["id"]]
        yp.write_json(P("beat_manifest"), man)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_optimize_keeps_raw_and_records_copies(self):
        raws = {a["id"]: yp.sha256_path(os.path.join(self.dir, a["raw_path"]))
                for a in yp.load_json(self.P("asset_manifest"))["assets"]}
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "asset_optimize.py"), self.dir], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        m = yp.load_json(self.P("asset_manifest"))
        self.assertEqual(yp.validate(m, yp.load_schema("asset_manifest")), [])
        for a in m["assets"]:
            self.assertEqual(a["status"], "optimized")
            self.assertEqual(yp.sha256_path(os.path.join(self.dir, a["raw_path"])), raws[a["id"]], "raw file modified")
            out = os.path.join(self.dir, a["optimized_path"])
            self.assertTrue(os.path.isfile(out))
            self.assertEqual(a["optimized_sha256"], yp.sha256_file(out))
        img1 = next(a for a in m["assets"] if a["id"] == "img1")
        self.assertEqual((img1["width"], img1["height"]), (900, 1600))  # never upscaled, orientation kept
        clip = next(a for a in m["assets"] if a["id"] == "clip0")
        self.assertTrue(abs(clip["duration_ms"] - 1500) <= 100, clip["duration_ms"])

    def test_complete_frame_exact_preview_and_gate(self):
        subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "asset_optimize.py"), self.dir], check=True, capture_output=True)
        rep = bp.build(self.dir, "50x")
        self.assertTrue(rep["complete"])
        self.assertEqual(rep["rendered_frames"], self.timeline["total_frames"])
        self.assertTrue(abs(rep["rendered_duration_ms"] - self.timeline["film_duration_ms"]) <= 40, rep["rendered_duration_ms"])
        self.assertEqual(rep["placeholder_beats"], ["B004", "B005", "B006"])
        self.assertEqual(rep["beats_with_assets"], 3)
        self.assertTrue(all(n["unchanged"] for n in rep["narration"]))
        self.assertEqual(yp.sha256_file(self.wav), self.narr_hash, "narration modified")
        self.assertIsNotNone(rep["speed_factor"])
        out = os.path.join(self.dir, rep["output"])
        streams = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height", "-of", "json", out],
                                 capture_output=True, text=True).stdout
        kinds = [s["codec_type"] for s in json.loads(streams)["streams"]]
        self.assertEqual(sorted(kinds), ["audio", "subtitle", "video"])
        r = {i["id"]: i for i in vp.run(self.dir, "timeline").items}
        self.assertEqual(r["PV1"]["status"], "PASS", r["PV1"]["detail"])
        self.assertIn(r["PV2"]["status"], ("PASS", "WARN"))  # speed is measured, never assumed
        for cid in ("AS1", "AS2", "AS3", "AS5"):
            self.assertEqual(r[cid]["status"], "PASS", (cid, r[cid]["detail"]))
        # editing the timeline makes the preview stale
        tl = yp.load_json(self.P("timeline"))
        tl["limitations"].append("edited")
        yp.write_json(self.P("timeline"), tl)
        r = {i["id"]: i for i in vp.run(self.dir, "render").items}
        self.assertEqual(r["PV1"]["status"], "FAIL")
        self.assertIn("timeline changed", r["PV1"]["detail"])

    def test_review_profile_and_missing_narration_refused(self):
        rep = bp.build(self.dir, "review", "preview/review.mp4")
        self.assertEqual((rep["width"], rep["height"], rep["complete"]), (1280, 720, True))
        self.assertIsNone(rep["target_met"])
        os.remove(self.wav)
        with self.assertRaises(bp.PreviewError):
            bp.build(self.dir, "50x")


# ---------------------------------------------------------------- live providers (opt-in)
@unittest.skipUnless(NETWORK, "set YTL_NETWORK_TESTS=1 to run live provider tests")
class TestLiveProviders(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ytl32net-")
        self.dir, _ = ne.build(self.tmp, "SEX DIARY", 99, "Network test", ["n.wav"])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_search_all_providers(self):
        self.assertTrue(af.commons_search("temple sculpture", "image", 3))
        self.assertTrue(af.openverse_search("temple", "image", 3))
        self.assertTrue(af.openverse_search("bells", "audio", 3))
        self.assertTrue(af.polyhaven_search("sandstone", "texture", 3))
        self.assertTrue(af.polyhaven_search("sunset", "hdri", 3))

    def test_download_cc0_texture_and_openverse_image(self):
        e = af.register(self.dir, af.polyhaven_get("sandstone_blocks_05", resolution="1k"), "sand")
        self.assertEqual(e["license"]["id"], "CC0")
        self.assertTrue(os.path.isdir(os.path.join(self.dir, e["raw_path"])))
        cands = [c for c in af.openverse_search("temple carving", "image", 10)
                 if classify(c["license_raw"])["category"] == "allowed"]
        self.assertTrue(cands)
        e2 = af.register(self.dir, af.openverse_get(cands[0]["provider_id"], kind="image"), "ov")
        self.assertGreater(e2["bytes"], 1000)
        m = yp.load_json(yp.project_path(self.dir, "asset_manifest"))
        self.assertEqual(yp.validate(m, yp.load_schema("asset_manifest")), [])


if __name__ == "__main__":
    unittest.main()
