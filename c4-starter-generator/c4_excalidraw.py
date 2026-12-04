"""Generate the C4 starter library files.

Regenerate and verify (from anywhere; OUT_DIR defaults to the folder above this one):

    python3 c4_excalidraw.py [OUT_DIR]   # write the four files
    python3 check.py [FILES...]          # links, metadata, overlaps, panel bounds
    python3 test_recipes.py [DIR]        # run every published jq + Python recipe, compare

writes:
    c4-starter-templates-and-worked-examples.excalidraw   (start-here panel + templates + examples)
    c4-starter-templates-only.excalidraw                  (start-here panel + templates)
    c4-starter.excalidrawlib                              (guide item + one item per template)
    c4-starter-instructions.md                            (full instructions and recipes)

Edit this generator, not the generated files: they are overwritten on every run.

Every element has a readable id "<elementKey>-<part>" and customData.c4Metadata
(schema c4-excalidraw/1). Label and arrow bindings are kept two-way consistent.
"""
import json
import os
import textwrap
import random
import sys
import time

SCHEMA = "c4-excalidraw/1"
FONT, MONO = 2, 3  # Helvetica, Cascadia
LH = 1.25
PAD = 5  # Excalidraw's padding for text bound in a container
NOW = int(time.time() * 1000)

# C4 palette: (fill, stroke, text)
PERSON = ("#08427b", "#073b6f", "#ffffff")
EXT_PERSON = ("#6b6b6b", "#5a5a5a", "#ffffff")
SYSTEM = ("#1168bd", "#0b4884", "#ffffff")
EXTERNAL = ("#999999", "#8a8a8a", "#ffffff")
CONTAINER = ("#438dd5", "#3c7fc0", "#ffffff")
COMPONENT = ("#85bbf0", "#78a8d8", "#000000")
CODE = ("#ffffff", "#1e1e1e", "#000000")
REL = "#707070"
W, H = 240, 130  # standard element size

elements = []


# ---- primitives ---------------------------------------------------------------
def meta(kind, role, levels, template_id=None, **kw):
    m = {"schema": SCHEMA, "kind": kind}
    m.update(kw)
    m.update({"c4Levels": levels, "role": role})
    if template_id:
        m["templateId"] = template_id
    return m


def keyed(m, key):
    return {**m, "elementKey": key}


def base(etype, eid, x, y, w, h, m, part, stroke="#000000", bg="transparent", **kw):
    md = {**m, "part": part}
    md.setdefault("elementKey", eid)
    el = {
        "id": eid, "type": etype, "x": x, "y": y, "width": w, "height": h,
        "angle": 0, "strokeColor": stroke, "backgroundColor": bg,
        "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid",
        "roughness": 0, "opacity": 100, "groupIds": [], "frameId": None,
        "roundness": None, "seed": random.randint(1, 2**31), "version": 1,
        "versionNonce": random.randint(1, 2**31), "isDeleted": False,
        "boundElements": [], "updated": NOW, "link": None, "locked": False,
        "customData": {"c4Metadata": md},
    }
    el.update(kw)
    elements.append(el)
    return el


def text_size(content, size, font=FONT):
    lines = content.split("\n")
    cw = 0.6 if font == MONO else 0.55
    return max(len(l) for l in lines) * size * cw, len(lines) * size * LH


def text(eid, x, y, content, m, part="label", size=16, color="#1e1e1e", align="left",
         valign="top", container=None, font=FONT, **kw):
    w, h = text_size(content, size, font)
    if container is not None:
        if container["type"] == "arrow":
            px, py = container["points"][-1]
            cx, cy = container["x"] + px / 2, container["y"] + py / 2
            x = cx - w / 2
        else:
            cx = container["x"] + container["width"] / 2
            cy = container["y"] + container["height"] / 2
            x = container["x"] + PAD if align == "left" else cx - w / 2
        y = cy - h / 2
    t = base("text", eid, x, y, w, h, m, part, stroke=color, strokeWidth=1, text=content,
             originalText=content, fontSize=size, fontFamily=font, textAlign=align,
             verticalAlign=valign, containerId=container["id"] if container else None,
             lineHeight=LH, autoResize=True, **kw)
    if container is not None:
        container["boundElements"].append({"type": "text", "id": t["id"]})
    return t


# ---- C4 shapes (key = elementKey = id prefix; m = metadata) --------------------
def box(key, x, y, label, style, m, w=W, h=H):
    fill, stroke, color = style
    m = keyed(m, key)
    r = base("rectangle", f"{key}-body", x, y, w, h, m, "body", stroke=stroke, bg=fill,
             roundness={"type": 3})
    text(f"{key}-label", 0, 0, label, m, color=color, align="center", valign="middle",
         container=r)
    return r


def person(key, x, y, label, m, style=PERSON, w=W, h=H):
    """Head circle on a rounded body; (x, y) is the top of the head, body starts at y+60."""
    fill, stroke, color = style
    m, g = keyed(m, key), f"group-{key}"
    body = base("rectangle", f"{key}-body", x, y + 60, w, h, m, "body", stroke=stroke,
                bg=fill, roundness={"type": 3}, groupIds=[g])
    base("ellipse", f"{key}-head", x + w / 2 - 40, y, 80, 80, m, "head", stroke=stroke,
         bg=fill, groupIds=[g])
    text(f"{key}-label", 0, 0, label, m, color=color, align="center", valign="middle",
         container=body)
    return body


def _line(eid, x, y, dx, dy, stroke, g, m, part):
    base("line", eid, x, y, abs(dx), abs(dy), m, part, stroke=stroke, groupIds=[g],
         points=[[0, 0], [dx, dy]], lastCommittedPoint=None, startBinding=None,
         endBinding=None, startArrowhead=None, endArrowhead=None)


def database(key, x, y, label, m, style=CONTAINER, w=W, h=H):
    """Vertical cylinder: bottom cap, strokeless body, side lines, top cap."""
    fill, stroke, color = style
    m, g, e = keyed(m, key), f"group-{key}", 30
    base("ellipse", f"{key}-cap-bottom", x, y + h - e / 2, w, e, m, "cap", stroke=stroke,
         bg=fill, groupIds=[g])
    body = base("rectangle", f"{key}-body", x, y, w, h, m, "body", stroke="transparent",
                bg=fill, groupIds=[g])
    _line(f"{key}-side-left", x, y, 0, h, stroke, g, m, "side")
    _line(f"{key}-side-right", x + w, y, 0, h, stroke, g, m, "side")
    base("ellipse", f"{key}-cap-top", x, y - e / 2, w, e, m, "cap", stroke=stroke, bg=fill,
         groupIds=[g])
    text(f"{key}-label", 0, 0, label, m, color=color, align="center", valign="middle",
         container=body)
    return body


