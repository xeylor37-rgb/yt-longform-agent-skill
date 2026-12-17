#!/usr/bin/env python3
"""Find, download and register free, licence-checked assets for an asset-first film (references/ASSET_FIRST_PRODUCTION.md).

Providers (no account or API key needed; standard library only):
  commons     Wikimedia Commons: photos, paintings, maps, archival scans, video (webm), audio
  openverse   Openverse: openly licensed images and audio indexed from Flickr, museums, Freesound and others
  polyhaven   Poly Haven: CC0 HDRIs, PBR texture sets and 3D models (glTF)
  local       a file the owner supplies (add-local); copied in, never moved or changed

Commands:
  search  --provider P --kind K --query "..." [--limit 10] [--json]
  get     <project> --provider P --id <provider id> [--kind K] [--asset-id ID] [--resolution 1k|2k|4k] [--max-width 2560]
  add-local <project> --path FILE --kind K --title T --creator C --license L [--source-url U] [--asset-id ID] [--owner-confirmed]
  attribution <project>      rebuild assets/ATTRIBUTION.md from the manifest
  list    <project>

Kinds: image, video, audio (commons, openverse), hdri, texture, model (polyhaven).
Every download is classified by scripts/asset_license.py first. Rejected licences (NonCommercial, NoDerivatives, unknown)
are refused; CC BY-SA is refused unless project.json sets asset_policy.allow_share_alike (the owner's decision).
Downloads go to assets/raw/<kind>/ and are recorded in assets/asset_manifest.json with source, licence, credit and SHA-256.
Exit codes: 0 ok, 2 licence refused, 3 network or provider error, 4 bad input.
"""
import argparse, datetime, hashlib, html, json, os, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ytl_project as yp  # noqa: E402
from asset_license import classify  # noqa: E402

USER_AGENT = "yt-longform-asset-tool/3.2 (open-source Agent Skill; asset-first documentary production)"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
OPENVERSE_API = "https://api.openverse.org/v1"
POLYHAVEN_API = "https://api.polyhaven.com"
OV_PATH = {"image": "images", "audio": "audio"}
PH_TYPE = {"hdri": "hdris", "texture": "textures", "model": "models"}
PROVIDER_NAME = {"commons": "Wikimedia Commons", "openverse": "Openverse", "polyhaven": "Poly Haven", "local": "owner-supplied"}
KINDS = ("image", "video", "audio", "hdri", "texture", "model", "other")
DEFAULT_MAX_MB = 300


class FetchError(Exception):
    pass


