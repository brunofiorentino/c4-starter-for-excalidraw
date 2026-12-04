# c4-starter-generator

Scripts that produce the C4 starter files in the parent folder (`diagrams/`):

- `c4-starter-templates-and-worked-examples.excalidraw`
- `c4-starter-templates-only.excalidraw`
- `c4-starter.excalidrawlib`
- `c4-starter-instructions.md`

## Provenance

These scripts were written by an AI coding agent (Claude Code, model Claude Opus 5.5)
during a working session on 2026-12-04, directed step by step by the repository author.
The agent wrote the generator instead of hand-writing the Excalidraw JSON, so the output
is reproducible, and wrote the two check scripts to verify the output mechanically.

**The four files above are generated output.** Change them by editing `c4_excalidraw.py`
and re-running it; direct edits are overwritten on the next run.

## Scripts

| Script | Purpose |
|---|---|
| `c4_excalidraw.py` | Generates the four files: layout, C4 templates, `customData.c4Metadata` on every element, the instructions and the jq/Python recipes. |
| `check.py` | Checks the generated files: two-way label and arrow links, metadata on every element, no overlapping content, everything inside its panel. |
| `test_recipes.py` | Runs every jq and Python recipe exactly as published in the `.md` and the `.excalidrawlib`, and checks both tools give identical results. |

## Usage

Requires Python 3 (standard library only) and, for `test_recipes.py`, jq >= 1.6.
With no arguments, every script works on the folder above this one.

    python3 c4_excalidraw.py [OUT_DIR]   # write the four files
    python3 check.py [FILES...]          # structural checks
    python3 test_recipes.py [DIR]        # run all published recipes, compare jq vs Python

## What is and isn't verified

The checks cover structure and behaviour: links, metadata, layout overlaps, and that the
recipes run and agree. They don't cover how the diagrams look in the Excalidraw VS Code
extension, or whether the C4 content suits your needs.