def queue(key, x, y, label, m, style=CONTAINER, w=260, h=100):
    """Horizontal cylinder: left cap, strokeless body, top/bottom lines, right cap."""
    fill, stroke, color = style
    m, g, e = keyed(m, key), f"group-{key}", 30
    base("ellipse", f"{key}-cap-left", x - e / 2, y, e, h, m, "cap", stroke=stroke,
         bg=fill, groupIds=[g])
    body = base("rectangle", f"{key}-body", x, y, w, h, m, "body", stroke="transparent",
                bg=fill, groupIds=[g])
    _line(f"{key}-side-top", x, y, w, 0, stroke, g, m, "side")
    _line(f"{key}-side-bottom", x, y + h, w, 0, stroke, g, m, "side")
    base("ellipse", f"{key}-cap-right", x + w - e / 2, y, e, h, m, "cap", stroke=stroke,
         bg=fill, groupIds=[g])
    text(f"{key}-label", 0, 0, label, m, color=color, align="center", valign="middle",
         container=body)
    return body


def uml_class(key, x, y, header, compartments, m, w=280, hh=60, ch=80):
    """Stacked rectangles: header (centred) + compartments (left-aligned). Returns header."""
    fill, stroke, color = CODE
    m, g = keyed(m, key), f"group-{key}"
    head = base("rectangle", f"{key}-body", x, y, w, hh, m, "body", stroke=stroke, bg=fill,
                groupIds=[g])
    text(f"{key}-label", 0, 0, header, m, color=color, align="center", valign="middle",
         container=head)
    cy = y + hh
    for i, c in enumerate(compartments, 1):
        r = base("rectangle", f"{key}-compartment-{i}", x, cy, w, ch, m, "compartment",
                 stroke=stroke, bg=fill, groupIds=[g])
        text(f"{key}-compartment-{i}-label", 0, 0, c, m, part="compartment-label", size=14,
             color=color, align="left", valign="middle", container=r)
        cy += ch
    return head


def boundary(key, x, y, w, h, label, m):
    """Dashed boundary with its label bottom-left (C4 convention)."""
    m, g = keyed(m, key), f"group-{key}"
    r = base("rectangle", f"{key}-body", x, y, w, h, m, "body", stroke="#444444",
             strokeStyle="dashed", roundness={"type": 3}, groupIds=[g])
    _, th = text_size(label, 16)
    text(f"{key}-label", x + 20, y + h - th - 16, label, m, color="#444444", groupIds=[g])
    return r


def arrow(key, p0, p1, m, label=None, start=None, end=None, dashed=False, head="arrow", **kw):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    m = keyed(m, key)
    bind = lambda el: {"elementId": el["id"], "focus": 0, "gap": 8} if el else None
    a = base("arrow", f"{key}-body", p0[0], p0[1], abs(dx), abs(dy), m, "body", stroke=REL,
             strokeStyle="dashed" if dashed else "solid", roundness={"type": 2},
             points=[[0, 0], [dx, dy]], lastCommittedPoint=None,
             startBinding=bind(start), endBinding=bind(end),
             startArrowhead=None, endArrowhead=head, elbowed=False, **kw)
    for el in (start, end):
        if el:
            el["boundElements"].append({"type": "arrow", "id": a["id"]})
    if label:
        text(f"{key}-label", 0, 0, label, m, size=14, color=REL, align="center",
             valign="middle", container=a)
    return a


# ---- metadata shorthands ------------------------------------------------------
T, E, LIBR = "template", "example", "library"


def el_meta(type_, variant, external, levels, role, tid):
    return meta("element", role, levels, tid, type=type_, variant=variant, external=external)


def rel_meta(sync, levels, role, tid=None):
    return meta("relationship", role, levels, tid or ("c4.rel.sync" if sync else "c4.rel.async"),
                sync=sync)


def bnd_meta(scope, levels, role):
    return meta("boundary", role, levels, f"c4.boundary.{scope}", scope=scope)


def PERSON_M(role, ext=False):
    return el_meta("person", "default", ext, [1, 2, 3], role,
                   "c4.person.external" if ext else "c4.person")


def SYSTEM_M(role, ext=False):
    return el_meta("softwareSystem", "default", ext, [1, 2, 3], role,
                   "c4.softwareSystem.external" if ext else "c4.softwareSystem")


def CONTAINER_M(role, variant="default"):
    return el_meta("container", variant, False, [2, 3], role,
                   "c4.container" if variant == "default" else f"c4.container.{variant}")


def COMPONENT_M(role):
    return el_meta("component", "default", False, [3], role, "c4.component")


def CODE_M(role, variant):
    return el_meta("codeElement", variant, False, [4], role, f"c4.code.{variant}")


def CHROME(levels=None):
    return meta("library-chrome", LIBR, levels or [1, 2, 3, 4])


GUIDE = meta("guide", LIBR, [1, 2, 3, 4])

# ---- guide texts (single source for the canvas guide and the markdown file) ------
MD_NAME = "c4-starter-instructions.md"
LIB_NAME = "c4-starter.excalidrawlib"
TOOLING = {
    "preferred": "jq >= 1.6",
    "check": "jq --version",
    "fallback": "python3, only if jq is missing",
    "rule": "Query and edit with the recipes; never load a whole .excalidraw/.excalidrawlib "
            "file into context.",
    "instructions": MD_NAME,
}
WHAT = ("A C4 model template library for Excalidraw: templates for each zoom level (L1 System "
        "Context, L2 Container, L3 Component, L4 Code), boundaries and relationships, and a "
        "notation key. Every element carries customData.c4Metadata (schema " + SCHEMA + ").")
HUMANS = [
    "Copy a template (Ctrl+C / Ctrl+V, or drag it from the library panel), then edit its "
    "label: Name / [Type: Technology] / Description.",
    "One zoom level per diagram; give every diagram a title and a key (the legend).",
    "In the .excalidraw starters the fence and panels are locked: right-click > Unlock all to "
    "move or delete them.",
]
TOOLS = [
    "PREFERRED: jq (>= 1.6). Check first with: jq --version",
    "FALLBACK: python3, ONLY if jq is not installed. Every jq recipe has a Python equivalent.",
    "Do not read a whole .excalidraw / .excalidrawlib file into context: query it with the "
    "recipes.",
]
AGENT_RULES = [
    "Identify elements by customData.c4Metadata (templateId, type, variant), never by colour "
    "or shape.",
    'All parts of one C4 element share c4Metadata.elementKey; ids are "<elementKey>-<part>".',
    "Name, technology and description live ONLY in the visible label; never copy them to "
    "customData.",
    'Draw by instantiating templates (new elementKey, role "instance"), then connect them with '
    'c4.rel.sync / c4.rel.async. Keep links two-way: the "check links" recipe finds broken ones.',
    "Arrows follow the dependency / data flow. Solid = sync, dashed = async. Label: verb "
    "phrase [protocol].",
    'Roles "library", "template" and "example" are not part of your model: the "strip" recipe '
    "removes them.",
]
CONVENTIONS = [
    "Element: Name / [Type: Technology] / one-sentence responsibility",
    'Relationship: verb phrase + [protocol], e.g. "Reads/writes [SQL/TCP]"',
    "Arrow points in the direction of the dependency or data flow",
    "Every diagram: a title, a key, and one level of zoom only",
]


