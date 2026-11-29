# Setup interview

Six rounds. Free-text rounds go out as one numbered list in one message, so the user answers in one go (they can answer briefly, skip, or say "you decide"). Choice rounds use the AskUserQuestion tool. If that tool isn't available, ask the same options as a numbered list and accept answers like "1, 3".

Never invent an answer. If the user skips a question, leave the profile field as `<to fill>` and list it at the end.

---

## Round 1: Brand (free text, 8 questions)

> Let's set up **[brand]**. Answer as briefly as you like, skip anything that doesn't apply, or say "you decide".
>
> 1. **What is it?** The brand or product in one line, and a link if there is one.
> 2. **Who's on camera?** Name, role, and a few lines of backstory.
> 3. **Stage?** Idea, building, launched, making revenue, or scaling?
> 4. **Who's watching?** Describe the viewer: who they are and what they're trying to do.
> 5. **The public goal?** What arc should viewers follow you toward (e.g. "$10k a month by June", "quit my job", "1,000 users")?
> 6. **Pillars?** 3–5 topics you can talk about with real authority.
> 7. **CTA?** What should a viewer do after watching: follow, comment a keyword for a link, download, join a waitlist, book a call?
> 8. **Off limits?** Topics, claims, competitors, numbers you can't share, or rules you must follow (legal, compliance, employer).

## Round 2: Proof and story (free text, 10 questions)

> Build-in-public videos run on receipts. These answers become your proof bank, and scripts will only ever use numbers from here or from you.
>
> 1. **Numbers you're happy to share**, with dates: revenue, users, downloads, followers, days building, prices, costs. Say "ballpark only" for any you'd round.
> 2. **Origin:** why did you start this?
> 3. **Before:** what were you doing before (job, credentials, past projects), with numbers if you have them?
> 4. **Biggest win so far**, with the number.
> 5. **Biggest failure or mistake**, and what it cost.
> 6. **Something you changed your mind about.** ("I used to think X, now I think Y.") This is the strongest hook in the style.
> 7. **Opinions in your space that go against the common advice.** List as many as you like.
> 8. **The next 90 days:** milestones, launches or decisions coming up.
> 9. **What you can show on screen:** dashboards, screenshots, the product, your workspace, places, old photos.
> 10. **A recurring series idea**, a format the audience can take part in (they send something in and you react to or review it). If you don't have one, say so and I'll suggest three.

If they want suggestions for question 10, propose three series that fit the brand, each with a name, a premise, how the audience participates, a fixed opener line and a fixed outro CTA. Don't reuse the reference creator's series (see "Never reuse" in the playbook).

## Round 3: Voice (free text, 3 questions)

> 1. **Your voice in 3 words.**
> 2. **Phrases you actually say**, and a **sign-off** you'd like to own (or "none").
> 3. **Words or phrases you'd never say.**

## Round 4: Filming (AskUserQuestion)

Call AskUserQuestion with these four questions:

1. **"Which filming styles can you do? (1 of 2)"**, header `Styles 1`, multiSelect true:
   - `Talking head at desk`: seated, phone at eye level, home or office background
   - `Walk-and-talk`: handheld selfie while walking, earbuds or clip mic
   - `Voiceover over B-roll`: record audio separately, lay it over footage
   - `Green screen / screen`: you cut out over screenshots or screen recordings
2. **"Which filming styles can you do? (2 of 2)"**, header `Styles 2`, multiSelect true:
   - `Text-overlay gag`: one shot plus a block of on-screen text, little or no speech
   - `Caught in the moment`: film real events as they happen, narrate over
   - `Comment reply`: answer a comment with its screenshot pinned on screen
   - `Skit / characters`: several quick shots playing different characters
3. **"Who films, and who edits?"**, header `Crew`, single select:
   - `Solo: I film and edit`
   - `I film, someone edits`
   - `Camera operator + editor`
   - `Camera operator, I edit`
4. **"Longest video you want to make?"**, header `Max length`, single select:
   - `30 seconds`
   - `60 seconds`
   - `90 seconds (Recommended)`: room for opinions and stories
   - `3 minutes`: needed for series walkthroughs

Map styles to keys: desk, walk, voiceover, greenscreen, gag, documentary, reply, skit.

Then ask in one line: "What gear do you have? (phone only / tripod / mic / lights)".

