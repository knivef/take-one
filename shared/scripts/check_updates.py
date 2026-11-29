#!/usr/bin/env python3
"""Weekly check of the Take One GitHub repo for a newer plugin version or new / updated styles.

Runs from the plugin's SessionStart hook with --hook: at most once every 7 days it fetches the repo
(a shallow clone cached in $TAKE_ONE_HOME/.upstream, using the user's own git credentials) and, if
something is new, prints hook JSON whose additionalContext asks Claude to tell the user and offer
the update. Otherwise it prints nothing. It never installs anything by itself.

Usage:
  check_updates.py --hook        SessionStart mode: quiet, rate-limited, JSON output only when there's news
  check_updates.py [--force]     manual check (always fetches with --force), human-readable report
  check_updates.py --json        manual check, JSON report

Settings (environment variables):
  TAKE_ONE_HOME          data folder (default ~/.take-one)
  TAKE_ONE_REPO          repo URL (default: "repository" in .claude-plugin/plugin.json)
  TAKE_ONE_UPDATE_DAYS   days between checks (default 7)
  TAKE_ONE_UPDATE_CHECK  set to "off" to disable the weekly check

Standard library only. Needs git on PATH.
"""
import json, os, re, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parent.parent.parent)
HOME = Path(os.environ.get("TAKE_ONE_HOME") or Path.home() / ".take-one")
STATE = HOME / ".update-state.json"
CACHE = HOME / ".upstream"
DAYS = float(os.environ.get("TAKE_ONE_UPDATE_DAYS") or 7)
GIT_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "echo", "SSH_ASKPASS": "echo"}


def load_json(p, default):
    try:
        return json.loads(Path(p).read_text())
    except Exception:
        return default


def version_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0")[:3]) or (0,)


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, env=GIT_ENV, capture_output=True, text=True, timeout=30)


def fetch(repo):
    """Shallow clone or refresh the upstream copy. Returns (ok, message)."""
    try:
        if (CACHE / ".git").exists():
            git("remote", "set-url", "origin", repo, cwd=CACHE)
            r = git("fetch", "--depth", "1", "origin", "HEAD", cwd=CACHE)
            if r.returncode == 0:
                r = git("reset", "--hard", "FETCH_HEAD", cwd=CACHE)
        else:
            HOME.mkdir(parents=True, exist_ok=True)
            r = git("clone", "--depth", "1", "--quiet", repo, str(CACHE))
        if r.returncode != 0:
            return False, (r.stderr.strip().splitlines() or ["git failed"])[-1]
        return True, "ok"
    except FileNotFoundError:
        return False, "git is not installed"
    except subprocess.TimeoutExpired:
        return False, "timed out reaching GitHub"


def styles(root):
    return {s["id"]: s for s in load_json(Path(root) / "styles" / "index.json", {}).get("styles", [])}


def changelog_since(installed):
    text = (CACHE / "CHANGELOG.md").read_text() if (CACHE / "CHANGELOG.md").exists() else ""
    out = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head = block.splitlines()[0]
        if version_tuple(head) > version_tuple(installed):
            out.append("## " + block.strip())
    return "\n\n".join(out)


def marketplace_source():
    km = load_json(Path.home() / ".claude" / "plugins" / "known_marketplaces.json", {})
    return (km.get("take-one") or {}).get("source", {})


def update_commands():
    src = marketplace_source()
    cmds = []
    if src.get("source") == "directory":
        cmds.append(f"git -C \"{src.get('path')}\" pull")
    cmds += ["claude plugin marketplace update take-one", "claude plugin update take-one@take-one"]
    return cmds


