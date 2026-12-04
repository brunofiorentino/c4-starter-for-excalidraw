# C4 starter: instructions for humans and agents

Schema: `c4-excalidraw/1`. This file is generated together with the three files below; keep them together.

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
| `c4-starter.excalidrawlib` | one library item per template, plus a guide item | drag templates from Excalidraw's library panel, or use it as an agent's template source |
| `c4-starter-instructions.md` | this file | read first |

## What this is

A C4 model template library for Excalidraw: templates for each zoom level (L1 System Context, L2 Container, L3 Component, L4 Code), boundaries and relationships, and a notation key. Every element carries customData.c4Metadata (schema c4-excalidraw/1).

## For humans

- Copy a template (Ctrl+C / Ctrl+V, or drag it from the library panel), then edit its label: Name / [Type: Technology] / Description.
- One zoom level per diagram; give every diagram a title and a key (the legend).
- In the .excalidraw starters the fence and panels are locked: right-click > Unlock all to move or delete them.

## For agents: which tool to use

- PREFERRED: jq (>= 1.6). Check first with: jq --version
- FALLBACK: python3, ONLY if jq is not installed. Every jq recipe has a Python equivalent.
- Do not read a whole .excalidraw / .excalidrawlib file into context: query it with the recipes.

## For agents: rules

- Identify elements by customData.c4Metadata (templateId, type, variant), never by colour or shape.
- All parts of one C4 element share c4Metadata.elementKey; ids are "<elementKey>-<part>".
- Name, technology and description live ONLY in the visible label; never copy them to customData.
- Draw by instantiating templates (new elementKey, role "instance"), then connect them with c4.rel.sync / c4.rel.async. Keep links two-way: the "check links" recipe finds broken ones.
- Arrows follow the dependency / data flow. Solid = sync, dashed = async. Label: verb phrase [protocol].
- Roles "library", "template" and "example" are not part of your model: the "strip" recipe removes them.

## Label conventions

- Element: Name / [Type: Technology] / one-sentence responsibility
- Relationship: verb phrase + [protocol], e.g. "Reads/writes [SQL/TCP]"
- Arrow points in the direction of the dependency or data flow
- Every diagram: a title, a key, and one level of zoom only

## Metadata: `customData.c4Metadata`

| Field | Values |
|---|---|
| `schema` | "c4-excalidraw/1" |
| `kind` | element · relationship · boundary · title · legend · guide · library-chrome |
| `type` | person · softwareSystem · container · component · codeElement |
| `variant` | default · database · queue · class · interface · record |
| `external` | true · false |
| `c4Levels` | C4 levels where it may appear, e.g. [2, 3] |
| `role` | template · example · instance · library |
| `elementKey` | shared by all parts of one element; ids are "<elementKey>-<part>" |
| `part` | body · head · cap · side · label · compartment · ... |
| `templateId` | e.g. "c4.container.database" (list below) |
| `sync` | relationships only: true · false |
| `scope` | boundaries only: enterprise · softwareSystem · container |

### Template ids

| templateId | Template | C4 levels |
|---|---|---|
| `c4.person` | Person | 1, 2, 3 |
| `c4.person.external` | Person · external | 1, 2, 3 |
| `c4.softwareSystem` | Software System | 1, 2, 3 |
| `c4.softwareSystem.external` | Software System · external | 1, 2, 3 |
| `c4.container` | Container | 2, 3 |
| `c4.container.database` | Container · database | 2, 3 |
| `c4.container.queue` | Container · queue | 2, 3 |
| `c4.component` | Component | 3 |
| `c4.code.class` | Code · class | 4 |
| `c4.code.interface` | Code · interface | 4 |
| `c4.code.record` | Code · record | 4 |
| `c4.code.rel.inheritance` | Code relationship · inheritance | 4 |
| `c4.code.rel.realization` | Code relationship · realization | 4 |
| `c4.code.rel.association` | Code relationship · association | 4 |
| `c4.code.rel.dependency` | Code relationship · dependency | 4 |
| `c4.boundary.enterprise` | Boundary · enterprise | 1 |
| `c4.boundary.softwareSystem` | Boundary · software system | 2 |
| `c4.boundary.container` | Boundary · container | 3 |
| `c4.rel.sync` | Relationship · sync | 1, 2, 3 |
| `c4.rel.async` | Relationship · async | 1, 2, 3 |
| `c4.title.l1` | Title · L1 System Context | 1 |
| `c4.title.l2` | Title · L2 Container | 2 |
| `c4.title.l3` | Title · L3 Component | 3 |
| `c4.legend` | Legend / key | 1, 2, 3, 4 |

## Recipes for diagram files (`.excalidraw`)

Each recipe shows jq first (preferred) and its Python 3 equivalent (fallback). Run the setup
once per shell or Python session; replace the example arguments with yours.

### 0. Setup

**jq (preferred)**