## Round 5: Reference style and how closely to follow it (AskUserQuestion)

**Which style.** Read `../../../styles/index.json`. If it lists one style, say which it is in one line and use it. If it lists several, call AskUserQuestion with one question, **"Which reference style should your scripts follow?"** (header `Style`), with one option per style (label = name, description = summary and best fit, the `default` one first and marked "(Recommended)" unless another fits the brand clearly better; at most 4 options, so if there are more, show the 4 that fit the brand best). Save the id as `style`.

**How closely.** First explain in two lines: the style comes from a study of one creator's videos (see the style's `source`); the weights set how much of each part to borrow, from 3 (strong) to 0 (off); the creator's identity is never borrowed.

Call AskUserQuestion with one question:

**"How closely should scripts follow the reference build-in-public style?"**, header `Style mix`:
- `Structure, not voice (Recommended)`: structure 3, pacing 2, receipts 3, register 1, humor 1, production 2. Borrow the hooks, templates and proof habit; keep your own way of talking.
- `Balanced`: everything at 2.
- `Close to the reference`: everything at 3: fast, slangy, dry humor, fully lo-fi.
- `Custom`: set each dimension.

If they pick `Custom`, ask two more AskUserQuestion calls (max 4 questions each). Each dimension gets four options: `Strong (3)`, `Medium (2)`, `Light (1)`, `Off (0)`. Each question names the dimension and gives a one-line summary; the option descriptions say what that level does (take them from the playbook tables):
- Call A: **Structure** (hook patterns and beat templates), **Pacing** (speaking speed and density), **Receipts** (numbers and proof), **Register** (casual slang and hedges).
- Call B: **Humor** (self-deprecation, deadpan, gags), **Production** (lo-fi look, captions, cut rhythm).

Users can also type a one-line answer through "Other" (e.g. "3, 2, 3, 1, 1, 2" or "like the recommended but humor 2"). Parse it and confirm back in one line.

Set `wpm` from pacing: 3 → 230, 2 → 200, 1 → 165, 0 → ask "Roughly how fast do you talk: slow, normal or fast?" (slow 140, normal 160, fast 190). Tell them they can change it later if scripts run long or short.

## Round 6: Where drafts and the script log go (AskUserQuestion)

Call AskUserQuestion with two questions:

1. **"Where should script drafts be saved?"**, header `Drafts`, single select:
   - `Notion`: a page per script under a page or database you choose
   - `Google Docs`: a doc per script in a Drive folder you choose
   - `Local files only`: Markdown files on this computer
2. **"Where should the script log live? It lists every script so none gets repeated, and you track status and results in it."**, header `Script log`, single select:
   - `Notion database`: a "Script log" database with status, links and numbers
   - `Google Sheets`: a "<Brand> script log" sheet
   - `Local file only`: a CSV on this computer

Every draft and every log row is also kept locally, whatever they choose.

- **Notion (drafts):** ask for the parent page or database URL. If they have none, offer to create a "Video scripts" page (as a private draft if the Notion tool supports it).
- **Google Docs (drafts):** ask for a Drive folder URL (or "My Drive root").
- **Notion database (log):** create the "Script log" database with the columns in `../../../shared/references/script-log.md` under the drafts page (or a page they name). Save its URL as `log_target`.
- **Google Sheets (log):** create the "<Brand> script log" spreadsheet with a `Log` tab and the header row from `script-log.md`, in the drafts folder if there is one. Save its URL as `log_target`.
- For each choice, check that the connector (Notion, Google Docs, Google Sheets or Drive) is connected in this session. If one isn't, say so, explain it needs connecting in the claude.ai connector settings, set that destination to `local` for now, and note in the summary that it can be switched later with "change where drafts go" or "move my script log to Sheets".

## Round 7: Seed the brain (optional, free text)

> Last one, and it's optional, but it makes the first scripts sound much more like you. Paste or attach any of these:
> - 1–5 scripts or captions you've written before
> - transcripts or recordings of videos you've already posted (auto-captions are fine)
> - links to your best videos
>
> Or say "skip" and the brain will learn as we go.

For each item, follow the brain skill's ingest steps (`../../brain/SKILL.md`): save it as a sample, run the summary, and add candidate rules. Recordings and links need a transcript; if there's no local transcriber, ask for the auto-captions instead.