def bullets(items, width=96):
    return "\n".join(textwrap.fill(i, width, initial_indent="- ", subsequent_indent="  ")
                     for i in items)


def lib_guide_text():
    """Full guide for the library's guide item (it travels without the markdown file)."""
    return (
        "WHAT THIS IS\n" + textwrap.fill(WHAT, 96) + "\nThis item is the guide; the same "
        f"content is in {MD_NAME} when that file sits next to this library.\n\n"
        "FOR HUMANS\n" + bullets(HUMANS) + "\n\n"
        "FOR AGENTS: WHICH TOOL TO USE\n" + bullets(TOOLS) + "\n"
        "  The recipes are below in this item, and in the file's top-level "
        '"c4Metadata.queries".\n\n'
        "FOR AGENTS: RULES\n" + bullets(AGENT_RULES))


BOOTSTRAP = f"""\
HUMANS
- Copy a template (Ctrl+C / Ctrl+V), then edit its label: Name / [Type: Technology] / Description.
- One zoom level per diagram; give every diagram a title and a key (Notation & legend panel).
- The fence and panels are locked: right-click > Unlock all to move or delete them.

AGENTS
- Read {MD_NAME} next to this file (same schema: {SCHEMA}).
- Tool: jq PREFERRED (check: jq --version); python3 FALLBACK, only if jq is missing.
- Do not read this whole file into context: query it.
- Instructions file missing? The commands on the right get you started;
  every element is described by customData.c4Metadata."""


FIELDS = [
    ("schema", f'"{SCHEMA}"'),
    ("kind", "element | relationship | boundary | title | legend | guide | library-chrome"),
    ("type", "person | softwareSystem | container | component | codeElement"),
    ("variant", "default | database | queue | class | interface | record"),
    ("external", "true | false"),
    ("c4Levels", "C4 levels where it may appear, e.g. [2, 3]"),
    ("role", "template | example | instance | library"),
    ("elementKey", 'shared by all parts of one element; ids are "<elementKey>-<part>"'),
    ("part", "body | head | cap | side | label | compartment | ..."),
    ("templateId", 'e.g. "c4.container.database" (list below)'),
    ("sync", "relationships only: true | false"),
    ("scope", "boundaries only: enterprise | softwareSystem | container"),
]
TEMPLATE_ID_LINES = [
    "c4.person[.external]  c4.softwareSystem[.external]",
    "c4.container[.database|.queue]  c4.component",
    "c4.code.{class|interface|record}",
    "c4.code.rel.{inheritance|realization|association|dependency}",
    "c4.boundary.{enterprise|softwareSystem|container}",
    "c4.rel.{sync|async}  c4.title.l{1..3}  c4.legend",
]


def _schema_text():
    lines = [f'customData.c4Metadata  (schema "{SCHEMA}")', "{"]
    for name, desc in FIELDS:
        wrapped = textwrap.wrap(desc, 42)
        lines.append(f'  "{name}":'.ljust(16) + wrapped[0])
        lines += [" " * 16 + w for w in wrapped[1:]]
    return "\n".join(lines + ["}", "templateIds"] + ["  " + t for t in TEMPLATE_ID_LINES])


SCHEMA_TEXT = _schema_text()

# ---- jq recipes (preferred) and Python equivalents (fallback) -------------------
# Tokens: @FILE@ = file holding the templates, @LSRC@ = jq path to elements of that file,
# @TSRC@ = jq path to template elements when editing "$F", @SLURP@ = extra jq args to load
# the library, @P@ = Python list of template elements.
SETUP = {
    "diagram": (r'''# PREFERRED. Check: jq --version (needs >= 1.6). Missing? Use the Python version.
# Commands print to stdout; edits write back through a temp file.
F=my-diagram.excalidraw      # this file, or a diagram started from it''',
                r'''# FALLBACK: use only if jq is not installed.
import json, re
from itertools import groupby
F = "my-diagram.excalidraw"  # this file, or a diagram started from it
doc = json.load(open(F)); E = doc["elements"]
c4 = lambda e: (e.get("customData") or {}).get("c4Metadata") or {}
save = lambda: json.dump(doc, open(F, "w"), indent=2)'''),
    "lib": (r'''# PREFERRED. Check: jq --version (needs >= 1.6). Missing? Use the Python version.
# Commands print to stdout; edits write back through a temp file.
LIB=c4-starter.excalidrawlib   # this library
F=my-diagram.excalidraw        # your diagram (created empty if missing)
[ -f "$F" ] || echo '{"type":"excalidraw","version":2,"elements":[],"files":{}}' > "$F"''',
            r'''# FALLBACK: use only if jq is not installed.
import json, re
from itertools import groupby
LIB, F = "c4-starter.excalidrawlib", "my-diagram.excalidraw"
L = [e for it in json.load(open(LIB))["libraryItems"] for e in it["elements"]]
try: doc = json.load(open(F))
except FileNotFoundError: doc = {"type": "excalidraw", "version": 2, "elements": [], "files": {}}
E = doc["elements"]
c4 = lambda e: (e.get("customData") or {}).get("c4Metadata") or {}
save = lambda: json.dump(doc, open(F, "w"), indent=2)'''),
}
TOKENS = {
    "diagram": {"@FILE@": '"$F"', "@LSRC@": ".elements[]", "@TSRC@": ".elements[]",
                "@SLURP@": "", "@P@": "E"},
    "lib": {"@FILE@": '"$LIB"', "@LSRC@": ".libraryItems[].elements[]",
            "@TSRC@": "$lib[0].libraryItems[].elements[]",
            "@SLURP@": ' --slurpfile lib "$LIB"', "@P@": "L"},
}

