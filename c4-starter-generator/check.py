"""Check links, metadata and layout of generated C4 files.

Regenerate and verify (from anywhere; OUT_DIR defaults to the folder above this one):

    python3 c4_excalidraw.py [OUT_DIR]   # write the four files
    python3 check.py [FILES...]          # links, metadata, overlaps, panel bounds
    python3 test_recipes.py [DIR]        # run every published jq + Python recipe, compare
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FILES = [os.path.join(HERE, f) for f in (
    "c4-starter-templates-and-worked-examples.excalidraw",
    "c4-starter-templates-only.excalidraw",
    "c4-starter.excalidrawlib")]


def check(path):
    d = json.load(open(path))
    els = d["elements"] if "elements" in d else [e for it in d["libraryItems"] for e in it["elements"]]
    byid = {e["id"]: e for e in els}
    bad = []
    for e in els:
        for b in e["boundElements"] or []:
            o = byid.get(b["id"])
            if not o or not (o.get("containerId") == e["id"] or any(
                    (o.get(k) or {}).get("elementId") == e["id"] for k in ("startBinding", "endBinding"))):
                bad.append(f"{e['id']} -> {b['id']}")
        for t in filter(None, [e.get("containerId"), (e.get("startBinding") or {}).get("elementId"),
                               (e.get("endBinding") or {}).get("elementId")]):
            if e["id"] not in [b["id"] for b in byid.get(t, {}).get("boundElements") or []]:
                bad.append(f"{e['id']} <- {t}")
    missing = [e["id"] for e in els if "c4Metadata" not in (e.get("customData") or {})]
    bb = lambda e: (e["x"], e["y"], e["x"] + e["width"], e["y"] + e["height"])
    inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    items = [e for e in els if not e["locked"]
             and not (e["type"] == "rectangle" and e["strokeStyle"] == "dashed")
             and e["type"] not in ("line", "arrow")
             and not (e["type"] == "text" and e["containerId"] and byid[e["containerId"]]["type"] != "arrow")]
    ov = [f"{a['id']} x {b['id']}" for i, a in enumerate(items) for b in items[i + 1:]
          if not set(a["groupIds"]) & set(b["groupIds"]) and inter(bb(a), bb(b))]
    panels = [e for e in els if ((e.get("customData") or {}).get("c4Metadata") or {}).get("part") == "panel"]
    out = [e["id"] for e in items if panels and e["y"] > 130 and not any(
        p["x"] <= bb(e)[0] and bb(e)[2] <= p["x"] + p["width"]
        and p["y"] <= bb(e)[1] and bb(e)[3] <= p["y"] + p["height"] for p in panels)]
    print(f"{path}: {len(els)} elements | broken links {bad} | no metadata {missing} "
          f"| overlaps {ov} | outside panel {out}")


for p in sys.argv[1:] or DEFAULT_FILES:
    check(p)
