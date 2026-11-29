# Script log: no duplicate scripts

Every script the plugin writes gets one row in the brand's script log. Before writing a new script, the skill checks the idea against the log, so the user never films the same video twice by accident. Repeating a topic on purpose (a sequel, an update with new numbers, the opposite take) is allowed, but it's a choice, not an accident.

## Where it lives

| Copy | Where | Role |
|---|---|---|
| **Local mirror** | `$TAKE_ONE_HOME/brands/<slug>/log.csv` | Always kept. The dedup check runs against this file (`log.py`), so it works offline and doesn't depend on a connector. |
| **Shared log** | Notion database or Google Sheet, chosen at setup (`log_destination`, `log_target` in the profile) | What the user sees and edits: status, posted links, numbers. |

**The shared log wins for the fields the user edits** (status, posted URL, views, likes, comments, notes). **The local mirror wins for everything the plugin writes** (id, hook, message, keywords, proof). Sync before every check, and push after every add or update.

If `log_destination` is `local`, the CSV is the whole log.

## Columns

Same names and order everywhere: CSV header, Notion properties, Sheet header row.

| Column | Notion type | Written by | Content |
|---|---|---|---|
| Script ID | title | plugin | `YYYYMMDD-<short-slug>`, unique |
| Date | date | plugin | date written |
| Title | rich text | plugin | working title |
| Format | select | plugin | format key from `formats.md` (e.g. `contrarian-take`) |
| Pillar | select | plugin | content pillar from the profile |
| Hook pattern | select | plugin | pattern name from the playbook's hook bank |
| Hook | rich text | plugin | the first sentence as used |
| Core message | rich text | plugin | the one-sentence message |
| Keywords | rich text | plugin | 3–8 topic keywords, comma-separated |
| Proof | rich text | plugin | proof-bank items used, comma-separated |
| Status | select | user | `draft` → `approved` → `filmed` → `posted`, or `dropped` |
| Doc | url | plugin | Notion page or Google Doc of the script |
| Posted URL | url | user | the live video |
| Views | number | user | |
| Likes | number | user | |
| Comments | number | user | |
| Notes | rich text | either | anything else |

## The dedup check (`log.py check`)

Run with the new idea's core message, keywords, hook, hook pattern, format and proof. It compares against every row that isn't `dropped` and returns a verdict.

**Topic similarity** = the higher of:
- the overlap of meaningful words (Jaccard, stopwords removed) between `Core message + Keywords` of the new idea and the logged row, and
- the sequence similarity of the two core messages.

| Verdict | When | What the skill does |
|---|---|---|
| `DUPLICATE` | topic similarity ≥ 0.55, or the hook is ≥ 0.80 similar to a logged hook | Stop. Show the matching row(s). Offer a fresh angle: a sequel ("6 months later"), an update with new numbers, the opposite take, a different format, or a different audience. Write it as-is only if the user says so, and then note "repeat of <id>" in Notes. |
| `OVERLAP` | topic similarity 0.30–0.55 | Go ahead, but make the difference explicit in the frame card ("Overlaps <id> on X; this one is about Y") and use a different hook pattern. |
| `CLEAR` | below 0.30 | Go ahead. |

**Variety warnings** (never block, but follow them unless the user overrides):
- The same **hook pattern** as either of the last 2 scripts → pick another pattern.
- The same **format** as the last 2 scripts → consider another format (a series is exempt).
- A **proof** item used in 2 or more of the last 5 scripts → lead with a different proof.

**Posted matches.** When the matching row is `posted` and has numbers, say how it did. If it performed above the brand's median, a sequel is a good idea; if below, change the angle more.

## Sync with Notion

- **Setup:** create a database named "Script log" (under the page the user picks, or as a private page) with the properties above. Save its URL as `log_target`.
- **Pull** (before a check): query the database, and for each row write the user-edited fields back with `log.py merge` (JSON list of rows keyed by Script ID). Rows that exist only in Notion (added by hand) are added to the mirror.
- **Push** (after add or update): create or update the page whose title is the Script ID. Only set properties that exist in the schema; fetch the schema first if unsure.

## Sync with Google Sheets

- **Setup:** create a spreadsheet named "<Brand> script log" with one tab `Log` and the column names in row 1. Save its URL as `log_target`. Freeze row 1.
- **Pull:** read the `Log` tab, turn it into a JSON list of row objects keyed by the header, and run `log.py merge`.
- **Push:** append new rows; for updates, find the row by Script ID (column A) and update only the changed cells.

## When the connector is missing

Say so in one line ("Google Sheets isn't connected in this session, so the log was updated locally only and will sync next time"), keep the local mirror correct, and add `unsynced` to that row's Notes. On the next run with the connector available, push every row with `unsynced` and remove the flag.

## Status updates

Users say things like "I filmed the pricing one", "posted it: <link>, 12k views, 800 likes", or "drop the copycat script". Update the row with `log.py update`, push it, and pass any numbers to the brain (`brain.py perf`), because performance is a brain signal too.
