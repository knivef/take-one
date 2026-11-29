# Script document template

Every script uses this layout, in this order. Keep the section headings exactly as written: the check script looks for them. Markdown tables must stay one row per line; separate items inside a cell with ` · ` (not line breaks), so the table survives Notion and Google Docs.

```markdown
# <Working title>

**Brand:** <brand> · **Format:** <format> · **Style:** <filming style(s)> · **Target:** <N> s (~<words> words at <wpm> wpm) · **Pillar:** <pillar> · **Date:** <YYYY-MM-DD>

## Hook options
1. **<pattern>:** "<first sentence>" · on-screen title: "<2–5 words>"
2. **<pattern>:** "<first sentence>" · on-screen title: "<2–5 words>"
3. **<pattern>:** "<first sentence>" · on-screen title: "<2–5 words>"

The script below uses hook 1.

## Script

| # | Beat | Time | Spoken words | Visuals and on-screen text |
|---|---|---|---|---|
| 1 | Hook | 0–3 s | <exactly what is said> | SHOT: <framing> · TEXT: "<title>" (stays) |
| 2 | <beat> | 3–12 s | <...> | SHOT: <...> · OVERLAY: <screenshot of X> |
| ... | | | | |

## Camera notes
**Setup:** <location, framing, lens, light, audio, wardrobe and props, in 3–6 short items>

**By beat:**
- **Beat 2:** <what the person filming does differently here: angle change, B-roll to grab, hold time>
- ...

**Shot list (capture before editing):**
- [ ] <A-roll take(s)>
- [ ] <B-roll clip, 3–5 s, angle>
- [ ] <screenshot or screen recording of X>

**Delivery:** <pace at ~N wpm, energy, where a jump cut is fine, what to re-take if fluffed>

## Edit notes
- **Captions:** <style>
- **Title:** <text, position, how long it stays>
- **Cuts:** <rhythm, e.g. "one take, jump cuts only" or "cut on every screen change, ~every 4 s">
- **Overlays:** <which image or screenshot appears on which beat>
- **Sound:** <none / low bed / SFX on beat N>

## Post
- **Caption:** <one deadpan line or question>
- **CTA:** <the one CTA, matching the profile>
- **Cover frame:** <which moment and title to use for the thumbnail>
- **Hashtags:** <0–3, optional>

## Open questions
- <any `[NUMBER: ...]` or `[ASSET: ...]` placeholder that needs the user, or "None">

## Check
<paste the one-line result from check_script.py>
```

## Cell conventions (Visuals and on-screen text)

| Tag | Use |
|---|---|
| `SHOT:` | The framing or setting (A-roll) |
| `TEXT:` | On-screen text that isn't the running captions (titles, labels, the gag block) |
| `OVERLAY:` | An image, screenshot or green-screen background shown over or behind the speaker |
| `B-ROLL:` | Cutaway footage instead of the speaker |
| `CUT` | A hard cut at the start of this beat (series and skits) |

Running word-by-word captions are assumed on every beat, so don't repeat them per row. Mention them once in Edit notes.

## Spoken words rules
- Write exactly what is said, for the ear: contractions, short sentences, no stage directions in this column.
- Stage directions go in the visuals column or the camera notes.
- Placeholders: `[NUMBER: what's needed]` for a missing figure, `[ASSET: what's needed]` for a missing screenshot or clip. Never fill them in with a guess.
- Time ranges come from word counts at the profile's wpm (words ÷ wpm × 60), rounded to whole seconds.
