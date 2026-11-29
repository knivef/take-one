# The brain: learning the speaker's own style

The profile says who the brand is. The playbook says what a good build-in-public video looks like. **The brain learns how this particular person actually talks and what works for them**, so scripts sound more like them over time instead of like a template.

The brain lives on the user's machine, one per brand: `$TAKE_ONE_HOME/brands/<slug>/brain/`. Nothing in it leaves the machine unless the user asks.

---

## Files

| File | Written by | What it holds |
|---|---|---|
| `signals.jsonl` | `brain.py` | Append-only record of every observation, one JSON object per line. The raw evidence; never edited. |
| `samples/` | `brain.py` | The speaker's own words as text: past scripts they wrote, final versions of plugin drafts, transcripts of videos they filmed. |
| `stats.json` | `brain.py` | Measured style numbers, recomputed from all samples (see Measurements). |
| `rules.md` | the skills | The learned rules, in three tiers: **Active** (applied to every script), **Candidates** (seen, not yet trusted), **Retired**. |
| `voice.md` | the skills | A readable portrait of how the speaker talks: rhythm, pet phrases, quirks, humor, topics they light up on. Rewritten at each brain review. |

Templates: `../assets/brain/rules.md`, `../assets/brain/voice.md`.

---

## 1. Signals: what the brain learns from

| Type | Where it comes from | Example | Strength |
|---|---|---|---|
| `explicit` | The user states a preference or quirk | "I never say 'hustle'", "I always start stories with 'So'" | Strong: becomes an Active rule at once |
| `feedback` | A reaction to a draft | "too formal", "hook 2 is more me", "cut this line" | Medium |
| `edit` | The user's final version vs the plugin draft (what they changed before filming) | they replaced "incredibly" with "crazy" and cut every sentence over 15 words | Medium. The most honest signal, since it's what they actually did |
| `sample` | Text the user wrote or said without the plugin: old scripts, captions, transcripts of their videos | their 3 best videos' transcripts | Medium. Builds the measurements and pet phrases |
| `approval` | The user keeps a draft unchanged, or picks a hook | "perfect, filming this" | Weak (one approval says little; many say a lot) |
| `performance` | Posted numbers from the script log | the contrarian takes average 3x the build logs | Medium, once there are 5+ posted scripts |

Every signal is recorded with `brain.py signal` or produced by `brain.py ingest` / `brain.py perf`, so the evidence trail is always complete.

---

## 2. Extraction: from signal to candidate rule

After recording a signal, turn it into zero or more **candidate rules**. A rule is one line in this exact shape:

```
- [type] statement · source · evidence N · first YYYY-MM-DD · last YYYY-MM-DD
```

Rule types:

| Type | Meaning | Example |
|---|---|---|
| `avoid` | A word or phrase never to use (quote it) | `- [avoid] "game-changer" · explicit · evidence 1 · ...` |
| `use` | A phrase they say naturally; use it about once a script, never forced (quote it) | `- [use] "here's the thing" · sample · evidence 3 · ...` |
| `do` | A writing habit to follow | `- [do] Keep sentences under 12 words · edit · evidence 4 · ...` |
| `dont` | A habit to avoid | `- [dont] End with a question back to the viewer · feedback · evidence 2 · ...` |
| `prefer` | A choice that works better for them (format, hook pattern, length, topic) | `- [prefer] Story hooks over position hooks · performance · evidence 6 · ...` |
| `quirk` | A personality trait to show, not a rule to enforce | `- [quirk] Compares everything to cooking · sample · evidence 3 · ...` |

Rules for extraction:
- **Generalise one step, not more.** If they cut "incredibly", the candidate is `[avoid] "incredibly"`, not "avoid all intensifiers", unless the edit diff shows several intensifiers cut.
- **Merge, don't duplicate.** If the candidate matches an existing rule (same meaning), add evidence to that rule (+1, update `last`) instead of adding a line.
- **Look for contradictions.** If a signal goes against an Active or Candidate rule (they used a phrase they supposedly avoid, or kept a long sentence), record it as `contradicts <rule>` in the signal and apply the demotion rules.
- Use `brain.py summary` for the mechanical part (repeated phrases across samples, phrases repeatedly added or removed in edits, measurement drift). The judgment (what a pattern *means*) is yours.

