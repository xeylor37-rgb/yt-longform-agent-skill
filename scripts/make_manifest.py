#!/usr/bin/env python3
"""Write SHA256_MANIFEST.txt for the yt-longform package: '<sha256>  <relative/path>' for every file
except the manifest itself, install stamps and caches. Usage: python3 scripts/make_manifest.py [skill_dir]"""
import hashlib, os, sys

SKIP_FILES = {"SHA256_MANIFEST.txt", ".yt-longform-install.json"}
SKIP_DIRS = {".git", "__pycache__", "out", "node_modules", ".venv"}

def files(root):
    for d, dirs, fs in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for f in sorted(fs):
            if f in SKIP_FILES or f.endswith(".pyc"):
                continue
            p = os.path.join(d, f)
            yield os.path.relpath(p, root).replace(os.sep, "/"), p

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

if __name__ == "__main__":
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    lines = [f"{sha(p)}  {rel}" for rel, p in files(root)]
    with open(os.path.join(root, "SHA256_MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print(f"{len(lines)} files -> SHA256_MANIFEST.txt")
