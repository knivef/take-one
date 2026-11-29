---
name: update
description: Check the Take One GitHub repo for a newer plugin version or new and updated creator styles, show what changed, and update the installed plugin with the user's OK. The plugin also checks automatically once a week at session start. Use this whenever the user asks to check for Take One updates, "is there a new version", "what's new in Take One", "any new styles or creator libraries", "update take-one", to switch a brand to a newly arrived style, or to change or turn off the weekly update check.
---

# Update: keep Take One current

Take One checks its GitHub repo once a week (a SessionStart hook running `../../shared/scripts/check_updates.py --hook`). This skill runs the same check on demand and does the update.

## Check now

```bash
python3 ../../shared/scripts/check_updates.py --json
```

(Paths are relative to this skill's base directory.) It fetches the repo (a shallow copy cached in `$TAKE_ONE_HOME/.upstream`, default `~/.take-one/.upstream`, using the user's own git credentials) and compares it with the installed plugin. It reports a newer version, new styles, updated styles, the changelog since the installed version, and the exact update commands.

- **Up to date:** say so in one line, with the installed version.
- **News:** summarise in a few lines: the version jump, each new style with its one-line summary and who it's best for, and the 2–4 most useful changelog points. Then ask: "Want me to update now?"
- **Couldn't reach GitHub:** give the reason (usually no internet, or git not installed). The repo is public, so no login is needed; `git ls-remote <repo>` should succeed. If `TAKE_ONE_REPO` points at a private fork, the user needs access and working git credentials.

## Update (only with the user's OK)

Run the `update_commands` from the report, in order. Typically:

```bash
claude plugin marketplace update take-one
claude plugin update take-one@take-one
```

If the plugin was installed from a local folder (a developer's copy), the report puts `git -C <folder> pull` first. Then tell the user to **restart Claude Code** so the new version loads.

After updating:
- **New styles:** for each brand in `$TAKE_ONE_HOME/brands/`, say in one line whether a new style might fit better than its current `style` (compare the style's `best_for` with the profile). Switching is the setup skill's "change my style" update. Brand profiles, logs and brains are never touched by an update.
- **A style the brand uses was removed upstream** (rare): keep using the brand's current profile, and suggest switching to the default style.

## Settings

| Want | Do |
|---|---|
| Turn the weekly check off | Set `TAKE_ONE_UPDATE_CHECK=off` in the environment (e.g. the `env` block of `~/.claude/settings.json`; the `update-config` skill can do it) |
| Check more or less often | `TAKE_ONE_UPDATE_DAYS=<days>` |
| Follow a fork or another repo | `TAKE_ONE_REPO=<git URL>` |
| See when it last checked | `cat ~/.take-one/.update-state.json` |
