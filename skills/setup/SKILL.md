---
name: setup
description: One-time setup of a brand for build-in-public short-form video scripts (Reels, TikTok, Shorts). Interviews the user about the brand, the person on camera, their proof points and story, which filming styles they can do, how closely to follow the reference style (six voice weights), where drafts go (Notion, Google Docs or local) and where the script log lives (Notion, Google Sheets or local), then saves a brand profile, creates the script log, and seeds the brand's brain with the user's past writing. Use this whenever the user wants to set up, onboard, add or switch a brand for video scripts, says "set up my video scripts", "new brand", "add a brand", "update my proof points", "change my voice weights", "change my style", "switch to the new style", "change where drafts go", "move my script log", or asks for a script when no brand profile exists yet.
---

# Setup: a brand profile for video scripts

You run a short interview and save what you learn. The `script` skill writes every video from the brand profile, checks every idea against the script log so nothing repeats, and applies what the brain has learned about the speaker. One profile per brand; a user can have many.

## Where things live

- `TAKE_ONE_HOME` = `~/.take-one` (override with the `TAKE_ONE_HOME` env var). Per brand, in `$TAKE_ONE_HOME/brands/<slug>/`:
  - `profile.md`: the brand profile
  - `drafts/`: every script as Markdown
  - `log.csv`: the local mirror of the script log
  - `brain/`: what's been learned about the speaker's style
- `$TAKE_ONE_HOME/config.json`: `{"default_brand": "<slug>"}`.
- Paths below are relative to this skill's base directory:
  - Profile template: `../../shared/assets/profile-template.md`
  - Interview: `references/questions.md`
  - Background: `../../styles/index.json` and the chosen style's `../../styles/<style>/playbook.md` (explaining the weights), `../../shared/references/filming-styles.md`, `../../shared/references/script-log.md` (log columns and sync), `../../shared/references/brain-logic.md`
  - Scripts: `../../shared/scripts/log.py`, `../../shared/scripts/brain.py`

## Step 0: New brand or update?

```bash
ls "${TAKE_ONE_HOME:-$HOME/.take-one}/brands" 2>/dev/null; cat "${TAKE_ONE_HOME:-$HOME/.take-one}/config.json" 2>/dev/null
```

- **Update** ("update my proof points", "change my weights", "change my style" (Round 5's style question, using the styles in `../../styles/index.json`), "switch drafts to Notion", "move my log to Sheets"): read the existing profile, run only the rounds that cover what's changing, update the profile in place, bump `updated`, and show a short diff. If the log moves, create the new shared log, push every row from `log.csv` to it, and update `log_target`. Done.
- **Older profile without `brain/` or `log.csv`:** create them (Step 2) without re-running the interview.
- **New brand**: ask for the brand name if you don't have it, make a slug (lowercase, hyphens), check it isn't taken, then run the full interview.

## Step 1: Explain in three lines, then interview

Tell the user what's about to happen: six short rounds plus an optional seventh (brand, proof and story, voice, filming, style mix, where drafts and the log go, then past writing to learn from), about 10 minutes, brief answers are fine, and anything can be changed later.

Run rounds 1–6 in `references/questions.md`, in order. Rules:
- Send each free-text round as one message and wait for the answers. Don't drip questions one at a time.
- If an answer already covers a later question, don't ask it again.
- If an answer is vague where specifics matter (numbers, the public goal, the CTA), ask one short follow-up. Otherwise take it and move on.
- If the user shares a link (site, app store page, social profile), you may read it to pre-fill answers, then confirm them instead of asking.
- Never invent a number, a credential or a story beat.

## Step 2: Write the profile, the log and the brain

```bash
H="${TAKE_ONE_HOME:-$HOME/.take-one}"; B="$H/brands/<slug>"; mkdir -p "$B/drafts"
python3 ../../shared/scripts/log.py init "$B"
python3 ../../shared/scripts/brain.py init "$B/brain"
```

1. **Profile:** copy `../../shared/assets/profile-template.md` to `$B/profile.md` and fill it in.
   - Frontmatter values exactly as the scripts expect: `style` as a style id from `../../styles/index.json`; `filming_styles` as comma-separated keys; weights as integers 0–3; `wpm` and `max_length_seconds` as integers; `destination` as `notion`, `google-docs` or `local`; `log_destination` as `notion`, `google-sheets` or `local`; the targets as URLs or empty.
   - The proof bank as a table, one proof per row, with a date and whether it's OK to say on camera.
   - Anything skipped stays `<to fill>`.
2. **Shared log:** if `log_destination` isn't `local`, create the Notion database or Google Sheet as Round 6 describes (if that wasn't done during the round) and save `log_target`.
3. **Brain, from Round 3:** each "never say" item becomes an Active `[avoid] "..."` rule, and each phrase they say becomes an Active `[use] "..."` rule, all with source `explicit` and evidence 1 (format in `../../shared/assets/brain/rules.md`). Log one `explicit` signal summarising them:
   ```bash
   python3 ../../shared/scripts/brain.py signal "$B/brain" --type explicit --text "Setup round 3: <summary>"
   ```
4. Set `default_brand` in `config.json` to this slug if it's the first brand, or if the user says so.

## Step 3: Seed the brain (Round 7)

Run Round 7 from `references/questions.md`. For each piece the user shares, follow the ingest and candidate-extraction steps in `../brain/SKILL.md`. If they skip, that's fine: the brain learns from every script they film.

## Step 4: Confirm and suggest a first video

Show a compact summary card:

| | |
|---|---|
| Brand / speaker | ... |
| Audience and goal | ... |
| Filming | styles, crew, max length |
| Style mix | structure 3 · pacing 2 · receipts 3 · register 1 · humor 1 · production 2 (~200 wpm) |
| Series | name + premise |
| Drafts go to | Notion / Google Docs / local, plus the target |
| Script log | Notion / Google Sheets / local, plus the link |
| Brain | N samples, N active rules (e.g. "avoids 'hustle'; says 'here's the thing'") |
| Still to fill | the fields left as `<to fill>` |

Then suggest **three first videos** chosen from the profile, each in one line: format, hook (the actual first sentence) and which proof it uses. Good first picks:
1. The **series call for submissions** (it launches the strongest format).
2. A **contrarian take** from their "changed my mind" answer.
3. A **milestone or origin story** with their best number.

End with: "Say 'write #1' (or any idea) and I'll script it." That hands off to the `script` skill.