SECTIONS = [
    ("guide", "Read the guide", ("lib",),
     r'''jq -r '@LSRC@ | select(.customData.c4Metadata.kind == "guide") | .text' @FILE@''',
     r'''print("\n".join(e["text"] for e in @P@ if c4(e).get("kind") == "guide"))'''),
    ("list", "List templates", ("diagram", "lib"),
     r'''jq -r '@LSRC@ | .customData.c4Metadata // empty
  | select(.role == "template" and .part == "body") | .templateId' @FILE@''',
     r'''print(*[c4(e)["templateId"] for e in @P@
        if c4(e).get("role") == "template" and c4(e).get("part") == "body"], sep="\n")'''),
    ("get", "Get one template (every part)", ("diagram", "lib"),
     r'''jq --arg t c4.container.database \
  '[@LSRC@ | select(.customData.c4Metadata | .templateId == $t and .role == "template")]' @FILE@''',
     r'''T = "c4.container.database"
tpl = [e for e in @P@ if c4(e).get("templateId") == T and c4(e).get("role") == "template"]
print(json.dumps(tpl, indent=2))'''),
    ("instantiate", "Instantiate a template at (x, y) under a new elementKey (also for c4.rel.sync / async)",
     ("diagram", "lib"),
     r'''jq@SLURP@ --arg t c4.container.database --arg new db --argjson x 900 --argjson y 0 '
  [@TSRC@
    | select(.customData.c4Metadata | .templateId == $t and .role == "template")] as $tpl
  | $tpl[0].customData.c4Metadata.elementKey as $old
  | ($tpl | map(.x) | min) as $x0 | ($tpl | map(.y) | min) as $y0
  | .elements += [$tpl[]
      | walk(if type == "string" then sub("^(?<p>(group-)?)" + $old; "\(.p)\($new)") else . end)
      | .x += $x - $x0 | .y += $y - $y0 | .customData.c4Metadata.role = "instance"]
' "$F" > "$F.tmp" && mv "$F.tmp" "$F"''',
     r'''T, NEW, X, Y = "c4.container.database", "db", 900, 0
tpl = [e for e in @P@ if c4(e).get("templateId") == T and c4(e).get("role") == "template"]
old = c4(tpl[0])["elementKey"]
x0, y0 = min(e["x"] for e in tpl), min(e["y"] for e in tpl)
new = json.loads(re.sub(r'"(group-)?' + re.escape(old),
                        lambda m: f'"{m[1] or ""}{NEW}', json.dumps(tpl)))
for e in new: e["x"] += X - x0; e["y"] += Y - y0; c4(e)["role"] = "instance"
E.extend(new); save()'''),
    ("connect", "Connect two instances with an instantiated relationship (source left of target)",
     ("diagram", "lib"),
     r'''jq --arg a api-to-db --arg s api-body --arg d db-body '
  (.elements | INDEX(.id)) as $by | $by[$s] as $S | $by[$d] as $D
  | ($S.x + $S.width + 8) as $x0 | ($S.y + $S.height / 2) as $y0
  | ($D.x - 8 - $x0) as $dx | ($D.y + $D.height / 2 - $y0) as $dy
  | .elements |= map(
      if .id == "\($a)-body" then
        .x = $x0 | .y = $y0 | .points = [[0, 0], [$dx, $dy]]
        | .width = ([$dx, 0 - $dx] | max) | .height = ([$dy, 0 - $dy] | max)
        | .startBinding = {elementId: $s, focus: 0, gap: 8}
        | .endBinding = {elementId: $d, focus: 0, gap: 8}
      elif .id == "\($a)-label" then
        .x = $x0 + $dx / 2 - .width / 2 | .y = $y0 + $dy / 2 - .height / 2
      elif .id == $s or .id == $d then .boundElements += [{type: "arrow", id: "\($a)-body"}]
      else . end)
' "$F" > "$F.tmp" && mv "$F.tmp" "$F"''',
     r'''A, S, D = "api-to-db", "api-body", "db-body"
by = {e["id"]: e for e in E}; s, d, a, l = by[S], by[D], by[A + "-body"], by[A + "-label"]
x0, y0 = s["x"] + s["width"] + 8, s["y"] + s["height"] / 2
dx, dy = d["x"] - 8 - x0, d["y"] + d["height"] / 2 - y0
a.update(x=x0, y=y0, points=[[0, 0], [dx, dy]], width=abs(dx), height=abs(dy),
         startBinding={"elementId": S, "focus": 0, "gap": 8},
         endBinding={"elementId": D, "focus": 0, "gap": 8})
l.update(x=x0 + dx / 2 - l["width"] / 2, y=y0 + dy / 2 - l["height"] / 2)
for e in (s, d):
    e["boundElements"] = (e["boundElements"] or []) + [{"type": "arrow", "id": a["id"]}]
save()'''),
    ("summary", "Summarise your model (instances only): elementKey, type, label",
     ("diagram", "lib"),
     r'''jq -r '[.elements[] | select(.customData.c4Metadata.role == "instance")]
  | group_by(.customData.c4Metadata.elementKey)[]
  | [.[0].customData.c4Metadata | .elementKey, (.type // .kind)]
    + [(map(select(.type == "text"))[0].text // "") | gsub("\n+"; " / ")]
  | @tsv' "$F"''',
     r'''key = lambda e: c4(e)["elementKey"]
inst = sorted((e for e in E if c4(e).get("role") == "instance"), key=key)
for k, g in groupby(inst, key=key):
    g = list(g); t = next((e["text"] for e in g if e["type"] == "text"), "")
    print(k, c4(g[0]).get("type") or c4(g[0])["kind"], re.sub(r"\n+", " / ", t), sep="\t")'''),
    ("check", "Check that links are two-way (no output = OK)", ("diagram", "lib"),
     r'''jq -r '(.elements | INDEX(.id)) as $by | .elements[] | . as $e
  | ([$e.containerId, $e.startBinding.elementId, $e.endBinding.elementId] | map(select(.)))[]
  | select([$by[.].boundElements[]?.id] | index($e.id) | not)
  | "\($e.id) -> \(.) is not linked back"' "$F"''',
     r'''by = {e["id"]: e for e in E}
for e in E:
    for t in filter(None, [e.get("containerId"), (e.get("startBinding") or {}).get("elementId"),
                           (e.get("endBinding") or {}).get("elementId")]):
        if e["id"] not in [b["id"] for b in by.get(t, {}).get("boundElements") or []]:
            print(e["id"], "->", t, "is not linked back")'''),
    ("strip", "Strip the library: keep only your model (untagged elements are kept too)",
     ("diagram", "lib"),
     r'''jq '.elements |= map(select((.customData.c4Metadata.role // "instance") == "instance"))' \
  "$F" > "$F.tmp" && mv "$F.tmp" "$F"''',
     r'''doc["elements"] = [e for e in E if c4(e).get("role", "instance") == "instance"]; save()'''),
]


def sections(mode):
    """[(id, numbered title, jq, python)] for 'diagram' or 'lib' mode."""
    def sub(t):
        for k, v in TOKENS[mode].items():
            t = t.replace(k, v)
        return t

    rows = [("setup", "Setup", *SETUP[mode])]
    rows += [(i, t, sub(j), sub(p)) for i, t, modes, j, p in SECTIONS if mode in modes]
    return [(i, f"{n}. {t}", j, p) for n, (i, t, j, p) in enumerate(rows)]


