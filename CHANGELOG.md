# Changelog

## 0.4.0 · 2026-11-29
- **Styles library:** reference styles now live in `styles/` (one folder per creator style, listed in `styles/index.json`). The first, `bip-founder`, is the former `shared/references/style-playbook.md`. A brand picks its style at setup (`style` in the profile); "change my style" switches it. Each style's source-creator identity sits in its own `banned.txt`, and the checker bans every style's list in every script.
- **Weekly update check:** a SessionStart hook (`hooks/hooks.json` → `shared/scripts/check_updates.py --hook`) fetches the GitHub repo at most once every 7 days and, when there's a newer version or a new or updated style, asks Claude to tell the user and offer the update. It never installs by itself. Settings: `TAKE_ONE_UPDATE_CHECK=off`, `TAKE_ONE_UPDATE_DAYS`, `TAKE_ONE_REPO`.
- New `update` skill: check on demand, show what's new, run the update with the user's OK, and suggest new styles that fit each brand.
- `plugin.json` now has `repository` and `homepage`.

## 0.3.0 · 2026-11-29
- Renamed the plugin from `short-form-scripts` to **Take One** (`take-one`). Skills are now `/take-one:setup`, `/take-one:script` and `/take-one:brain`.
- The data folder moved from `~/.short-form-scripts` to `~/.take-one`, and the override env var from `SFS_HOME` to `TAKE_ONE_HOME`. Move any existing brand folders across.
- GitHub repo renamed to `knivef/take-one` (the old URL redirects).

## 0.2.0 · 2026-11-29
- **Script log** (`shared/references/script-log.md`, `shared/scripts/log.py`): every script gets a row in a Notion database or Google Sheet (chosen at setup), with a local CSV mirror. Before writing, `log.py check` compares the idea against every logged script (topic and hook similarity) and returns DUPLICATE / OVERLAP / CLEAR, plus variety warnings (same hook pattern, format or lead proof as recent scripts). Status updates (filmed, posted, dropped) and posted numbers are synced both ways.
- **Brain** (`shared/references/brain-logic.md`, `shared/scripts/brain.py`, new `brain` skill): a per-brand, local store that learns the speaker's style from explicit preferences, feedback, edits between draft and filmed version, past writing and transcripts, and posted performance. Signals become candidate rules, then Active rules through evidence thresholds; contradictions demote, and the user can retire anything. Measures sentence length, contractions, fillers, numbers, openers, recurring phrases and real wpm. Brain reviews rewrite a voice portrait.
- `setup`: asks where the script log lives (Notion, Google Sheets or local), creates it, initialises the brain, turns the voice answers into explicit rules, and adds an optional Round 7 to seed the brain with past scripts or transcripts.
- `script`: loads the brain with a clear precedence order, runs the dedup check before writing, logs and syncs every script, records feedback and approvals as brain signals, and handles status updates and "what have I covered?".
- `check_script.py`: also bans the brain's Active `[avoid]` phrases.

## 0.1.0 · 2026-11-29
- First version: `setup` (per-brand interview and profile) and `script` (hooks, two-column script, camera notes, edit notes, post, check, save to Notion, Google Docs or local, feedback loop).
- Style playbook and nine format templates distilled from a 58-reel study of a build-in-public creator.
- `check_script.py`: length at the profile's wpm, hook rules, receipts by weight, banned phrases (the profile's list plus the reference creator's identity), open placeholders, filming style and caption.