```bash
# PREFERRED. Check: jq --version (needs >= 1.6). Missing? Use the Python version.
# Commands print to stdout; edits write back through a temp file.
F=my-diagram.excalidraw      # this file, or a diagram started from it
```

**Python 3 (fallback, only if jq is missing)**

```python
# FALLBACK: use only if jq is not installed.
import json, re
from itertools import groupby
F = "my-diagram.excalidraw"  # this file, or a diagram started from it
doc = json.load(open(F)); E = doc["elements"]
c4 = lambda e: (e.get("customData") or {}).get("c4Metadata") or {}
save = lambda: json.dump(doc, open(F, "w"), indent=2)
```

### 1. List templates

**jq (preferred)**

```bash
jq -r '.elements[] | .customData.c4Metadata // empty
  | select(.role == "template" and .part == "body") | .templateId' "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
print(*[c4(e)["templateId"] for e in E
        if c4(e).get("role") == "template" and c4(e).get("part") == "body"], sep="\n")
```

### 2. Get one template (every part)

**jq (preferred)**

```bash
jq --arg t c4.container.database \
  '[.elements[] | select(.customData.c4Metadata | .templateId == $t and .role == "template")]' "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
T = "c4.container.database"
tpl = [e for e in E if c4(e).get("templateId") == T and c4(e).get("role") == "template"]
print(json.dumps(tpl, indent=2))
```

### 3. Instantiate a template at (x, y) under a new elementKey (also for c4.rel.sync / async)

**jq (preferred)**

```bash
jq --arg t c4.container.database --arg new db --argjson x 900 --argjson y 0 '
  [.elements[]
    | select(.customData.c4Metadata | .templateId == $t and .role == "template")] as $tpl
  | $tpl[0].customData.c4Metadata.elementKey as $old
  | ($tpl | map(.x) | min) as $x0 | ($tpl | map(.y) | min) as $y0
  | .elements += [$tpl[]
      | walk(if type == "string" then sub("^(?<p>(group-)?)" + $old; "\(.p)\($new)") else . end)
      | .x += $x - $x0 | .y += $y - $y0 | .customData.c4Metadata.role = "instance"]
' "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
T, NEW, X, Y = "c4.container.database", "db", 900, 0
tpl = [e for e in E if c4(e).get("templateId") == T and c4(e).get("role") == "template"]
old = c4(tpl[0])["elementKey"]
x0, y0 = min(e["x"] for e in tpl), min(e["y"] for e in tpl)
new = json.loads(re.sub(r'"(group-)?' + re.escape(old),
                        lambda m: f'"{m[1] or ""}{NEW}', json.dumps(tpl)))
for e in new: e["x"] += X - x0; e["y"] += Y - y0; c4(e)["role"] = "instance"
E.extend(new); save()
```

### 4. Connect two instances with an instantiated relationship (source left of target)

**jq (preferred)**

```bash
jq --arg a api-to-db --arg s api-body --arg d db-body '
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
' "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
A, S, D = "api-to-db", "api-body", "db-body"
by = {e["id"]: e for e in E}; s, d, a, l = by[S], by[D], by[A + "-body"], by[A + "-label"]
x0, y0 = s["x"] + s["width"] + 8, s["y"] + s["height"] / 2
dx, dy = d["x"] - 8 - x0, d["y"] + d["height"] / 2 - y0
a.update(x=x0, y=y0, points=[[0, 0], [dx, dy]], width=abs(dx), height=abs(dy),
         startBinding={"elementId": S, "focus": 0, "gap": 8},
         endBinding={"elementId": D, "focus": 0, "gap": 8})
l.update(x=x0 + dx / 2 - l["width"] / 2, y=y0 + dy / 2 - l["height"] / 2)
for e in (s, d):
    e["boundElements"] = (e["boundElements"] or []) + [{"type": "arrow", "id": a["id"]}]
save()
```

### 5. Summarise your model (instances only): elementKey, type, label

**jq (preferred)**

```bash
jq -r '[.elements[] | select(.customData.c4Metadata.role == "instance")]
  | group_by(.customData.c4Metadata.elementKey)[]
  | [.[0].customData.c4Metadata | .elementKey, (.type // .kind)]
    + [(map(select(.type == "text"))[0].text // "") | gsub("\n+"; " / ")]
  | @tsv' "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
key = lambda e: c4(e)["elementKey"]
inst = sorted((e for e in E if c4(e).get("role") == "instance"), key=key)
for k, g in groupby(inst, key=key):
    g = list(g); t = next((e["text"] for e in g if e["type"] == "text"), "")
    print(k, c4(g[0]).get("type") or c4(g[0])["kind"], re.sub(r"\n+", " / ", t), sep="\t")
```

### 6. Check that links are two-way (no output = OK)

**jq (preferred)**