QSIZE, QGAP = 14, 36
COL_JQ, COL_PY, COL_W = 80, 1140, 1000
HDR_JQ = "jq: PREFERRED (check: jq --version, needs >= 1.6)"
HDR_PY = "Python 3: FALLBACK, only if jq is missing"


def guide_height():
    return max(text_size(lib_guide_text(), 16)[1], text_size(SCHEMA_TEXT, 15, MONO)[1])


def bootstrap_commands():
    """Lifeline jq commands shown on the canvas, taken verbatim from the recipes."""
    rec = {i: j for i, _, j, _ in sections("diagram")}
    return (f"# jq PREFERRED (check: jq --version). Python versions: {MD_NAME}\n"
            "F=my-diagram.excalidraw      # this file\n\n"
            "# list templates\n" + rec["list"] + "\n\n"
            "# copy a template into this diagram at (x, y) under a new elementKey\n"
            + rec["instantiate"] + "\n\n"
            "# when done: strip the library, keep only your model\n" + rec["strip"])


def bootstrap_height():
    return max(text_size(BOOTSTRAP, 16)[1], text_size(bootstrap_commands(), QSIZE, MONO)[1])


def query_height(mode):
    h = 50  # column headers
    for _, title, j, p in sections(mode):
        h += 28 + max(text_size(j, QSIZE, MONO)[1], text_size(p, QSIZE, MONO)[1]) + QGAP
    return h


def draw_queries(mode, y):
    text("guide-query-header-jq", COL_JQ, y, HDR_JQ, GUIDE, part="column-title", size=20)
    text("guide-query-header-python", COL_PY, y, HDR_PY, GUIDE, part="column-title", size=20)
    y += 50
    for i, (_, title, j, p) in enumerate(sections(mode)):
        text(f"guide-query-{i}-title", COL_JQ, y, title, GUIDE, part="query-title", size=16)
        y += 28
        tj = text(f"guide-query-{i}-jq", COL_JQ, y, j, GUIDE, part="query-jq", size=QSIZE,
                  font=MONO)
        tp = text(f"guide-query-{i}-python", COL_PY, y, p, GUIDE, part="query-python",
                  size=QSIZE, font=MONO)
        assert tj["width"] <= COL_W and tp["width"] <= COL_W, f"query {i} too wide"
        y += max(tj["height"], tp["height"]) + QGAP


