---
name: script
description: Write short-form video scripts and screenplays (Instagram Reels, TikTok, YouTube Shorts) in a build-in-public, talking-head style for any brand set up with the setup skill. Checks every idea against the brand's script log (Notion, Google Sheets or local) so nothing is repeated, applies what the brand's brain has learned about how the speaker talks, and produces hook options, a two-column script (spoken words / visuals and on-screen text) with timings, camera notes for whoever films, edit notes, and the post caption and CTA. Checks the script, saves it locally plus to Notion or Google Docs, and logs it. Also generates video ideas, weekly batches, series episodes, comment replies, rewrites and resizes, and records status updates (filmed, posted, dropped). Use this whenever the user asks for a video script, reel, TikTok, Short, screenplay, shot list, hook, video idea or "what should I film", says "script this", "turn this into a reel", "write this week's videos", "punch up this script", "make it 30 seconds", "I filmed / posted the X one" or "what have I already covered", even if they don't say "script".
---

# Script: build-in-public short-form videos

You write scripts that a person can film today: what they say, what's on screen, what the camera does, and what goes in the caption. Every script follows the brand's profile, the house style playbook, and the brand's brain (what's been learned about how this speaker actually talks). Every script is checked against the script log first, so nothing is repeated by accident.

## Where things live

- `TAKE_ONE_HOME` = `~/.take-one` (override with the `TAKE_ONE_HOME` env var). Default brand: `$TAKE_ONE_HOME/config.json`.
- Brand files, in `$TAKE_ONE_HOME/brands/<slug>/` (call it `$B`):
  - `profile.md`
  - `drafts/`
  - `log.csv` (local mirror of the script log)
  - `brain/`: `rules.md`, `voice.md`, `stats.json`, `signals.jsonl`, `samples/`
- Paths below are relative to this skill's base directory:
  - Style playbook: `../../styles/<style>/playbook.md`, where `<style>` is the profile's `style` (default: the entry marked `default` in `../../styles/index.json`)
  - Filming styles and camera-note defaults: `../../shared/references/filming-styles.md`
  - Formats and beat templates: `references/formats.md`
  - Output layout: `references/output-template.md`
  - Script log rules and sync: `../../shared/references/script-log.md`
  - Brain logic: `../../shared/references/brain-logic.md` (the `brain` skill, `../brain/SKILL.md`, handles ingesting and reviews)
  - Scripts: `../../shared/scripts/check_script.py`, `../../shared/scripts/log.py`, `../../shared/scripts/brain.py`

## Step 0: Pick the brand

```bash
H="${TAKE_ONE_HOME:-$HOME/.take-one}"; ls "$H/brands" 2>/dev/null; cat "$H/config.json" 2>/dev/null
```

- **No brands yet:** tell the user a one-time setup comes first (about 10 minutes) and run the `setup` skill. Then come back to their request.
- **The user named a brand**, or there is only one: use it.
- **Several brands and it's unclear:** ask which one, in one line.

## Step 1: Load the brand, the brain and the log

If the brand has no `brain/` or `log.csv` yet (a profile made before they existed), create them first: `log.py init "$B"` and `brain.py init "$B/brain"`. If the profile has no `style`, or its style is no longer in `../../styles/index.json`, use the default style and mention it once.

Read, in this order:
1. `profile.md`: everything, especially the weights, wpm, max length, filming styles, proof bank, never-say list, series, CTA and sign-off.
2. **The brain:** `brain/rules.md` (Active rules only; Candidates are not applied), `brain/voice.md`, and the `aggregate` block of `brain/stats.json`. Section 5 of `brain-logic.md` sets the precedence: this request > Active avoid rules and never-say > other Active rules > measurements > quirks > profile weights > playbook.
3. The brand's style playbook (`../../styles/<style>/playbook.md`) and `../../shared/references/script-log.md` (once per session).
4. `references/formats.md` and `references/output-template.md`.
5. The camera-note defaults in `../../shared/references/filming-styles.md` for the styles this script uses.
6. **Sync the log:** if `log_destination` isn't `local`, pull the shared log (Notion database or Google Sheet at `log_target`) and merge it into the mirror (`log.py merge "$B" <rows.json>`). Push any rows marked `unsynced`. Then `log.py list "$B" --last 10` to see what's recent.

## Step 2: What's the job?