```bash
jq -r '(.elements | INDEX(.id)) as $by | .elements[] | . as $e
  | ([$e.containerId, $e.startBinding.elementId, $e.endBinding.elementId] | map(select(.)))[]
  | select([$by[.].boundElements[]?.id] | index($e.id) | not)
  | "\($e.id) -> \(.) is not linked back"' "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
by = {e["id"]: e for e in E}
for e in E:
    for t in filter(None, [e.get("containerId"), (e.get("startBinding") or {}).get("elementId"),
                           (e.get("endBinding") or {}).get("elementId")]):
        if e["id"] not in [b["id"] for b in by.get(t, {}).get("boundElements") or []]:
            print(e["id"], "->", t, "is not linked back")
```

### 7. Strip the library: keep only your model (untagged elements are kept too)

**jq (preferred)**

```bash
jq '.elements |= map(select((.customData.c4Metadata.role // "instance") == "instance"))' \
  "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
doc["elements"] = [e for e in E if c4(e).get("role", "instance") == "instance"]; save()
```

## Recipes when the templates come from `c4-starter.excalidrawlib`

Only these steps change: they read templates from the library and write into your diagram.
Connect, summarise, check and strip are the same as above.

### 0. Setup

**jq (preferred)**

```bash
# PREFERRED. Check: jq --version (needs >= 1.6). Missing? Use the Python version.
# Commands print to stdout; edits write back through a temp file.
LIB=c4-starter.excalidrawlib   # this library
F=my-diagram.excalidraw        # your diagram (created empty if missing)
[ -f "$F" ] || echo '{"type":"excalidraw","version":2,"elements":[],"files":{}}' > "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
# FALLBACK: use only if jq is not installed.
import json, re
from itertools import groupby
LIB, F = "c4-starter.excalidrawlib", "my-diagram.excalidraw"
L = [e for it in json.load(open(LIB))["libraryItems"] for e in it["elements"]]
try: doc = json.load(open(F))
except FileNotFoundError: doc = {"type": "excalidraw", "version": 2, "elements": [], "files": {}}
E = doc["elements"]
c4 = lambda e: (e.get("customData") or {}).get("c4Metadata") or {}
save = lambda: json.dump(doc, open(F, "w"), indent=2)
```

### 1. Read the guide

**jq (preferred)**

```bash
jq -r '.libraryItems[].elements[] | select(.customData.c4Metadata.kind == "guide") | .text' "$LIB"
```

**Python 3 (fallback, only if jq is missing)**

```python
print("\n".join(e["text"] for e in L if c4(e).get("kind") == "guide"))
```

### 2. List templates

**jq (preferred)**

```bash
jq -r '.libraryItems[].elements[] | .customData.c4Metadata // empty
  | select(.role == "template" and .part == "body") | .templateId' "$LIB"
```

**Python 3 (fallback, only if jq is missing)**

```python
print(*[c4(e)["templateId"] for e in L
        if c4(e).get("role") == "template" and c4(e).get("part") == "body"], sep="\n")
```

### 3. Get one template (every part)

**jq (preferred)**

```bash
jq --arg t c4.container.database \
  '[.libraryItems[].elements[] | select(.customData.c4Metadata | .templateId == $t and .role == "template")]' "$LIB"
```

**Python 3 (fallback, only if jq is missing)**

```python
T = "c4.container.database"
tpl = [e for e in L if c4(e).get("templateId") == T and c4(e).get("role") == "template"]
print(json.dumps(tpl, indent=2))
```

### 4. Instantiate a template at (x, y) under a new elementKey (also for c4.rel.sync / async)

**jq (preferred)**

```bash
jq --slurpfile lib "$LIB" --arg t c4.container.database --arg new db --argjson x 900 --argjson y 0 '
  [$lib[0].libraryItems[].elements[]
    | select(.customData.c4Metadata | .templateId == $t and .role == "template")] as $tpl
  | $tpl[0].customData.c4Metadata.elementKey as $old
  | ($tpl | map(.x) | min) as $x0 | ($tpl | map(.y) | min) as $y0
  | .elements += [$tpl[]
      | walk(if type == "string" then sub("^(?<p>(group-)?)" + $old; "\(.p)\($new)") else . end)
      | .x += $x - $x0 | .y += $y - $y0 | .customData.c4Metadata.role = "instance"]
' "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```

**Python 3 (fallback, only if jq is missing)**

```python
T, NEW, X, Y = "c4.container.database", "db", 900, 0
tpl = [e for e in L if c4(e).get("templateId") == T and c4(e).get("role") == "template"]
old = c4(tpl[0])["elementKey"]
x0, y0 = min(e["x"] for e in tpl), min(e["y"] for e in tpl)
new = json.loads(re.sub(r'"(group-)?' + re.escape(old),
                        lambda m: f'"{m[1] or ""}{NEW}', json.dumps(tpl)))
for e in new: e["x"] += X - x0; e["y"] += Y - y0; c4(e)["role"] = "instance"
E.extend(new); save()
```