# ---- build ----------------------------------------------------------------------
def build(mode):
    """mode: 'full' | 'lite' | 'lib' (lib = lite layout with library-flavoured guide)."""
    global elements
    elements = []
    random.seed(42)
    full = mode == "full"

    FX, FW, SX, SW, GAP = 0, 2200, 40, 2120, 40
    if mode == "lib":  # the library travels alone: it carries the full guide and recipes
        head = [
            ("guide", "How to use this library (humans & agents)",
             "Visible on purpose: keep, move or delete it in your final diagram.",
             140 + guide_height(), [1, 2, 3, 4]),
            ("query", "Query & edit: jq PREFERRED · Python 3 FALLBACK (only if jq is missing)",
             "Every command targets customData.c4Metadata. Replace the example arguments with yours.",
             140 + query_height("lib"), [1, 2, 3, 4]),
        ]
    else:  # the .excalidraw starters point to the markdown instructions
        head = [("start", "Start here (humans & agents)",
                 f"Full instructions, metadata reference and every recipe: {MD_NAME}",
                 140 + bootstrap_height(), [1, 2, 3, 4])]
    panels = head + [  # (key, title, subtitle, height, levels)
        ("l1", "Level 1 · System Context",
         "Zoom: one software system in its environment (people + other systems). Audience: everyone.",
         700 if full else 330, [1]),
        ("l2", "Level 2 · Container",
         "Zoom: inside one software system: apps, services and data stores. Audience: technical people.",
         840 if full else 330, [2]),
        ("l3", "Level 3 · Component",
         "Zoom: inside one container: its major building blocks. Audience: architects and developers.",
         860 if full else 330, [3]),
        ("l4", "Level 4 · Code",
         "Zoom: inside one component: classes and interfaces. Optional: prefer generating it from code.",
         390, [4]),
        ("shared", "Boundaries & relationships",
         "Used at levels 1-3. Boundary label sits bottom-left; relationship label: verb phrase [protocol].",
         380, [1, 2, 3]),
        ("legend", "Notation & legend",
         "Paste a key into every diagram. Solid arrow = synchronous, dashed arrow = asynchronous.",
         330, [1, 2, 3, 4]),
    ]
    FENCE_TOP = 130
    fence_h = FENCE_TOP + sum(p[3] for p in panels) + GAP * len(panels)

    # Background first (drawn behind). Fence and panels are locked so clicks pass through.
    base("rectangle", "library-fence", FX, 0, FW, fence_h, CHROME(), "fence", stroke="#1e1e1e",
         strokeWidth=4, roundness={"type": 3}, locked=True)
    text("library-title", FX + 40, 30, "C4 model · template library", CHROME(), part="title",
         size=36, locked=True)
    text("library-subtitle", FX + 40, 80,
         "Humans: copy elements out of a panel. Agents: read "
         + ("the guide panel" if mode == "lib" else MD_NAME)
         + f" first; query with jq (preferred) or Python 3 (fallback). Schema: {SCHEMA}",
         CHROME(), part="subtitle", size=16, color="#868e96", locked=True)
    o = {}
    y = FENCE_TOP
    for key, title, subtitle, h, levels in panels:
        base("rectangle", f"library-panel-{key}", SX, y, SW, h, CHROME(levels), "panel",
             stroke="#adb5bd", bg="#f8f9fa", roundness={"type": 3}, locked=True)
        text(f"library-panel-{key}-title", SX + 30, y + 22, title, CHROME(levels),
             part="panel-title", size=24, locked=True)
        text(f"library-panel-{key}-subtitle", SX + 30, y + 56, subtitle, CHROME(levels),
             part="panel-subtitle", size=16, color="#868e96", locked=True)
        o[key] = y
        y += h + GAP

    if mode == "lib":  # full guide + recipes
        text("guide-rules", 80, o["guide"] + 100, lib_guide_text(), GUIDE, part="rules",
             size=16)
        text("guide-schema", 1140, o["guide"] + 100, SCHEMA_TEXT, GUIDE, part="schema",
             size=15, font=MONO)
        draw_queries("lib", o["query"] + 100)
    else:  # short bootstrap + lifeline commands
        text("guide-bootstrap", 80, o["start"] + 100, BOOTSTRAP, GUIDE, part="rules", size=16)
        text("guide-bootstrap-commands", 1140, o["start"] + 100, bootstrap_commands(), GUIDE,
             part="query-jq", size=QSIZE, font=MONO)

    # Level 1 · System Context
    sy = o["l1"]
    y0 = sy + 100
    person("l1-template-person", 80, y0, "Person Name\n[Person]\n\nDescription", PERSON_M(T))
    person("l1-template-person-external", 380, y0, "External Person\n[Person]\n\nDescription",
           PERSON_M(T, True), style=EXT_PERSON)
    box("l1-template-system", 680, y0 + 60, "Software System\n[Software System]\n\nDescription",
        SYSTEM, SYSTEM_M(T))
    box("l1-template-system-external", 980, y0 + 60,
        "External System\n[Software System]\n\nDescription", EXTERNAL, SYSTEM_M(T, True))
    text("l1-template-title-body", 1300, y0 + 80,
         "Title:\n[System Context] diagram for <Software System>",
         keyed(meta("title", T, [1], "c4.title.l1"), "l1-template-title"), part="body")
    if full:
        ey = sy + 330
        boundary("l1-example-enterprise", 80, ey, 780, 320, "Enterprise Name\n[Enterprise]",
                 bnd_meta("enterprise", [1], E))
        p = person("l1-example-customer", 120, ey + 30, "Customer\n[Person]\n\nDescription",
                   PERSON_M(E))
        s = box("l1-example-system", 580, ey + 90,
                "Software System\n[Software System]\n\nDescription", SYSTEM, SYSTEM_M(E))
        x = box("l1-example-external", 1060, ey + 90,
                "External System\n[Software System]\n\nDescription", EXTERNAL, SYSTEM_M(E, True))
        arrow("l1-example-rel-customer-system", (368, ey + 155), (572, ey + 155),
              rel_meta(True, [1], E), "Uses\n[HTTPS]", p, s)
        arrow("l1-example-rel-system-external", (828, ey + 155), (1052, ey + 155),
              rel_meta(True, [1], E), "Sends e-mails using\n[SMTP]", s, x)

    # Level 2 · Container
    sy = o["l2"]
    y0 = sy + 100
    box("l2-template-container", 80, y0 + 60,
        "Container Name\n[Container: Technology]\n\nDescription", CONTAINER, CONTAINER_M(T))
    database("l2-template-database", 380, y0 + 60,
             "Database Name\n[Container: Database]\n\nDescription", CONTAINER_M(T, "database"))
    queue("l2-template-queue", 695, y0 + 75, "Queue Name\n[Container: Queue]\n\nDescription",
          CONTAINER_M(T, "queue"))
    text("l2-template-title-body", 1060, y0 + 80,
         "Title:\n[Container] diagram for <Software System>",
         keyed(meta("title", T, [2], "c4.title.l2"), "l2-template-title"), part="body")
    if full:
        ey = sy + 330
        p = person("l2-example-customer", 80, ey + 30, "Customer\n[Person]\n\nDescription",
                   PERSON_M(E))
        boundary("l2-example-system", 480, ey, 1160, 470, "Software System\n[Software System]",
                 bnd_meta("softwareSystem", [2], E))
        web = box("l2-example-web", 520, ey + 90,
                  "Web Application\n[Container: Blazor]\n\nDescription", CONTAINER,
                  CONTAINER_M(E))
        api = box("l2-example-api", 920, ey + 90,
                  "API Application\n[Container: ASP.NET Core]\n\nDescription", CONTAINER,
                  CONTAINER_M(E))
        db = database("l2-example-db", 1340, ey + 90,
                      "Database\n[Container: PostgreSQL]\n\nDescription",
                      CONTAINER_M(E, "database"))
        q = queue("l2-example-broker", 910, ey + 310,
                  "Message Broker\n[Container: RabbitMQ]\n\nDescription", CONTAINER_M(E, "queue"))
        x = box("l2-example-external", 1760, ey + 295,
                "External System\n[Software System]\n\nDescription", EXTERNAL, SYSTEM_M(E, True))
        arrow("l2-example-rel-customer-web", (328, ey + 155), (512, ey + 155),
              rel_meta(True, [2], E), "Uses\n[HTTPS]", p, web)
        arrow("l2-example-rel-web-api", (768, ey + 155), (912, ey + 155),
              rel_meta(True, [2], E), "Makes API calls\n[JSON/HTTPS]", web, api)
        arrow("l2-example-rel-api-db", (1168, ey + 155), (1332, ey + 155),
              rel_meta(True, [2], E), "Reads/writes\n[SQL/TCP]", api, db)
        arrow("l2-example-rel-api-broker", (1040, ey + 228), (1040, ey + 302),
              rel_meta(False, [2], E), "Publishes to\n[AMQP]", api, q, dashed=True)
        arrow("l2-example-rel-external-broker", (1752, ey + 360), (1193, ey + 360),
              rel_meta(False, [2], E), "Subscribes to\n[AMQP]", x, q, dashed=True)

    # Level 3 · Component
    sy = o["l3"]
    y0 = sy + 100
    box("l3-template-component", 80, y0 + 60,
        "Component Name\n[Component: Technology]\n\nDescription", COMPONENT, COMPONENT_M(T))
    text("l3-template-title-body", 400, y0 + 80,
         "Title:\n[Component] diagram for <Software System> - <Container>",
         keyed(meta("title", T, [3], "c4.title.l3"), "l3-template-title"), part="body")
    if full:
        ey = sy + 330
        web = box("l3-example-web", 80, ey + 90,
                  "Web Application\n[Container: Blazor]\n\nDescription", CONTAINER,
                  CONTAINER_M(E))
        boundary("l3-example-api", 480, ey, 1160, 490,
                 "API Application\n[Container: ASP.NET Core]", bnd_meta("container", [3], E))
        ctl = box("l3-example-controller", 520, ey + 90,
                  "Controller\n[Component: ASP.NET Core]\n\nDescription", COMPONENT,
                  COMPONENT_M(E))
        uc = box("l3-example-usecase", 920, ey + 90, "Use Case\n[Component: C#]\n\nDescription",
                 COMPONENT, COMPONENT_M(E))
        repo = box("l3-example-repository", 1340, ey + 90,
                   "Repository\n[Component: EF Core]\n\nDescription", COMPONENT, COMPONENT_M(E))
        pub = box("l3-example-publisher", 920, ey + 310,
                  "Message Publisher\n[Component: C#]\n\nDescription", COMPONENT, COMPONENT_M(E))
        db = database("l3-example-db", 1760, ey + 90,
                      "Database\n[Container: PostgreSQL]\n\nDescription",
                      CONTAINER_M(E, "database"))
        q = queue("l3-example-broker", 1760, ey + 325,
                  "Message Broker\n[Container: RabbitMQ]\n\nDescription", CONTAINER_M(E, "queue"))
        arrow("l3-example-rel-web-controller", (328, ey + 155), (512, ey + 155),
              rel_meta(True, [3], E), "Makes API calls\n[JSON/HTTPS]", web, ctl)
        arrow("l3-example-rel-controller-usecase", (768, ey + 155), (912, ey + 155),
              rel_meta(True, [3], E), "Calls", ctl, uc)
        arrow("l3-example-rel-usecase-repository", (1168, ey + 155), (1332, ey + 155),
              rel_meta(True, [3], E), "Uses", uc, repo)
        arrow("l3-example-rel-repository-db", (1588, ey + 155), (1752, ey + 155),
              rel_meta(True, [3], E), "Reads/writes\n[SQL/TCP]", repo, db)
        arrow("l3-example-rel-usecase-publisher", (1040, ey + 228), (1040, ey + 302),
              rel_meta(True, [3], E), "Uses", uc, pub)
        arrow("l3-example-rel-publisher-broker", (1168, ey + 375), (1737, ey + 375),
              rel_meta(False, [3], E), "Publishes to\n[AMQP]", pub, q, dashed=True)

    # Level 4 · Code
    sy = o["l4"]
    y0 = sy + 100
    cls = uml_class("l4-template-class", 80, y0, "ClassName",
                    ["+ Id: Guid\n- name: string", "+ DoWork(input): Result\n- Validate(): bool"],
                    CODE_M(T, "class"))
    itf = uml_class("l4-template-interface", 560, y0, "«interface»\nIServiceName",
                    ["+ DoWork(input): Result"], CODE_M(T, "interface"))
    uml_class("l4-template-record", 1040, y0, "«record»\nValueObject",
              ["+ Amount: decimal\n+ Currency: string"], CODE_M(T, "record"))
    if full:
        arrow("l4-example-rel-class-interface", (368, y0 + 30), (552, y0 + 30),
              meta("relationship", E, [4], "c4.code.rel.realization", sync=True),
              "implements", cls, itf, dashed=True, head="triangle")
    lx = 1480
    for i, (kind, lbl, dashed, head) in enumerate([
        ("inheritance", "Inheritance (extends)", False, "triangle"),
        ("realization", "Realization (implements)", True, "triangle"),
        ("association", "Association (has / calls)", False, "arrow"),
        ("dependency", "Dependency (uses)", True, "arrow"),
    ]):
        ay = y0 + 20 + i * 60
        key = f"l4-template-rel-{kind}"
        m = keyed(meta("relationship", T, [4], f"c4.code.rel.{kind}", sync=True), key)
        arrow(key, (lx, ay), (lx + 160, ay), m, dashed=dashed, head=head)
        # caption is panel chrome, not part of the template (it would be copied along)
        text(f"library-caption-{kind}", lx + 180, ay - 10, lbl, CHROME([4]), part="caption",
             size=16, locked=True)

    # Boundaries & relationships
    sy = o["shared"]
    y0 = sy + 100
    boundary("shared-template-boundary-enterprise", 80, y0, 400, 240,
             "Enterprise Name\n[Enterprise]", bnd_meta("enterprise", [1], T))
    boundary("shared-template-boundary-system", 540, y0, 400, 240,
             "Software System\n[Software System]", bnd_meta("softwareSystem", [2], T))
    boundary("shared-template-boundary-container", 1000, y0, 400, 240,
             "Container Name\n[Container: Technology]", bnd_meta("container", [3], T))
    for k, yy in (("sync", 60), ("async", 180)):
        key = f"shared-template-rel-{k}"
        m = keyed(rel_meta(k == "sync", [1, 2, 3], T), key)
        arrow(key, (1520, y0 + yy), (1760, y0 + yy), m, "Verb phrase\n[Protocol]",
              dashed=k == "async")
        text(f"library-caption-{k}", 1790, y0 + yy - 10, k, CHROME([1, 2, 3]), part="caption",
             color="#868e96", locked=True)

    # Notation & legend
    sy = o["legend"]
    y0 = sy + 100
    g = "group-legend"
    LEG = keyed(meta("legend", T, [1, 2, 3, 4], "c4.legend"), "legend")
    text("legend-body", 80, y0, "Key", LEG, part="body", size=20, groupIds=[g])
    kx = 80
    for key, lbl, style in [("person", "Person", PERSON),
                            ("person-external", "External Person", EXT_PERSON),
                            ("system", "Software System", SYSTEM),
                            ("system-external", "External System", EXTERNAL),
                            ("container", "Container", CONTAINER),
                            ("component", "Component", COMPONENT)]:
        r = base("rectangle", f"legend-swatch-{key}", kx, y0 + 40, 160, 60, LEG, "swatch",
                 stroke=style[1], bg=style[0], roundness={"type": 3}, groupIds=[g])
        text(f"legend-swatch-{key}-label", 0, 0, lbl, LEG, size=14, color=style[2],
             align="center", valign="middle", container=r, groupIds=[g])
        kx += 180
    ky = y0 + 140
    for k, x0, dashed in (("sync", 80, False), ("async", 480, True)):
        base("arrow", f"legend-rel-{k}", x0, ky, 160, 0, LEG, "swatch", stroke=REL,
             strokeStyle="dashed" if dashed else "solid", roundness={"type": 2},
             points=[[0, 0], [160, 0]], lastCommittedPoint=None, startBinding=None,
             endBinding=None, startArrowhead=None, endArrowhead="arrow", elbowed=False,
             groupIds=[g])
    text("legend-rel-sync-caption", 260, ky - 10, "Synchronous call", LEG, part="caption",
         groupIds=[g])
    text("legend-rel-async-caption", 660, ky - 10, "Asynchronous message", LEG,
         part="caption", groupIds=[g])
    bx = base("rectangle", "legend-boundary", 900, ky - 25, 160, 50, LEG, "swatch",
              stroke="#444444", strokeStyle="dashed", roundness={"type": 3}, groupIds=[g])
    text("legend-boundary-label", 0, 0, "Boundary", LEG, size=14, color="#444444",
         align="center", valign="middle", container=bx, groupIds=[g])
    text("guide-conventions-title", 1260, y0, "Label conventions", GUIDE, part="title", size=20)
    text("guide-conventions", 1260, y0 + 40,
         "\n".join(CONVENTIONS),
         GUIDE, part="rules", size=16)

    # invariants
    ids = [e["id"] for e in elements]
    assert len(ids) == len(set(ids)), "duplicate ids"
    keys = {}
    for e in elements:
        m = e["customData"]["c4Metadata"]
        if m["role"] == T:
            keys.setdefault(m["templateId"], set()).add(m["elementKey"])
    multi = {t: k for t, k in keys.items() if len(k) > 1}
    assert not multi, f"templateId used by several templates: {multi}"
    return elements


