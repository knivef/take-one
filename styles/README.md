# Styles

Each folder here is one reference style the plugin can write in, distilled from a study of one creator's videos. A brand picks its style during setup (the profile's `style` field); the default is in `index.json`.

| File | What it is |
|---|---|
| `index.json` | The list of styles: id, name, summary, source, best fit, dates, and paths. The weekly update check compares this file with GitHub to announce new styles. |
| `<id>/playbook.md` | The craft only: hooks, structures, pacing, receipts, register, humor, production, captions, what performs. Organised by the six weight dimensions, so every style plugs into the same profile weights. |
| `<id>/banned.txt` | The source creator's identity (catchphrases, series, story beats, products) as regular expressions. **Every** style's list is banned in **every** script, whichever style the brand uses. |

## Adding a style

1. Analyse the creator in the style library (one folder per creator, following its `ANALYSIS-GUIDE.md`).
2. Write `styles/<id>/playbook.md` from the creator's style guide. Keep the craft and leave out the identity: no name, handle, catchphrases or story. Use the same section layout as `bip-founder/playbook.md` (the six weight dimensions, captions, what performs, never reuse). Pick an id that describes the style, not the person (`bip-founder`, `deadpan-explainer`).
3. Write `styles/<id>/banned.txt` from the style guide's "Never reuse" list.
4. Add the style to `index.json`, bump the plugin version in `.claude-plugin/plugin.json`, add a CHANGELOG entry, then commit and push. Installed copies hear about it at their next weekly update check.
