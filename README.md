# Take One

**Film it today, first take.** A Claude Code plugin for writing short-form video scripts (Instagram Reels, TikTok, YouTube Shorts) in a build-in-public, talking-head style, for any brand.

The style comes from a study of 58 reels by a build-in-public indie founder: every reel was transcribed, cut-detected, contact-sheeted and checked against its likes and comments. The plugin keeps the craft (hooks, structures, pacing, receipts, visual system, captions) and leaves out the creator's identity.

| Skill | What it does |
|---|---|
| `/take-one:setup` | One-time interview per brand: brand, speaker, proof points and story, filming styles, how closely to follow the reference style (six weights), where drafts go and where the script log lives. Saves a brand profile, creates the log and seeds the brain. Re-run it to update any part. |
| `/take-one:script` | Checks the idea against the script log, then writes it from the profile and the brain: three hook options, a two-column script (spoken words / visuals and on-screen text) with timings, camera notes, edit notes, caption and CTA. Checks the script, saves it locally and to Notion or Google Docs, logs it, and learns from your feedback. Also does ideas, weekly batches, series episodes, comment replies, rewrites and status updates. |
| `/take-one:update` | Checks GitHub for a newer version or new creator styles, shows what's new, and updates with your OK. Runs by itself once a week. |
| `/take-one:brain` | Learns how you actually talk: from your past scripts and captions, transcripts of videos you filmed, what you change before filming, your feedback, and what performs. Reviews what it has learned and forgets on request. |

You don't have to call the skills by name. "Set up my video scripts", "write a reel about our first $1k month" or "give me 10 video ideas" all work.

## How a script looks

| # | Beat | Time | Spoken words | Visuals and on-screen text |
|---|---|---|---|---|
| 1 | Hook | 0–4 s | I used to ship a feature every week. At $4,200 a month, I stopped. | SHOT: desk, chest-up · TEXT: "Stop shipping features" (stays) |
| 2 | Reversal | 4–12 s | For the first year, every time growth slowed I'd build something new... | OVERLAY: changelog screenshot |

After the table come the **camera notes** (setup, per-beat notes, a shot-list checklist, delivery), the **edit notes** (captions, title, cut rhythm, overlays, sound), the **post** (caption, CTA, cover frame) and any **open questions** (numbers or assets only you can supply).

## The voice weights

Set during setup; each runs from 0 (off) to 3 (strong):

| Weight | Controls |
|---|---|
| Structure | Hook patterns and beat-by-beat templates |
| Pacing | Speaking speed and word density (sets the words-per-minute used for timing) |
| Receipts | How many concrete numbers and proofs each script needs |
| Register | Casual slang, hedges, repetition |
| Humor | Self-deprecation, deadpan captions, gags and skits |
| Production | Lo-fi look, word-by-word captions, cut rhythm |

The recommended mix is "structure, not voice": structure 3, pacing 2, receipts 3, register 1, humor 1, production 2.

## The script log (no repeats)

Every script gets a row in a **Notion database or Google Sheet** (your choice at setup), mirrored locally as `log.csv`. Before writing, the idea is compared with every logged script on topic and hook:

| Verdict | Meaning |
|---|---|
| DUPLICATE | Too close to an existing script: you're offered a sequel, an update, the opposite take or another format instead |
| OVERLAP | Related: it goes ahead, with the difference made explicit and a different hook |
| CLEAR | New |

It also warns when the hook pattern, format or lead proof repeats recent scripts. You track status (draft → approved → filmed → posted, or dropped), the posted link and the numbers in the shared log, and they sync back. Details: `shared/references/script-log.md`.

## The brain (your personality)

A per-brand folder on your machine that learns your style. It runs in three stages:

1. **It collects evidence** from:
   - what you tell it ("I never say 'hustle'")
   - your feedback
   - what you change between the draft and what you actually say on camera, which is the strongest signal
   - your past writing and video transcripts
   - posted performance
2. **It turns evidence into rules.** Each piece becomes a candidate rule, and a candidate becomes an Active rule once the evidence repeats:
   - Something you state yourself is Active at once.
   - An edit pattern needs 2 pieces of evidence; other patterns need 3, from at least 2 different scripts.
   - Performance rules need 5+ posted videos.
   - A rule that gets contradicted is demoted.
3. **It measures how you talk:** sentence length, contractions, fillers, openers, recurring phrases and your real speaking pace.

Every script applies the Active rules and the measurements. Hard bans are enforced by the checker. Ask "what have you learned about me?" for a review. Details: `shared/references/brain-logic.md`.

## Styles

Each reference style is distilled from a study of one creator's videos and lives in `styles/<id>/` (playbook plus banned phrases), listed in `styles/index.json`. A brand picks one at setup; say "change my style" to switch. Today there's one style, `bip-founder` (build-in-public founder); more arrive through updates. How to add one: `styles/README.md`.

## Updates

Once a week, at the start of a Claude Code session, Take One fetches this repo and compares it with your installed copy. If there's a newer version or a new or updated style, Claude tells you once and offers to update; nothing installs without your OK. Ask "check for Take One updates" any time. Turn it off with `TAKE_ONE_UPDATE_CHECK=off`, or change the interval with `TAKE_ONE_UPDATE_DAYS`.

## Where things are saved

- Per brand, in `~/.take-one/brands/<brand>/` (set `TAKE_ONE_HOME` to move it):
  - `profile.md`
  - `drafts/`
  - `log.csv`
  - `brain/` (`rules.md`, `voice.md`, `stats.json`, `signals.jsonl`, `samples/`)
- Drafts are always saved there as Markdown. They can also go to Notion or Google Docs if that connector is available in your Claude session.

## Layout

```
.claude-plugin/          plugin.json, marketplace.json
skills/setup/            SKILL.md, references/questions.md
skills/script/           SKILL.md, references/formats.md, references/output-template.md
skills/brain/            SKILL.md
skills/update/           SKILL.md
hooks/                   hooks.json (weekly update check at session start)
styles/                  index.json, README.md, <style>/playbook.md + banned.txt (one folder per reference style)
shared/references/       filming-styles.md, script-log.md, brain-logic.md
shared/assets/           profile-template.md, brain/rules.md, brain/voice.md
shared/scripts/          check_script.py (length, hook, receipts, banned phrases, placeholders, style, caption)
                         log.py (script log: dedup check, add, update, merge, export, stats)
                         brain.py (signals, ingest samples and edits, measurements, performance, summary)
                         check_updates.py (weekly GitHub check for new versions and styles)
```

## Install

From GitHub (the repo is private, so you need access and working git credentials):

```bash
claude plugin marketplace add knivef/take-one
claude plugin install take-one@take-one
```

From a local clone (for development):

```bash
claude plugin marketplace add /path/to/take-one
claude plugin install take-one@take-one
```

Then start a new session and say "set up my video scripts".
