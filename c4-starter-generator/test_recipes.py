"""Run the jq and Python recipes exactly as published (markdown + library), then compare.

Regenerate and verify (from anywhere; OUT_DIR defaults to the folder above this one):

    python3 c4_excalidraw.py [OUT_DIR]   # write the four files
    python3 check.py [FILES...]          # links, metadata, overlaps, panel bounds
    python3 test_recipes.py [DIR]        # run every published jq + Python recipe, compare
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

D = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = f"{D}/c4-starter-instructions.md"
LIB = f"{D}/c4-starter.excalidrawlib"
FULL = f"{D}/c4-starter-templates-and-worked-examples.excalidraw"
LITE = f"{D}/c4-starter-templates-only.excalidraw"
IDS = {"Setup": "setup", "Read the guide": "guide", "List templates": "list",
       "Get one template": "get", "Instantiate": "instantiate", "Connect": "connect",
       "Summarise": "summary", "Check that links": "check", "Strip": "strip"}


def md_recipes():
    """{'diagram': {id: (jq, py)}, 'lib': {...}} parsed from the markdown file."""
    text = open(MD).read()
    diag, lib = text.split("## Recipes when the templates come from")
    diag = diag.split("## Recipes for diagram files")[1]
    out = {}
    for mode, part in (("diagram", diag), ("lib", lib)):
        out[mode] = {}
        for title, jq, py in re.findall(
                r"### \d+\. (.+?)\n.*?```bash\n(.*?)\n```.*?```python\n(.*?)\n```", part, re.S):
            rid = next(v for k, v in IDS.items() if title.startswith(k))
            out[mode][rid] = (jq, py)
    return out


def lib_recipes():
    lib = json.load(open(LIB))
    top = {q["id"]: (q["jq"], q["python"]) for q in lib["c4Metadata"]["queries"]}
    els = {e["id"]: e for e in lib["libraryItems"][0]["elements"]}
    item = {}
    i = 0
    while f"guide-query-{i}-jq" in els:
        title = re.sub(r"^\d+\. ", "", els[f"guide-query-{i}-title"]["text"])
        rid = next(v for k, v in IDS.items() if title.startswith(k))
        item[rid] = (els[f"guide-query-{i}-jq"]["text"], els[f"guide-query-{i}-python"]["text"])
        i += 1
    assert top == item, "library: top-level queries differ from the guide item"
    return top


VARIANTS = [("c4.container.database", "db", 900, 0), ("c4.container", "api", 400, 0),
            ("c4.rel.sync", "api-to-db", 650, 300)]


def variant(snippet, lang, t, new, x, y):
    if lang == "jq":
        return snippet.replace("--arg t c4.container.database --arg new db --argjson x 900 --argjson y 0",
                               f"--arg t {t} --arg new {new} --argjson x {x} --argjson y {y}")
    return snippet.replace('T, NEW, X, Y = "c4.container.database", "db", 900, 0',
                           f'T, NEW, X, Y = "{t}", "{new}", {x}, {y}')


def run(lang, setup, snippet, cwd):
    if lang == "jq":
        r = subprocess.run(["bash", "-euo", "pipefail", "-c", setup + "\n" + snippet], cwd=cwd,
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        return r.stdout
    buf, old = io.StringIO(), os.getcwd()
    os.chdir(cwd)
    try:
        with contextlib.redirect_stdout(buf):
            exec(setup + "\n" + snippet, {})
    finally:
        os.chdir(old)
    return buf.getvalue()


def scenario(name, rec, start_file, lang, uses_lib):
    cwd = tempfile.mkdtemp()
    if uses_lib:
        shutil.copy(LIB, os.path.join(cwd, "c4-starter.excalidrawlib"))
    else:
        shutil.copy(start_file, os.path.join(cwd, "my-diagram.excalidraw"))
    li = 0 if lang == "jq" else 1
    r = {k: v[li] for k, v in rec.items()}
    setup = r["setup"]
    res = {}
    if "guide" in r:
        res["guide_lines"] = len(run(lang, setup, r["guide"], cwd).splitlines())
    res["templates"] = run(lang, setup, r["list"], cwd).split()
    res["get_parts"] = len(json.loads(run(lang, setup, r["get"], cwd)))
    for v in VARIANTS:
        run(lang, setup, variant(r["instantiate"], lang, *v), cwd)
    run(lang, setup, r["connect"], cwd)
    res["summary"] = run(lang, setup, r["summary"], cwd).splitlines()
    res["check"] = run(lang, setup, r["check"], cwd).splitlines()
    run(lang, setup, r["strip"], cwd)
    final = json.load(open(os.path.join(cwd, "my-diagram.excalidraw")))
    res["after_strip"] = len(final["elements"])
    res["roles"] = sorted({e["customData"]["c4Metadata"]["role"] for e in final["elements"]})
    res["check_after_strip"] = run(lang, setup, r["check"], cwd).splitlines()
    arrow = next(e for e in final["elements"] if e["id"] == "api-to-db-body")
    res["arrow"] = (arrow["startBinding"]["elementId"], arrow["endBinding"]["elementId"])
    shutil.rmtree(cwd)
    print(f"--- {name} [{lang}]: {len(res['templates'])} templates, database parts "
          f"{res['get_parts']}, model after strip {res['after_strip']} elements {res['roles']}, "
          f"link problems {res['check'] + res['check_after_strip']}")
    return res


ok = True
mdr, libr = md_recipes(), lib_recipes()

# the markdown's library recipes must match what the library itself publishes
for rid, pair in mdr["lib"].items():
    same = libr[rid] == pair
    ok &= same
    if not same:
        print("MISMATCH md vs library recipe:", rid)
print(f"md library recipes == library's own recipes: {sorted(mdr['lib'])}")
# the canvas lifeline commands must be verbatim copies of the markdown recipes
for path in (FULL, LITE):
    els = {e["id"]: e for e in json.load(open(path))["elements"]}
    boot = els["guide-bootstrap-commands"]["text"]
    for rid in ("list", "instantiate", "strip"):
        same = mdr["diagram"][rid][0] in boot
        ok &= same
        if not same:
            print("MISMATCH canvas lifeline vs md:", path, rid)
print("canvas lifeline commands are verbatim md recipes: checked")

lib_full = {**mdr["diagram"], **libr}  # connect/summary/check/strip are shared
for name, rec, start, uses_lib in [
    ("md recipes on full file", mdr["diagram"], FULL, False),
    ("md recipes on templates-only file", mdr["diagram"], LITE, False),
    ("library recipes", lib_full, None, True),
]:
    a, b = scenario(name, rec, start, "jq", uses_lib), scenario(name, rec, start, "python", uses_lib)
    same = a == b
    ok &= same and not a["check"] and not a["check_after_strip"] and a["after_strip"] == 10 \
        and a["roles"] == ["instance"] and len(a["templates"]) == 24
    print(f"    jq == python: {same}")
print("ALL OK" if ok else "FAILED")