ITEM_NAMES = {
    "c4.person": "Person", "c4.person.external": "Person · external",
    "c4.softwareSystem": "Software System",
    "c4.softwareSystem.external": "Software System · external",
    "c4.container": "Container", "c4.container.database": "Container · database",
    "c4.container.queue": "Container · queue", "c4.component": "Component",
    "c4.code.class": "Code · class", "c4.code.interface": "Code · interface",
    "c4.code.record": "Code · record",
    "c4.code.rel.inheritance": "Code relationship · inheritance",
    "c4.code.rel.realization": "Code relationship · realization",
    "c4.code.rel.association": "Code relationship · association",
    "c4.code.rel.dependency": "Code relationship · dependency",
    "c4.boundary.enterprise": "Boundary · enterprise",
    "c4.boundary.softwareSystem": "Boundary · software system",
    "c4.boundary.container": "Boundary · container",
    "c4.rel.sync": "Relationship · sync", "c4.rel.async": "Relationship · async",
    "c4.title.l1": "Title · L1 System Context", "c4.title.l2": "Title · L2 Container",
    "c4.title.l3": "Title · L3 Component", "c4.legend": "Legend / key",
}

SOURCE = "https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor"


def write_diagram(path, els):
    doc = {"type": "excalidraw", "version": 2, "source": SOURCE, "elements": els,
           "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"}, "files": {}}
    with open(path, "w") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
    print(f"wrote {len(els):4d} elements to {path}")


