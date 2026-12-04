# C4 Starter for Excalidraw

Agent-friendly C4 model templates, made for the
[Excalidraw VS Code extension](https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor):
coding agents read, copy and connect them; you see and adjust the result in the editor.

![C4 starter: templates only](images/c4-starter-templates-only.png)

## What's in it

| File | Use it to |
|---|---|
| `c4-starter-templates-and-worked-examples.excalidraw` | start a diagram, with a worked example per C4 level |
| `c4-starter-templates-only.excalidraw` | start a diagram with templates only (smaller) |
| `c4-starter.excalidrawlib` | add the templates to Excalidraw's library panel |
| `c4-starter-instructions.md` | full instructions, metadata reference and agent recipes |
| `c4-starter-generator/` | the scripts that generate and test all of the above |

Templates cover every C4 level: people, software systems, containers (including database and
queue shapes), components, code (class, interface, record), boundaries, relationships, diagram
titles and a legend.

## How it works

Every element carries machine-readable metadata in Excalidraw's `customData` field:

```json
"customData": {
  "c4Metadata": {
    "schema": "c4-excalidraw/1", "kind": "element", "type": "container",
    "variant": "database", "c4Levels": [2, 3], "role": "template",
    "templateId": "c4.container.database", "elementKey": "l2-template-database", "part": "body"
  }
}
```

Agents find templates by `templateId`, copy and connect them with tested **jq** commands (Python 3
equivalents included), and never need to read the whole file. Names, technologies and
descriptions stay in the visible labels only.

## Use it with an agent

1. Copy a starter `.excalidraw` file into your project and open it in VS Code with the
   [Excalidraw extension](https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor).
2. Put `c4-starter-instructions.md` next to it.
3. Ask your agent, for example:
   *"Read c4-starter-instructions.md, then draw a container diagram of our order service in
   my-diagram.excalidraw."*
4. **Reopen the file** to see the agent's changes. The extension doesn't reload files changed
   on disk.
5. Adjust the layout in the editor and save. Saving keeps the metadata, so the agent can
   continue from your version.
6. When done, ask the agent to strip the library so only your diagram remains.

Don't let the agent write while the editor has unsaved changes: one side would overwrite the
other.

Built and tested with Claude Code; any agent that can run shell commands should work. jq >= 1.6
is preferred; Python 3 is the fallback.

## Use it by hand

Open a starter file and copy templates out (Ctrl+C / Ctrl+V), or load `c4-starter.excalidrawlib`
into Excalidraw's library panel and drag templates in. Then edit each label:
`Name / [Type: Technology] / Description`.

## When to use this, and when to use Structurizr

Use **C4 Starter for Excalidraw** for sketching: early design, workshops, explaining an idea,
mixing C4 with free drawing, with an agent doing the copying and connecting.

Use **[Structurizr](https://structurizr.com/)** when the architecture becomes documentation
you maintain: one model, many consistent views, validation, reviewable diffs.

## Limits

- Agents place shapes by coordinates and can't see the canvas: expect to tidy the layout yourself.
- The connect recipe draws left-to-right arrows; other directions need adjusting.
- Each file is one diagram, not a shared model: renaming an element in one diagram doesn't
  update the others.
- The recipes were tested with jq 1.8.1.

## Regenerate

The four files are generated. Edit `c4-starter-generator/c4_excalidraw.py`, not the outputs:

```bash
python3 c4-starter-generator/c4_excalidraw.py   # write the files
python3 c4-starter-generator/check.py           # structural checks
python3 c4-starter-generator/test_recipes.py    # run every published recipe with jq and Python
```

See [c4-starter-generator/README.md](c4-starter-generator/README.md).

## Credits

- The [C4 model](https://c4model.com) is by Simon Brown, licensed CC BY 4.0.
- The generator, checks and recipes were written by an AI coding agent (Claude Code) in a
  session directed by the repository author.

## License

[MIT](LICENSE). The C4 model itself is by Simon Brown, licensed CC BY 4.0 (see Credits).
