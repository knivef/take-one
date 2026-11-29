---
name: brain
description: The per-brand "brain" that learns how the speaker actually talks (their phrases, quirks, sentence rhythm, pace, what they cut from drafts, what performs for them) and feeds it into every future video script. Use this whenever the user shares something to learn from (a past script, captions, a transcript or recording of a video they filmed, the final version they actually said, posted numbers), states a quirk or preference ("I always...", "I never say..."), asks what has been learned about their style or voice, wants a brain review, wants the brain to forget something, or wants to reset or export it, even if they don't say "brain".
---

# Brain: learning the speaker's own style

The brain makes scripts sound more like this person over time. It records evidence (signals, samples, edits, performance), measures their style, and keeps a short list of learned rules that the `script` skill applies. The full logic is in `../../shared/references/brain-logic.md`; read it once per session before changing any rule.

## Where things live

- Brain: `$TAKE_ONE_HOME/brands/<slug>/brain/` (`TAKE_ONE_HOME` defaults to `~/.take-one`): `signals.jsonl`, `samples/`, `stats.json`, `rules.md`, `voice.md`.
- Script log: `$TAKE_ONE_HOME/brands/<slug>/log.csv`.
- Scripts (paths relative to this skill's base directory): `../../shared/scripts/brain.py`, `../../shared/scripts/log.py`.

Pick the brand as the script skill does (named, only one, or ask). If the brand has no `brain/` folder yet (profiles made before the brain existed), run `brain.py init` first.

```bash
H="${TAKE_ONE_HOME:-$HOME/.take-one}"; B="$H/brands/<slug>"
python3 ../../shared/scripts/brain.py init "$B/brain"
```

## What the user wants

| Request | Do this |
|---|---|
| **A quirk or preference** ("I always open stories with 'So'", "never say 'crush it'") | `brain.py signal --type explicit --text "..."`, then add an **Active** rule to `rules.md` (explicit rules skip the candidate stage). Confirm in one line. |
| **Past writing or captions** (pasted or as files) | Save each piece to a temp file and run `brain.py ingest --kind sample --file <f> --source "<where it came from>"`. Then run `summary` and extract candidates (below). |
| **The final version they filmed** of a plugin script | `brain.py ingest --kind final --file <final> --draft <the plugin draft in drafts/> --script-id <id>`. The edit diff is the strongest signal: extract candidates from what they removed, added and replaced. Mark the log row `filmed` (`log.py update --status filmed`). |
| **A video they filmed** (file or link) | Get a transcript. If a local transcriber is available (e.g. `mlx_whisper` or `whisper`), use it and save the JSON with segments; otherwise ask for the platform's auto-captions or their editor's caption export. Then `ingest --kind transcript` (a JSON transcript gives the duration and so the real wpm). If it was a plugin script, also pass `--draft`. |
| **Posted numbers** ("the pricing one got 40k views") | Update the log (`log.py update --status posted --views ... --likes ...`), push it to the shared log (see `../../shared/references/script-log.md`), then `brain.py perf --log "$B/log.csv"` and add any `prefer` candidates it reports. |
| **"What have you learned about me?"** / a brain review | Run a review (below). |
| **Forget something** | Move the rule to **Retired** with the reason "user asked" and log a `feedback` signal. |
| **Reset** | Ask first. Then move `brain/` to `brain-archive-<date>/` and run `init`. Never delete. |

## Extracting candidates (after every ingest)

```bash
python3 ../../shared/scripts/brain.py summary "$B/brain" --profile "$B/profile.md"
```

Read the output and apply section 2 of `brain-logic.md`:
- `recurring_phrases` that sound like *them* (not topic words) → `[use]` candidates.
- `edits.removed_2plus` and `replacements` → `[avoid]` or `[do]` candidates (e.g. "incredibly -> crazy" twice → `[avoid] "incredibly"` and `[use] "crazy"`).
- `avg_length_change` well below 0 → `[do] Shorter scripts: they cut ~N% before filming`.
- `measures` that clearly differ from the profile's weights (e.g. contractions far below what register 3 implies) → a `[do]` candidate.
- `suggest_wpm` → propose the profile change to the user.
- Then apply the promotion rules (section 3): add evidence to matching rules, promote, demote or retire.

Write the changes to `rules.md` straight away. Tell the user in two to four lines what changed ("Learned: you cut 'basically' every time, so it's now on the avoid list. Watching: you might prefer shorter hooks (2 of 3).").

## Brain review

1. Run `summary`. Read `rules.md`, `stats.json`, and the 3 most recent samples.
2. Rewrite `voice.md` from scratch (keep the headings) with today's date as "Last review". Base every line on evidence.
3. Show the user:
   - **The voice portrait** in 5–8 bullets.
   - **Changes** since the last review: promotions, demotions and retirements.
   - **Near-promotions** as yes/no questions ("You've cut 'basically' twice. Want me to stop using it?"). A yes becomes `explicit` → Active.
4. Log the review as a `feedback` signal with the answers.

## Rules of the brain

- The brain shapes **voice**, never facts. It doesn't store or invent numbers; those live in the profile's proof bank.
- Explicit rules are only retired by the user.
- Keep Active rules to 25 or fewer (merge and retire, as `brain-logic.md` says).
- Everything stays on the user's machine.