def write_library(path, els):
    guide = [e for e in els if e["customData"]["c4Metadata"]["kind"] == "guide"]
    items = [{"id": "item-guide", "status": "unpublished", "created": NOW,
              "name": "C4 guide: read me first (jq preferred, Python fallback)",
              "elements": guide}]
    by_key = {}
    for e in els:
        m = e["customData"]["c4Metadata"]
        if m["role"] == T:
            by_key.setdefault((m["templateId"], m["elementKey"]), []).append(e)
    for (tid, _), parts in by_key.items():
        items.append({"id": f"item-{tid}", "status": "unpublished", "created": NOW,
                      "name": f"{ITEM_NAMES[tid]} ({tid})", "elements": parts})
    lib = {
        "type": "excalidrawlib", "version": 2, "source": SOURCE,
        "c4Metadata": {
            "schema": SCHEMA,
            "about": "C4 model template library for Excalidraw. Every element carries "
                     "customData.c4Metadata. libraryItems[0] is the guide (rules, schema and "
                     "these same queries as text). Excalidraw drops this top-level key if it "
                     "re-saves the file; the guide item keeps everything. The same content is "
                     f"in {MD_NAME} when that file sits next to this library.",
            "tooling": TOOLING,
            "readFirst": lib_guide_text(),
            "queries": [{"id": i, "title": t, "jq": j, "python": p}
                        for i, t, j, p in sections("lib")],
        },
        "libraryItems": items,
    }
    with open(path, "w") as f:
        json.dump(lib, f, indent=2, ensure_ascii=False)
    print(f"wrote {len(items):4d} library items to {path}")


def write_markdown(path, els):
    levels = {}
    for e in els:
        m = e["customData"]["c4Metadata"]
        if m["role"] == T:
            levels.setdefault(m["templateId"], m["c4Levels"])
    md = lambda items: "\n".join(f"- {i}" for i in items)

    def recipes(mode, only=None):
        out = []
        for rid, title, j, p in sections(mode):
            if only and rid not in only:
                continue
            out += [f"### {title}", "", "**jq (preferred)**", "", "```bash", j, "```", "",
                    "**Python 3 (fallback, only if jq is missing)**", "", "```python", p, "```", ""]
        return "\n".join(out)

    doc = f"""# C4 starter: instructions for humans and agents

Schema: `{SCHEMA}`. This file is generated together with the three files below; keep them together.

> **Agents:** use **jq** (preferred; check with `jq --version`, needs >= 1.6). Use **Python 3 only
> if jq is missing**: every jq recipe below has a Python equivalent. Never read a whole
> `.excalidraw` or `.excalidrawlib` file into context: query it with the recipes.
>
> **Why jq is preferred:**
> - **Self-contained:** each jq recipe is one command that reads the file, does one job and
>   prints only the result. The Python versions depend on a setup block run first in the same
>   session.
> - **Fewer tokens per step:** because each jq command stands alone, an agent sends just that
>   command. Without a persistent Python session, every Python step has to resend the setup
>   block as well.
> - **Less to get wrong:** jq is built for selecting and reshaping JSON. There's no loop,
>   file handling or save step to write by hand, and an edit only replaces the file once the
>   whole command has succeeded.
> - **Ubiquitous:** jq is common on developer machines and CI images, and the commands work
>   the same in any agent tool that has a shell.

## Files

| File | Holds | Use it to |
|---|---|---|
| `c4-starter-templates-and-worked-examples.excalidraw` | templates, worked examples per level, legend | start a diagram and learn from examples |
| `c4-starter-templates-only.excalidraw` | templates and legend | start a diagram with less to read and strip |
| `{LIB_NAME}` | one library item per template, plus a guide item | drag templates from Excalidraw's library panel, or use it as an agent's template source |
| `{MD_NAME}` | this file | read first |

## What this is

{WHAT}

## For humans

{md(HUMANS)}

## For agents: which tool to use

{md(TOOLS)}

## For agents: rules

{md(AGENT_RULES)}

## Label conventions

{md(CONVENTIONS)}

## Metadata: `customData.c4Metadata`

| Field | Values |
|---|---|
""" + "\n".join(f"| `{n}` | {d.replace(' | ', ' · ')} |" for n, d in FIELDS) + """

### Template ids

| templateId | Template | C4 levels |
|---|---|---|
""" + "\n".join(f"| `{t}` | {ITEM_NAMES[t]} | {', '.join(map(str, levels[t]))} |"
                for t in ITEM_NAMES) + f"""

## Recipes for diagram files (`.excalidraw`)

Each recipe shows jq first (preferred) and its Python 3 equivalent (fallback). Run the setup
once per shell or Python session; replace the example arguments with yours.

{recipes("diagram")}
## Recipes when the templates come from `{LIB_NAME}`

Only these steps change: they read templates from the library and write into your diagram.
Connect, summarise, check and strip are the same as above.

{recipes("lib", {"setup", "guide", "list", "get", "instantiate"})}"""
    with open(path, "w") as f:
        f.write(doc.rstrip() + "\n")
    print(f"wrote {len(doc.splitlines()):4d} lines to {path}")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    write_diagram(os.path.join(out, "c4-starter-templates-and-worked-examples.excalidraw"),
                  build("full"))
    lite = build("lite")
    write_diagram(os.path.join(out, "c4-starter-templates-only.excalidraw"), lite)
    write_markdown(os.path.join(out, MD_NAME), lite)
    lib_els = [e for e in build("lib")
               if e["customData"]["c4Metadata"]["kind"] != "library-chrome"]
    write_library(os.path.join(out, "c4-starter.excalidrawlib"), lib_els)