---

## 3. Promotion and demotion

| Event | Result |
|---|---|
| `explicit` signal | Straight to **Active**. Evidence 1 is enough, because they said it. |
| Candidate reaches **evidence 3 from at least 2 different scripts or samples** | Promote to **Active**. |
| `edit` signals only need **evidence 2** | Promote to **Active** (edits are strong). |
| `performance` rules need **5+ posted scripts behind the comparison** and a clear gap (≥ 1.5x the brand median) | Promote to **Active** as a `prefer`. |
| An Active rule is **contradicted twice** by edits or samples (not by one-off feedback) | Demote to **Candidate**, evidence reset to 1, with a note. |
| The user says a rule is wrong ("I don't mind 'hustle' actually") | Move it to **Retired** with the date and reason. |
| A Candidate gets **no new evidence across 20 scripts** | Move it to **Retired** ("faded"). |
| **More than 25 Active rules** | Merge similar rules, and retire the weakest (lowest evidence, oldest `last`). |

`explicit` rules are never auto-demoted; only the user retires them.

Every promotion, demotion or retirement is written into `rules.md` at once, and listed in the next hand-over ("Learned: you prefer story hooks (6 posted videos), so I'll lead with those").

---

## 4. Measurements (`stats.json`)

`brain.py` measures every sample and keeps both per-sample values and the aggregate. Final versions and transcripts count; plugin drafts the user didn't touch don't (they'd measure the plugin, not the person).

| Measure | Used for |
|---|---|
| Words per sentence (mean, median, 90th percentile) | Sentence length in new scripts |
| Contractions per 100 words | How casual to write |
| Questions and exclamations per 100 sentences | Rhetorical style |
| "I" and "you" per 100 words | Story-led vs advice-led |
| Fillers and hedges per 100 words ("so", "honestly", "basically", "like", "actually", "kind of", "I think") | How much natural hedging to keep in |
| Numbers per 100 words | The receipts habit |
| Recurring 2–4-word phrases across 2+ samples | Candidate `use` rules |
| Opening words of samples | Their natural way in ("So...", "Okay so...", "Here's...") |
| Measured wpm (when a transcript has a duration) | The real pace; suggest updating the profile's `wpm` after 3 measurements that differ from it by over 10% |

---

## 5. Applying the brain when writing

Order of precedence, highest first:
1. What the user says **in this request**.
2. **Active** `avoid` rules and the profile's never-say list. These are hard bans, and the checker fails on them.
3. Other **Active** rules (`do`, `dont`, `use`, `prefer`).
4. **Measurements**: match their sentence length (within about 20% of their median), contraction rate and filler level.
5. **Quirks**: show one where it fits naturally, at most one or two per script. A quirk forced into every script becomes a parody.
6. The profile's **weights**, then the **playbook**.

**Candidates** are not applied. They are only watched.

Two guardrails:
- **The brain shapes voice, not facts.** It never adds a number, a story or a claim that isn't in the profile or the request.
- **Don't overfit.** With fewer than 3 samples, apply measurements loosely; the playbook still leads.

---

## 6. Review

A brain review rewrites `voice.md` from scratch using `rules.md`, `stats.json` and the samples, then shows the user:
- What's **new** since the last review: promotions, demotions and retirements.
- The voice portrait in 5–8 bullets.
- Any **candidates close to promotion** ("You've cut 'basically' twice. Should I stop using it?"). A yes makes it `explicit`.

Suggest a review after every 10 new scripts, or when the user asks ("what have you learned about me?").

---

## 7. Reset and export

- **Forget one thing:** retire the rule with reason "user asked".
- **Reset:** move the whole `brain/` folder to `brain-archive-<date>/` and start fresh (never delete without asking).
- **Export:** the user can copy the `brain/` folder to another machine; it's all plain files.