def compare():
    installed_meta = load_json(ROOT / ".claude-plugin" / "plugin.json", {})
    upstream_meta = load_json(CACHE / ".claude-plugin" / "plugin.json", {})
    iv, uv = installed_meta.get("version", "0"), upstream_meta.get("version", "0")
    mine, theirs = styles(ROOT), styles(CACHE)
    new_styles = [theirs[k] for k in theirs if k not in mine]
    updated_styles = [theirs[k] for k in theirs if k in mine and theirs[k].get("updated") != mine[k].get("updated")]
    sha = git("rev-parse", "--short", "HEAD", cwd=CACHE).stdout.strip() if (CACHE / ".git").exists() else ""
    return {
        "installed_version": iv, "upstream_version": uv, "upstream_commit": sha,
        "newer_version": version_tuple(uv) > version_tuple(iv),
        "new_styles": [{"id": s["id"], "name": s.get("name"), "summary": s.get("summary"), "best_for": s.get("best_for")} for s in new_styles],
        "updated_styles": [{"id": s["id"], "name": s.get("name"), "updated": s.get("updated")} for s in updated_styles],
        "changelog": changelog_since(iv),
        "update_commands": update_commands(),
    }


def has_news(r):
    return r["newer_version"] or r["new_styles"] or r["updated_styles"]


def hook_message(r):
    lines = ["[Take One plugin, weekly update check] The Take One GitHub repo has changes the user hasn't installed."]
    if r["newer_version"]:
        lines.append(f"New version: {r['upstream_version']} (installed: {r['installed_version']}).")
    for s in r["new_styles"]:
        lines.append(f"New style: {s['name']} ({s['id']}): {s['summary']} Best for: {s.get('best_for')}.")
    for s in r["updated_styles"]:
        lines.append(f"Updated style: {s['name']} ({s['id']}), {s['updated']}.")
    if r["changelog"]:
        lines.append("Changelog since the installed version:\n" + r["changelog"][:2500])
    lines.append("To update, run: " + " && ".join(r["update_commands"]) + " ; then restart Claude Code.")
    lines.append("Tell the user about this once, briefly (two or three lines), at a natural moment: at the start if they "
                 "haven't asked for anything yet, otherwise after finishing their current request. Don't interrupt their task. "
                 "Offer to run the update; run it only if they say yes. If a new style fits one of their brands, mention "
                 "they can switch with the take-one setup skill (\"change my style\"). To stop these checks, they can set "
                 "TAKE_ONE_UPDATE_CHECK=off.")
    return "\n".join(lines)


def main():
    hook = "--hook" in sys.argv
    force = "--force" in sys.argv or not hook
    as_json = "--json" in sys.argv
    if hook and os.environ.get("TAKE_ONE_UPDATE_CHECK", "").lower() == "off":
        return
    state = load_json(STATE, {})
    last = state.get("last_check")
    if not force and last and datetime.now() - datetime.fromisoformat(last) < timedelta(days=DAYS):
        return

    repo = os.environ.get("TAKE_ONE_REPO") or load_json(ROOT / ".claude-plugin" / "plugin.json", {}).get("repository")
    if not repo:
        if not hook:
            print("No repository URL in plugin.json and TAKE_ONE_REPO is not set.")
        return
    ok, msg = fetch(repo)
    state.update({"last_check": datetime.now().isoformat(timespec="seconds"), "repo": repo})
    if not ok:
        state["last_result"] = f"error: {msg}"
        HOME.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=1))
        if not hook:
            print(f"Couldn't reach {repo}: {msg}")
        return

    r = compare()
    state["last_result"] = "news" if has_news(r) else "up to date"
    state["upstream_version"], state["upstream_commit"] = r["upstream_version"], r["upstream_commit"]
    STATE.write_text(json.dumps(state, indent=1))

    if hook:
        if has_news(r):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                     "additionalContext": hook_message(r)}}))
        return
    if as_json:
        print(json.dumps(r, indent=1))
        return
    if not has_news(r):
        print(f"Take One is up to date (installed {r['installed_version']}, GitHub {r['upstream_version']} @ {r['upstream_commit']}).")
        return
    print(hook_message(r).split("\nTell the user")[0])


if __name__ == "__main__":
    main()