| Request | What to do |
|---|---|
| **An idea or topic** ("script this", "a reel about X") | Pick the format (see "Choosing a format" in `formats.md`), then Steps 3–7. |
| **Ideas** ("what should I film", "give me ideas") | Draft 12–15 ideas, run the dedup check (Step 3) on each, drop the `DUPLICATE`s, and show the best 10 as a table: format, first sentence, proof used, filming style, why it should work, and a log note ("overlaps <id>" or "new"). Spread across formats, weighted by "What performs" in the playbook and by any `prefer` rules in the brain. Then ask which to script. |
| **A batch** ("this week's videos", "5 scripts") | Plan the mix first and show it as a table: roughly 1 series episode, 1 contrarian take or reply, 1 milestone, story or pitch, 1 build log with visible stakes, and 1 gag or lesson-with-proof if humor is 2 or more. Run the dedup check on every planned script and use different hook patterns. Then write each script. |
| **"What have I covered?"** | `log.py list "$B" --last 50` (after syncing), grouped by pillar and format, with posted numbers where known. Point out gaps. |
| **A status update** ("filmed the pricing one", "posted it: <link>, 12k views", "drop the copycat script") | `log.py update "$B" --id <id> --status filmed\|posted\|dropped [--posted-url ... --views ... --likes ... --comments ...]` and push the row to the shared log. Then hand over to the brain: posted numbers → `brain.py perf`; for "filmed", ask for the final version or a transcript ("Paste what you actually said, or the auto-captions, and I'll learn from the changes") and ingest it as the `brain` skill describes. |
| **A series episode** | Ask for the subject (link, screenshots or a screen recording) if you don't have it. Format 1 in `formats.md`. |
| **A comment reply** | Ask for the comment text or screenshot. Format 5. |
| **Rewrite / punch up / resize** an existing script | Keep the message. Rebuild the hook and pacing, or cut to the new length at the profile's wpm. Show what changed. |

## Step 3: Frame it (one short card before writing)

| | |
|---|---|
| Core message | One sentence. If it needs "and", it's two videos |
| Format | From `formats.md` |
| Filming style | Only styles in the profile |
| Target length | Within `max_length_seconds`; words = seconds × wpm ÷ 60 |
| Pillar | From the profile |
| Proof | Which proof-bank rows carry it |
| CTA | One, from the profile |
| Hook pattern | The pattern hook 1 will use |
| Log check | The verdict below |

**Dedup check.** Before writing, check the idea against the log:

```bash
python3 ../../shared/scripts/log.py check "$B" --message "<core message>" --keywords "<3-8 keywords>" \
  --hook "<planned first sentence>" --hook-pattern "<pattern>" --format "<format>" --proof "<proof items>"
```

- `DUPLICATE`: stop and show the matching row(s), with their status and numbers. Offer 2–3 fresh angles (a sequel, an update with new numbers, the opposite take, a different format or audience). Write the duplicate only if the user says so, and note "repeat of <id>".
- `OVERLAP`: go ahead, but say in the card how this one differs, and use a different hook pattern.
- Variety warnings: follow them (switch hook pattern, format or lead proof) unless the user wants otherwise.

**Inputs.** If the script depends on something only the user has (a series subject, a comment, a number not in the proof bank, a screenshot), ask for it in one short list and wait. For opinions, lessons and stories built from the profile, don't wait: write it, and list optional improvements under Open questions.

For a single script, show the card and go straight on to writing unless something is missing. For a batch, show the plan and wait for an OK.

## Step 4: Write it

Follow `references/output-template.md` exactly. The rules that matter most:

**Hooks.** Write three hook options, each from a different pattern in the playbook's hook bank. The first sentence states the claim or event outright, is under 20 words, and has a number if receipts weight is 2 or more. Each hook gets a 2–5-word on-screen title. The script uses hook 1, so put the strongest first.

**Spoken words.**
- Size to the target: words = seconds × wpm ÷ 60. Fill the time with substance, not filler.
- Apply each weight at its level, as defined in the playbook: structure (beats), pacing (density), receipts (number rules), register (slang and hedges), humor (self-deprecation and deadpan).
- Use the speaker's own phrases and sign-off from the profile. Nothing from their never-say list. Nothing from any style's "Never reuse" list (the checker bans every `../../styles/*/banned.txt`).
- **Apply the brain:** every Active rule; `[use]` phrases at most once each, where they fit naturally; sentence length within about 20% of their measured median (`stats.json`), with their contraction and filler levels; one or two quirks at most. With fewer than 3 samples, apply the measurements loosely. The brain shapes voice, never facts.
- **Only numbers from the proof bank or the user.** Respect the "OK to say on camera" column (round "ballpark only" figures, leave out "no" figures). Anything missing becomes `[NUMBER: what's needed]`.
- Write for the ear: short sentences, contractions, signposts said out loud ("First of all... Also...").
- End on a line, not a fade.

