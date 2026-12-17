#!/usr/bin/env python3
"""Shared helpers for yt-longform 3.1 and 3.2 production projects (Python 3.9+, standard library only).

The other scripts import this module from the same folder. It holds:
  - a small JSON Schema validator: the subset used by schemas/*.json (type, required, properties,
    additionalProperties, items, enum, pattern, minimum, maximum, minLength, minItems, maxItems, $ref);
  - project file locations, hashing and time and frame helpers;
  - readers for the character system (cast ids, poses, expressions) so beats can be checked against
    the rig without a JavaScript runtime.
Keys that start with "_" (for example "_doc") are comments and are ignored by validation.
"""
import hashlib, json, math, os, re

SKILL_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCHEMA_DIR = os.path.join(SKILL_ROOT, "schemas")
SCHEMA_VERSION = "3.1"          # data layers introduced in 3.1 keep this version
PROJECT_VERSIONS = ("3.1", "3.2")
ASSET_SCHEMA_VERSION = "3.2"
APPROVED_SHEET = "assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png"

# Where each kind of project data lives, relative to the film/project folder.
PATHS = {
    "project": "project.json",
    "visual_style": "visual/visual_style.json",
    "visual_style_guide": "visual/visual_style_guide.md",
    "anchors": "visual/anchors.json",
    "beat_manifest": "production/beat_manifest.json",
    "audio_analysis": "audio/audio_analysis.json",
    "alignment": "audio/alignment.json",
    "timeline": "production/timeline.json",
    "regeneration_log": "production/regeneration_log.jsonl",
    "captions": "captions/captions.srt",
    "captions_provisional": "captions/captions.PROVISIONAL.srt",
    # 3.2 asset-first layers
    "asset_manifest": "assets/asset_manifest.json",
    "attribution": "assets/ATTRIBUTION.md",
    "preview": "preview/first_pass_preview.mp4",
    "preview_report": "preview/preview_report.json",
}
SCHEMA_FOR = {"project": "project", "visual_style": "visual_style", "anchors": "anchors",
              "beat_manifest": "beat_manifest", "audio_analysis": "audio_analysis",
              "alignment": "alignment", "timeline": "timeline"}
SCHEMA_FOR_V32 = {"asset_manifest": "asset_manifest"}  # 3.2 layers, validated only when a 3.2 feature uses them


# ---------------------------------------------------------------- files and hashes
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sha256_path(path):
    """SHA-256 of a file, or of a folder as the hash of its sorted 'relative/path:sha256' lines (multi-file assets)."""
    if os.path.isfile(path):
        return sha256_file(path)
    lines = []
    for root, _, files in os.walk(path):
        for f in files:
            full = os.path.join(root, f)
            lines.append(os.path.relpath(full, path).replace("\\", "/") + ":" + sha256_file(full))
    return hashlib.sha256("\n".join(sorted(lines)).encode("utf-8")).hexdigest()


def strip_comments(obj):
    if isinstance(obj, dict):
        return {k: strip_comments(v) for k, v in obj.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [strip_comments(v) for v in obj]
    return obj


def canonical_sha256(obj):
    """Hash of a JSON value with comments removed, keys sorted: used to detect edited beats."""
    text = json.dumps(strip_comments(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def project_path(project_dir, key):
    return os.path.join(project_dir, PATHS[key])


def resolve(project_dir, rel):
    """Resolve a path written in project data. 'skill:<path>' points inside this skill package."""
    if rel.startswith("skill:"):
        return os.path.join(SKILL_ROOT, rel[len("skill:"):])
    return rel if os.path.isabs(rel) else os.path.join(project_dir, rel)


# ---------------------------------------------------------------- time and frames
def ms_to_frame(ms, fps):
    """Nearest frame index for a time in milliseconds (half rounds up)."""
    return int(math.floor(ms * fps / 1000.0 + 0.5))


def frame_to_ms(frame, fps):
    return int(math.floor(frame * 1000.0 / fps + 0.5))


def total_frames(duration_ms, fps):
    return int(math.ceil(duration_ms * fps / 1000.0 - 1e-9))


def srt_time(ms):
    h, rem = divmod(int(ms), 3600000)
    m, rem = divmod(rem, 60000)
    s, milli = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{milli:03d}"


# ---------------------------------------------------------------- character system
def _read(rel):
    with open(os.path.join(SKILL_ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def cast_ids():
    text = _read("character_system/rig/cast.js")
    ids = []
    for name in ("CORE", "SUPPORT"):
        m = re.search(rf"export const {name} = \[(.*?)\];", text, re.S)
        ids += re.findall(r"'([a-z_]+)'", m.group(1)) if m else []
    return ids


def _rig_keys(block):
    text = _read("character_system/rig/chibi_rig.js")
    m = re.search(rf"export const {block} = \{{(.*?)\n\}};", text, re.S)
    return re.findall(r"^\s{2}(\w+):", m.group(1), re.M) if m else []


def rig_poses():
    return _rig_keys("POSES")


def rig_expressions():
    return _rig_keys("EXPRESSIONS")


# ---------------------------------------------------------------- schema validation
def load_schema(name):
    return load_json(os.path.join(SCHEMA_DIR, f"{name}.schema.json"))


_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _type_ok(value, t):
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[t])


def _deref(ref, root):
    if ref.startswith("#/"):
        node = root
        for part in ref[2:].split("/"):
            node = node[part]
        return node, root
    file_part, _, frag = ref.partition("#")
    other = load_json(os.path.join(SCHEMA_DIR, file_part))
    return (_deref("#" + frag, other)[0] if frag else other), other


def validate(value, schema, root=None, path="$"):
    """Return a list of 'path: problem' strings (empty when valid)."""
    root = root if root is not None else schema
    if "$ref" in schema:
        target, new_root = _deref(schema["$ref"], root)
        return validate(value, target, new_root, path)
    errors = []
    types = schema.get("type")
    if types is not None:
        types = types if isinstance(types, list) else [types]
        if not any(_type_ok(value, t) for t in types):
            return [f"{path}: expected {'/'.join(types)}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not one of {schema['enum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: shorter than {schema['minLength']} characters")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} < minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} > maximum {schema['maximum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: fewer than {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                errors += validate(item, schema["items"], root, f"{path}[{i}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required '{key}'")
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for key, item in value.items():
            if key.startswith("_"):
                continue
            if key in props:
                errors += validate(item, props[key], root, f"{path}.{key}")
            elif extra is False:
                errors.append(f"{path}: unexpected property '{key}'")
            elif isinstance(extra, dict):
                errors += validate(item, extra, root, f"{path}.{key}")
    return errors
