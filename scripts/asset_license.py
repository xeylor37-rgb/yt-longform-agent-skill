#!/usr/bin/env python3
"""Licence verification for downloaded or supplied assets (references/ASSET_FIRST_PRODUCTION.md, "Licence policy").

classify(raw_licence, allow_share_alike=False) -> dict with:
  id                    normalised name, e.g. "CC BY 4.0", "CC0", "Public domain", "OWNER"
  category              "allowed" | "conditional" | "rejected"
  attribution_required  True for any BY licence
  share_alike           True for BY-SA
  reason                one line explaining the decision

The policy is conservative because SEX DIARY videos are published on a monetised channel:
  allowed      CC0, public domain (PDM, PD-*), CC BY (attribution required), owner-supplied with confirmation
  conditional  CC BY-SA: allowed only when the project sets asset_policy.allow_share_alike (the owner's decision)
  rejected     NonCommercial (NC), NoDerivatives (ND, the film crops and grades), GFDL, sampling licences,
               "all rights reserved", and anything unknown or missing
Usage: python3 scripts/asset_license.py "<licence string>"   (prints the decision as JSON)
"""
import json, re, sys


def _tokens(raw):
    return [t for t in re.split(r"[^a-z0-9+]+", raw.lower()) if t]


def classify(raw, allow_share_alike=False):
    raw = (raw or "").strip()
    low = raw.lower()
    tok = _tokens(raw)
    version = next((t for t in re.findall(r"\d\.\d", raw)), "")

    def out(lid, cat, attrib, sa, reason):
        return {"raw": raw, "id": lid, "category": cat, "attribution_required": attrib, "share_alike": sa, "reason": reason}

    if not raw:
        return out("UNKNOWN", "rejected", False, False, "no licence information: cannot be verified")
    if low in ("owner", "owner-supplied", "owner_rights"):
        return out("OWNER", "allowed", False, False, "supplied by the owner, who confirmed the rights")
    if "nc" in tok or "noncommercial" in low.replace("-", "").replace(" ", "") or "non-commercial" in low:
        return out(raw, "rejected", True, False, "NonCommercial: a monetised YouTube video is commercial use")
    if "nd" in tok or "noderiv" in low.replace(" ", "").replace("-", ""):
        return out(raw, "rejected", True, False, "NoDerivatives: the film crops, grades and edits assets")
    if "gfdl" in tok or "sampling" in low or "all rights reserved" in low or "copyright" == low:
        return out(raw, "rejected", False, False, "licence not usable for this production")
    if "cc0" in tok or "pdm" in tok or "public domain" in low or re.match(r"^pd(-|$)", low) or "no restrictions" in low \
            or "no known copyright" in low:
        lid = "CC0" if "cc0" in tok else "Public domain"
        return out(lid, "allowed", False, False, "no rights reserved (credit still recorded)")
    is_by = "by" in tok or "attribution" in low
    is_sa = "sa" in tok or "sharealike" in low.replace("-", "").replace(" ", "")
    if is_by and is_sa:
        lid = f"CC BY-SA {version}".strip()
        if allow_share_alike:
            return out(lid, "allowed", True, True, "ShareAlike allowed by the project's asset policy; attribution required")
        return out(lid, "conditional", True, True, "ShareAlike: needs the owner's opt-in (asset_policy.allow_share_alike)")
    if is_by:
        return out(f"CC BY {version}".strip(), "allowed", True, False, "attribution required")
    return out(raw, "rejected", False, False, "unknown or unverified licence")


if __name__ == "__main__":
    print(json.dumps(classify(" ".join(sys.argv[1:])), indent=2))