# ---------------------------------------------------------------- http
def http_json(url, params=None, retries=2):
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
            raise FetchError(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
            raise FetchError(f"network error reaching {urllib.parse.urlsplit(url).netloc}: {e}")
        except ValueError:
            raise FetchError(f"{urllib.parse.urlsplit(url).netloc} did not return JSON")


def download(url, dest, max_mb=DEFAULT_MAX_MB, md5=None):
    """Stream url to dest (via a .part file). Checks the size limit and, when the provider gives one, the MD5."""
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    part = dest + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    h, n = hashlib.md5(), 0
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(part, "wb") as out:
            length = int(r.headers.get("Content-Length") or 0)
            if length and length > max_mb * 1048576:
                raise FetchError(f"file is {length / 1048576:.0f} MB, over the {max_mb} MB limit")
            for block in iter(lambda: r.read(1 << 16), b""):
                n += len(block)
                if n > max_mb * 1048576:
                    raise FetchError(f"download passed the {max_mb} MB limit")
                h.update(block)
                out.write(block)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        if os.path.exists(part):
            os.remove(part)
        raise FetchError(f"download failed: {e}")
    except FetchError:
        if os.path.exists(part):
            os.remove(part)
        raise
    if n == 0:
        os.remove(part)
        raise FetchError("empty download")
    if md5 and h.hexdigest() != md5:
        os.remove(part)
        raise FetchError("MD5 does not match the provider's value")
    os.replace(part, dest)
    return n


# ---------------------------------------------------------------- helpers
def strip_html(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def slug(s, n=48):
    s = re.sub(r"[^a-z0-9]+", "_", (s or "").lower()).strip("_")
    return (s[:n].rstrip("_")) or "asset"


def ext_of(url, default=""):
    e = os.path.splitext(urllib.parse.urlsplit(url).path)[1].lower()
    return e if re.fullmatch(r"\.[a-z0-9]{1,5}", e or "") else default


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def credit_line(title, creator, lic, provider, source_url):
    url = f" ({lic['url']})" if lic.get("url") else ""
    who = creator or "unknown creator"
    return f"“{title}” by {who}, {lic['id']}{url}, via {PROVIDER_NAME[provider]}: {source_url}"


# ---------------------------------------------------------------- providers: search -> candidate dicts
def _commons_candidate(p, max_width):
    ii = (p.get("imageinfo") or [{}])[0]
    md = ii.get("extmetadata", {})
    g = lambda k: strip_html(md.get(k, {}).get("value", ""))  # noqa: E731
    mime = ii.get("mime", "")
    kind = "video" if mime.startswith("video/") else "audio" if mime.startswith("audio/") or mime == "application/ogg" else "image"
    use_thumb = kind == "image" and ii.get("thumburl") and ii.get("width", 0) > max_width
    return {"provider": "commons", "provider_id": p["title"], "kind": kind,
            "title": re.sub(r"^File:", "", os.path.splitext(p["title"])[0]),
            "creator": g("Artist") or g("Credit"), "license_raw": g("LicenseShortName") or g("UsageTerms"),
            "license_url": md.get("LicenseUrl", {}).get("value"),
            "source_url": ii.get("descriptionurl", ""), "download_url": ii.get("thumburl") if use_thumb else ii.get("url"),
            "width": ii.get("thumbwidth") if use_thumb else ii.get("width"),
            "height": ii.get("thumbheight") if use_thumb else ii.get("height"),
            "bytes": None if use_thumb else ii.get("size"), "md5": None, "files": None}


def commons_api(params, retries=3):
    """Commons answers some overload conditions with HTTP 200 and an 'error' object: retry those, report others."""
    for attempt in range(retries + 1):
        d = http_json(COMMONS_API, params)
        err = d.get("error") if isinstance(d, dict) else None
        if not err:
            return d
        if any(k in err.get("code", "") for k in ("too-busy", "ratelimited", "maxlag")) and attempt < retries:
            time.sleep(3 * (attempt + 1))
            continue
        raise FetchError(f"Wikimedia Commons: {err.get('code')}: {err.get('info', '')[:120]}")


COMMONS_IIPROP = {"prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
                  "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|Credit|UsageTerms", "format": "json"}


def commons_search(query, kind, limit, max_width=2560, **_):
    ft = {"image": "bitmap", "video": "video", "audio": "audio"}.get(kind)
    if not ft:
        raise FetchError("commons offers kinds image, video, audio")
    d = commons_api(dict(COMMONS_IIPROP, action="query", generator="search", gsrnamespace=6,
                                    gsrsearch=f"{query} filetype:{ft}", gsrlimit=limit, iiurlwidth=max_width))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    return [_commons_candidate(p, max_width) for p in pages]


def commons_get(pid, max_width=2560, **_):
    title = pid if pid.startswith("File:") else "File:" + pid
    d = commons_api(dict(COMMONS_IIPROP, action="query", titles=title, iiurlwidth=max_width))
    pages = list(d.get("query", {}).get("pages", {}).values())
    if not pages or "missing" in pages[0] or not pages[0].get("imageinfo"):
        raise FetchError(f"commons file not found: {title}")
    return _commons_candidate(pages[0], max_width)


def _ov_candidate(r, kind):
    lic_raw = "CC0" if r.get("license") == "cc0" else "Public Domain Mark" if r.get("license") == "pdm" else \
        f"CC {str(r.get('license', '')).upper()} {r.get('license_version') or ''}".strip()
    return {"provider": "openverse", "provider_id": r["id"], "kind": kind, "title": r.get("title") or "untitled",
            "creator": r.get("creator") or "", "license_raw": lic_raw, "license_url": r.get("license_url"),
            "source_url": r.get("foreign_landing_url") or "", "download_url": r.get("url"),
            "width": r.get("width"), "height": r.get("height"), "bytes": r.get("filesize"),
            "duration_ms": r.get("duration"), "md5": None, "files": None,
            "note": f"via {r.get('source') or r.get('provider')}"}


def openverse_search(query, kind, limit, **_):
    if kind not in ("image", "audio"):
        raise FetchError("openverse offers kinds image, audio")
    d = http_json(f"{OPENVERSE_API}/{OV_PATH[kind]}/", {"q": query, "page_size": limit, "license_type": "commercial,modification"})
    return [_ov_candidate(r, kind) for r in d.get("results", [])]


def openverse_get(pid, kind="image", **_):
    if kind not in ("image", "audio"):
        raise FetchError("openverse offers kinds image, audio")
    return _ov_candidate(http_json(f"{OPENVERSE_API}/{OV_PATH[kind]}/{urllib.parse.quote(pid)}/"), kind)


def polyhaven_search(query, kind, limit, **_):
    if kind not in PH_TYPE:
        raise FetchError("polyhaven offers kinds hdri, texture, model")
    d = http_json(f"{POLYHAVEN_API}/assets", {"t": PH_TYPE[kind]})
    words = [w for w in re.split(r"\W+", query.lower()) if w]
    scored = []
    for aid, a in d.items():
        hay = " ".join([aid, a.get("name", "")] + a.get("tags", []) + a.get("categories", [])).lower()
        score = sum(w in hay for w in words)
        if score:
            scored.append((-score, -a.get("download_count", 0), aid, a))
    out = []
    for _, _, aid, a in sorted(scored)[:limit]:
        out.append({"provider": "polyhaven", "provider_id": aid, "kind": kind, "title": a.get("name", aid),
                    "creator": ", ".join(a.get("authors", {}).keys()), "license_raw": "CC0",
                    "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
                    "source_url": f"https://polyhaven.com/a/{aid}", "download_url": None,
                    "width": None, "height": None, "bytes": None, "md5": None, "files": None})
    return out


def polyhaven_get(pid, kind=None, resolution="1k", **_):
    info = http_json(f"{POLYHAVEN_API}/info/{urllib.parse.quote(pid)}")
    if not info or "type" not in info:
        raise FetchError(f"polyhaven asset not found: {pid}")
    kind = {0: "hdri", 1: "texture", 2: "model"}.get(info["type"], kind)
    files = http_json(f"{POLYHAVEN_API}/files/{urllib.parse.quote(pid)}")
    picked = []  # (relative path, url, md5, size)
    try:
        if kind == "hdri":
            f = files["hdri"][resolution]["hdr"]
            picked.append((f"{pid}_{resolution}.hdr", f["url"], f.get("md5"), f.get("size")))
        elif kind == "texture":
            for m in ("Diffuse", "nor_gl", "Rough", "AO", "Displacement"):
                if m in files and resolution in files[m] and "jpg" in files[m][resolution]:
                    f = files[m][resolution]["jpg"]
                    picked.append((os.path.basename(urllib.parse.urlsplit(f["url"]).path), f["url"], f.get("md5"), f.get("size")))
        elif kind == "model":
            g = files["gltf"][resolution]["gltf"]
            picked.append((os.path.basename(urllib.parse.urlsplit(g["url"]).path), g["url"], g.get("md5"), g.get("size")))
            for rel, f in g.get("include", {}).items():
                picked.append((rel, f["url"], f.get("md5"), f.get("size")))
    except KeyError:
        raise FetchError(f"polyhaven {pid}: no {resolution} files of the expected type")
    if not picked:
        raise FetchError(f"polyhaven {pid}: nothing to download at {resolution}")
    return {"provider": "polyhaven", "provider_id": pid, "kind": kind, "title": info.get("name", pid),
            "creator": ", ".join(info.get("authors", {}).keys()), "license_raw": "CC0",
            "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "source_url": f"https://polyhaven.com/a/{pid}", "download_url": None, "width": None, "height": None,
            "bytes": sum(p[3] or 0 for p in picked), "md5": None, "files": picked, "resolution": resolution}


SEARCH = {"commons": commons_search, "openverse": openverse_search, "polyhaven": polyhaven_search}
GET = {"commons": commons_get, "openverse": openverse_get, "polyhaven": polyhaven_get}


# ---------------------------------------------------------------- manifest
def load_manifest(project):
    p = yp.project_path(project, "asset_manifest")
    if os.path.isfile(p):
        return yp.load_json(p)
    return {"schema_version": yp.ASSET_SCHEMA_VERSION, "policy": {"allow_share_alike": allow_share_alike(project)}, "assets": []}


def save_manifest(project, man):
    problems = yp.validate(man, yp.load_schema("asset_manifest"))
    if problems:
        raise FetchError("manifest would not match its schema: " + "; ".join(problems[:3]))
    yp.write_json(yp.project_path(project, "asset_manifest"), man)
    write_attribution(project, man)


def allow_share_alike(project):
    p = yp.project_path(project, "project")
    if os.path.isfile(p):
        return bool(yp.load_json(p).get("asset_policy", {}).get("allow_share_alike", False))
    return False


def max_mb(project):
    p = yp.project_path(project, "project")
    if os.path.isfile(p):
        return yp.load_json(p).get("asset_policy", {}).get("max_download_mb", DEFAULT_MAX_MB)
    return DEFAULT_MAX_MB


def unique_id(man, base):
    ids = {a["id"] for a in man["assets"]}
    if base not in ids:
        return base
    i = 2
    while f"{base}_{i}" in ids:
        i += 1
    return f"{base}_{i}"


def write_attribution(project, man):
    lines = ["# Asset credits", "",
             "Generated by scripts/asset_fetch.py from assets/asset_manifest.json. Do not edit by hand: rebuild with",
             "`python3 scripts/asset_fetch.py attribution <project>`.", "",
             "| asset | kind | licence | creator | source | used |", "| --- | --- | --- | --- | --- | --- |"]
    for a in man["assets"]:
        if a["status"] == "rejected":
            continue
        lines.append(f"| {a['id']} | {a['kind']} | {a['license']['id']} | {a['creator'] or '-'} | {a['source_url'] or '-'} | {a['status']} |")
    req = [a for a in man["assets"] if a["status"] != "rejected" and a["license"]["attribution_required"]]
    lines += ["", "## Credits for the video description", "",
              "Required by the licence (CC BY and BY-SA). Paste into the description of every video that uses these assets.", ""]
    lines += [f"- {a['attribution']}" for a in req] or ["- none required"]
    other = [a for a in man["assets"] if a["status"] != "rejected" and not a["license"]["attribution_required"] and a["provider"] != "local"]
    lines += ["", "## Courtesy credits (not required: CC0 or public domain)", ""]
    lines += [f"- {a['attribution']}" for a in other] or ["- none"]
    p = yp.project_path(project, "attribution")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def check_licence(cand, project):
    lic = classify(cand["license_raw"], allow_share_alike(project))
    lic["url"] = cand.get("license_url")
    if lic["category"] != "allowed":
        raise PermissionError(f"licence refused ({lic['id']}): {lic['reason']}")
    return lic


def register(project, cand, asset_id=None, resolution="1k"):
    if not os.path.isfile(yp.project_path(project, "project")):
        raise FetchError(f"{project} has no project.json: create the episode with scripts/new_episode.py first")
    man = load_manifest(project)
    if any(a["provider"] == cand["provider"] and a.get("provider_id") == cand["provider_id"] and a["status"] != "rejected"
           for a in man["assets"]):
        raise FetchError(f"already in the manifest: {cand['provider']} {cand['provider_id']}")
    lic = check_licence(cand, project)
    aid = unique_id(man, asset_id or f"{cand['provider'][:2]}_{slug(cand['title'], 40)}")
    kind = cand["kind"]
    limit = max_mb(project)
    if cand.get("files"):  # multi-file asset: a folder
        rel = f"assets/raw/{kind}/{aid}"
        total = 0
        for relf, url, md5, _ in cand["files"]:
            if ".." in relf.replace("\\", "/").split("/"):
                raise FetchError("unsafe file name from provider")
            total += download(url, os.path.join(project, rel, relf), limit, md5)
            time.sleep(0.3)
        size = total
    else:
        if not cand.get("download_url"):
            raise FetchError("provider gave no download URL")
        default_ext = {"image": ".jpg", "video": ".webm", "audio": ".mp3"}.get(kind, "")
        rel = f"assets/raw/{kind}/{aid}{ext_of(cand['download_url'], default_ext)}"
        size = download(cand["download_url"], os.path.join(project, rel), limit, cand.get("md5"))
    entry = {"id": aid, "kind": kind, "provider": cand["provider"], "provider_id": str(cand["provider_id"]),
             "title": cand["title"], "source_url": cand["source_url"], "download_url": cand.get("download_url"),
             "creator": cand["creator"], "license": lic,
             "attribution": credit_line(cand["title"], cand["creator"], lic, cand["provider"], cand["source_url"]),
             "retrieved_at": now_utc(), "status": "downloaded", "raw_path": rel,
             "sha256": yp.sha256_path(os.path.join(project, rel)), "bytes": size,
             "width": cand.get("width"), "height": cand.get("height"), "duration_ms": cand.get("duration_ms"),
             "optimized_path": None, "optimized_sha256": None}
    if cand.get("note"):
        entry["notes"] = cand["note"]
    man["assets"].append(entry)
    save_manifest(project, man)
    return entry


# ---------------------------------------------------------------- commands
def cmd_search(a):
    cands = SEARCH[a.provider](a.query, a.kind, a.limit, max_width=a.max_width)
    for c in cands:
        lic = classify(c["license_raw"])
        c["license"] = {"id": lic["id"], "category": lic["category"], "reason": lic["reason"]}
    if a.json:
        print(json.dumps(cands, indent=2, ensure_ascii=False))
        return
    if not cands:
        print("no results")
    for c in cands:
        dims = f"{c['width']}x{c['height']}" if c.get("width") else ""
        print(f"[{c['license']['category']:11}] {c['license']['id']:14} {dims:11} {c['provider_id']}\n"
              f"              {c['title'][:70]}  by {c['creator'][:40] or '?'}")


def cmd_get(a):
    getter = GET[a.provider]
    cand = getter(a.id, kind=a.kind, max_width=a.max_width, resolution=a.resolution)
    e = register(a.project, cand, a.asset_id, a.resolution)
    print(json.dumps({"registered": e["id"], "path": e["raw_path"], "licence": e["license"]["id"], "bytes": e["bytes"],
                      "attribution_required": e["license"]["attribution_required"]}, indent=2, ensure_ascii=False))


def cmd_add_local(a):
    if not os.path.isfile(a.path):
        raise FetchError(f"not a file: {a.path}")
    if a.license.lower() in ("owner", "owner-supplied") and not a.owner_confirmed:
        raise PermissionError("owner-supplied assets need --owner-confirmed (the owner confirmed the rights)")
    if not os.path.isfile(yp.project_path(a.project, "project")):
        raise FetchError(f"{a.project} has no project.json")
    lic = classify(a.license, allow_share_alike(a.project))
    lic["url"] = a.license_url
    if lic["category"] != "allowed":
        raise PermissionError(f"licence refused ({lic['id']}): {lic['reason']}")
    man = load_manifest(a.project)
    aid = unique_id(man, a.asset_id or f"lo_{slug(a.title, 40)}")
    rel = f"assets/raw/{a.kind}/{aid}{os.path.splitext(a.path)[1].lower()}"
    dest = os.path.join(a.project, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    before = yp.sha256_file(a.path)
    shutil.copy2(a.path, dest)
    if yp.sha256_file(dest) != before or yp.sha256_file(a.path) != before:
        raise FetchError("copy verification failed")
    e = {"id": aid, "kind": a.kind, "provider": "local", "provider_id": os.path.basename(a.path), "title": a.title,
         "source_url": a.source_url or "owner-supplied", "download_url": None, "creator": a.creator, "license": lic,
         "attribution": credit_line(a.title, a.creator, lic, "local", a.source_url or "owner-supplied"),
         "retrieved_at": now_utc(), "status": "downloaded", "raw_path": rel, "sha256": before,
         "bytes": os.path.getsize(dest), "width": None, "height": None, "duration_ms": None,
         "optimized_path": None, "optimized_sha256": None, "owner_confirmed_rights": bool(a.owner_confirmed)}
    man["assets"].append(e)
    save_manifest(a.project, man)
    print(json.dumps({"registered": aid, "path": rel, "licence": lic["id"]}, indent=2))


def cmd_attribution(a):
    man = load_manifest(a.project)
    write_attribution(a.project, man)
    print("wrote " + yp.PATHS["attribution"])


def cmd_list(a):
    for e in load_manifest(a.project)["assets"]:
        print(f"{e['status']:10} {e['kind']:8} {e['license']['id']:14} {e['id']:40} {e.get('optimized_path') or e['raw_path']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("--provider", choices=sorted(SEARCH), required=True)
    s.add_argument("--kind", choices=KINDS, required=True)
    s.add_argument("--query", required=True)
    s.add_argument("--limit", type=int, default=10)
    s.add_argument("--max-width", type=int, default=2560)
    s.add_argument("--json", action="store_true")
    g = sub.add_parser("get")
    g.add_argument("project")
    g.add_argument("--provider", choices=sorted(GET), required=True)
    g.add_argument("--id", required=True)
    g.add_argument("--kind", choices=KINDS, default="image")
    g.add_argument("--asset-id")
    g.add_argument("--resolution", default="1k")
    g.add_argument("--max-width", type=int, default=2560)
    l = sub.add_parser("add-local")
    l.add_argument("project")
    l.add_argument("--path", required=True)
    l.add_argument("--kind", choices=KINDS, required=True)
    l.add_argument("--title", required=True)
    l.add_argument("--creator", required=True)
    l.add_argument("--license", required=True)
    l.add_argument("--license-url")
    l.add_argument("--source-url")
    l.add_argument("--asset-id")
    l.add_argument("--owner-confirmed", action="store_true")
    for name in ("attribution", "list"):
        sub.add_parser(name).add_argument("project")
    a = ap.parse_args(argv)
    try:
        {"search": cmd_search, "get": cmd_get, "add-local": cmd_add_local, "attribution": cmd_attribution, "list": cmd_list}[a.cmd](a)
    except PermissionError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    except FetchError as e:
        print(f"error: {e}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