**Visuals and on-screen text.** Every beat gets direction, using the tags `SHOT:`, `TEXT:`, `OVERLAY:`, `B-ROLL:` and `CUT`. Show every receipt on screen when you can (the dashboard, the document, the screenshot), marked `[ASSET: ...]` if the user needs to capture it.

**Camera notes.** Written for whoever films, which may be the speaker alone:
- **Setup:** start from the filming style's defaults in `filming-styles.md`, then adjust for the profile's gear and crew (with a camera operator, give framing directions to them; when solo, give phone placement instead).
- **By beat:** only the beats where something changes (angle, B-roll, hold, prop).
- **Shot list:** a checklist of every A-roll take, B-roll clip, screenshot and recording the edit needs.
- **Delivery:** the target pace, energy, and where jump cuts are fine.

**Edit notes.** Captions (word-by-word unless production weight is 0), title text and placement, cut rhythm for the format (from the playbook), overlays per beat, and sound.

**Post.** One caption in the playbook's style (a deadpan line or a question, not a summary), with the brand's caption tic if it has one. One CTA. A cover frame suggestion. Hashtags are optional, 0–3.

## Step 5: Check it

The Script ID is `<YYYYMMDD>-<short-slug>`. Save the draft to `$B/drafts/<Script ID>.md`, then run:

```bash
python3 ../../shared/scripts/check_script.py "$B/drafts/<Script ID>.md" --profile "$B/profile.md"
```

The checker also reads the brain's Active `[avoid]` rules (from `$B/brain/rules.md`) as hard bans.

- **FAIL:** fix it and re-run until it passes.
- **WARN:** fix it if it's quick. If you keep it on purpose (e.g. an open placeholder the user must fill), say why in one line.
- Paste the final summary line under `## Check`.

Then do a read-aloud pass yourself. Does the first sentence work with the sound off, through the on-screen title? Is every beat earning its seconds? Would the speaker actually say every line?

## Step 6: Save to the destination

The local draft is always kept. Then, by `destination` in the profile:

- **notion:** create a page under `destination_target` using the connected Notion tool. Title = the working title; body = the draft's markdown. If the target is a database, fetch its schema first and only set properties that exist (e.g. Name, Status = Draft, Format, Date). If no target is set, create a private page and tell the user where it went. Put the page URL at the top of the local draft.
- **google-docs:** create a Google Doc in the `destination_target` folder using the connected Google Docs or Drive tool (load the Google Workspace skill first if one is available). Keep the tables as tables. Put the doc URL at the top of the local draft.
- **local:** nothing more to do.

If the needed connector isn't available, say so plainly ("Notion isn't connected in this session, so the draft is saved locally only"), and don't retry or pretend.

**Log it.** Add the row to the mirror, then push it to the shared log (see `script-log.md`):

```bash
python3 ../../shared/scripts/log.py add "$B" --id "<Script ID>" --title "<title>" --message "<core message>" \
  --keywords "<keywords>" --hook "<hook 1 first sentence>" --hook-pattern "<pattern>" --format "<format>" \
  --pillar "<pillar>" --proof "<proof items>" --doc "<Notion/Docs URL or local path>"
```

If the push fails because the connector is missing, add the flag with `log.py update "$B" --id <id> --add-note unsynced`, and say so in one line. When a later push succeeds, clear it with `--remove-note unsynced`. In a batch, add every script's row before pushing them together.

## Step 7: Hand over and learn

Show the user the full script in chat (it's the deliverable), then the link or path. Underneath, ask one line: "Anything to change: hook, length, tone, a line you wouldn't say?"

When they give feedback:
1. Apply it to this script, re-run the check, and update the draft (and the Notion page or Doc).
2. Record it in the brain: `brain.py signal "$B/brain" --type feedback --text "<what they said>" --script-id <id>`. If it's a clear statement of preference ("never say X", "I always..."), use `--type explicit` and add an Active rule now. Otherwise extract a candidate and apply the promotion rules in `brain-logic.md`.
3. A hook they pick or a draft they approve unchanged is an `approval` signal. Record it, and mark the log row `approved`.
4. If the feedback is about facts (a new number, a changed goal), **propose** the profile change in one line, apply it when they agree, and bump `updated`.

Close with one line inviting the strongest signal: "Once you've filmed it, paste what you actually said (or the auto-captions) and I'll learn from the changes."

Every 10 new log rows, suggest a brain review ("I've written 10 scripts since the last review. Want to see what I've learned about your style?").

Scripts get better because of this loop. Don't skip it.
