#!/usr/bin/env python3
"""Script log for one brand: the local mirror of the Notion / Google Sheets log, and the dedup check.

The log is <brand dir>/log.csv. See shared/references/script-log.md for the rules.

Commands:
  log.py init   <brand_dir>
  log.py check  <brand_dir> --message "..." [--keywords "a,b"] [--hook "..."] [--hook-pattern P] [--format F] [--proof "a,b"] [--json]
  log.py add    <brand_dir> --id ID --title T --message M [--keywords K] [--hook H] [--hook-pattern P] [--format F]
                [--pillar P] [--proof "a,b"] [--doc URL] [--status draft] [--notes N]
  log.py update <brand_dir> --id ID [--status S] [--posted-url U] [--views N] [--likes N] [--comments N] [--doc URL] [--notes N] [--add-note N]
  log.py merge  <brand_dir> <rows.json>      merge user-edited fields from the shared log (list of row objects keyed by column name)
  log.py export <brand_dir> [--id ID] [--unsynced]   print rows as JSON for pushing to Notion / Sheets
  log.py list   <brand_dir> [--last N]
  log.py stats  <brand_dir>                  performance by format and hook pattern (posted rows with numbers)

Standard library only.
"""
import argparse, csv, difflib, json, re, statistics, sys
from datetime import date
from pathlib import Path

COLUMNS = ["Script ID", "Date", "Title", "Format", "Pillar", "Hook pattern", "Hook", "Core message", "Keywords",
           "Proof", "Status", "Doc", "Posted URL", "Views", "Likes", "Comments", "Notes"]
USER_FIELDS = ["Status", "Posted URL", "Views", "Likes", "Comments", "Notes"]
STATUSES = ["draft", "approved", "filmed", "posted", "dropped"]
DUPLICATE, OVERLAP_MIN, HOOK_DUP = 0.55, 0.30, 0.80

STOP = set("""a an and are as at be been but by can could did do does doing don't for from had has have having he her
here hers him his how i i'm if in into is it it's its just me more most my no not of on once only or other our out over
own same she should so some such than that the their them then there these they this those through to too under until
up very was we were what when where which while who why will with would you your yours yourself about after again
against all am any because before being below between both down during each few further off s t also get got really
thing things way make made lot lots one ever even still much many like""".split())


def path(d):
    return Path(d) / "log.csv"


def read(d):
    p = path(d)
    if not p.exists():
        return []
    with open(p, newline="") as f:
        return [{c: r.get(c, "") or "" for c in COLUMNS} for r in csv.DictReader(f)]


def write(d, rows):
    p = path(d)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)


def tokens(s):
    words = re.findall(r"[a-z0-9$%']+", (s or "").lower())
    return {w.strip("'") for w in words if w.strip("'") not in STOP and len(w.strip("'")) > 1}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def seq(a, b):
    return difflib.SequenceMatcher(None, (a or "").lower(), (b or "").lower()).ratio() if a and b else 0.0


def split_list(s):
    return [x.strip().lower() for x in (s or "").split(",") if x.strip()]


def check(d, a):
    rows = [r for r in read(d) if r["Status"] != "dropped"]
    new_topic = tokens(a.message + " " + (a.keywords or ""))
    matches = []
    for r in rows:
        topic = max(jaccard(new_topic, tokens(r["Core message"] + " " + r["Keywords"])),
                    seq(a.message, r["Core message"]))
        hook = seq(a.hook, r["Hook"]) if a.hook else 0.0
        if topic >= OVERLAP_MIN or hook >= HOOK_DUP:
            level = "DUPLICATE" if topic >= DUPLICATE or hook >= HOOK_DUP else "OVERLAP"
            matches.append({"level": level, "id": r["Script ID"], "title": r["Title"], "status": r["Status"],
                            "topic_similarity": round(topic, 2), "hook_similarity": round(hook, 2),
                            "core_message": r["Core message"], "likes": r["Likes"], "views": r["Views"]})
    matches.sort(key=lambda m: (m["level"] != "DUPLICATE", -max(m["topic_similarity"], m["hook_similarity"])))
    verdict = "DUPLICATE" if any(m["level"] == "DUPLICATE" for m in matches) else ("OVERLAP" if matches else "CLEAR")

    recent = sorted(read(d), key=lambda r: (r["Date"], r["Script ID"]))
    recent = [r for r in recent if r["Status"] != "dropped"]
    warnings = []
    last2 = recent[-2:]
    if a.hook_pattern and any(r["Hook pattern"].lower() == a.hook_pattern.lower() for r in last2):
        warnings.append(f"hook pattern '{a.hook_pattern}' was used in one of the last 2 scripts; pick another")
    if a.format and a.format != "series-episode" and len(last2) == 2 and all(r["Format"] == a.format for r in last2):
        warnings.append(f"format '{a.format}' was used for the last 2 scripts; consider another")
    for p in split_list(a.proof):
        uses = sum(1 for r in recent[-5:] if p in split_list(r["Proof"]))
        if uses >= 2:
            warnings.append(f"proof '{p}' was used in {uses} of the last 5 scripts; lead with something else")

    liked = [int(r["Likes"]) for r in rows if r["Status"] == "posted" and str(r["Likes"]).isdigit()]
    median_likes = statistics.median(liked) if liked else None
    return {"verdict": verdict, "matches": matches[:5], "warnings": warnings,
            "posted_median_likes": median_likes, "logged": len(rows)}


def cmd_add(d, a):
    rows = read(d)
    if any(r["Script ID"] == a.id for r in rows):
        sys.exit(f"Script ID {a.id} already exists; use update")
    row = {c: "" for c in COLUMNS}
    row.update({"Script ID": a.id, "Date": a.date or date.today().isoformat(), "Title": a.title,
                "Format": a.format or "", "Pillar": a.pillar or "", "Hook pattern": a.hook_pattern or "",
                "Hook": a.hook or "", "Core message": a.message, "Keywords": a.keywords or "",
                "Proof": a.proof or "", "Status": a.status or "draft", "Doc": a.doc or "", "Notes": a.notes or ""})
    rows.append(row)
    write(d, rows)
    print(json.dumps(row, indent=1))


def cmd_update(d, a):
    rows = read(d)
    hit = next((r for r in rows if r["Script ID"] == a.id), None)
    if not hit:
        sys.exit(f"No row {a.id}")
    if a.status:
        if a.status not in STATUSES:
            sys.exit(f"status must be one of {STATUSES}")
        hit["Status"] = a.status
    for field, val in [("Posted URL", a.posted_url), ("Views", a.views), ("Likes", a.likes),
                       ("Comments", a.comments), ("Doc", a.doc), ("Notes", a.notes)]:
        if val is not None:
            hit[field] = str(val)
    if a.add_note:
        hit["Notes"] = (hit["Notes"] + " · " if hit["Notes"] else "") + a.add_note
    if a.remove_note:
        hit["Notes"] = " · ".join(n for n in hit["Notes"].split(" · ") if n.strip() != a.remove_note)
    write(d, rows)
    print(json.dumps(hit, indent=1))


def cmd_merge(d, file):
    remote = json.loads(Path(file).read_text())
    rows = read(d)
    by_id = {r["Script ID"]: r for r in rows}
    changed, added = 0, 0
    for rr in remote:
        rid = str(rr.get("Script ID", "")).strip()
        if not rid:
            continue
        if rid in by_id:
            for f in USER_FIELDS:
                v = rr.get(f)
                if v not in (None, "") and str(v) != by_id[rid][f]:
                    by_id[rid][f] = str(v)
                    changed += 1
        else:
            row = {c: str(rr.get(c, "") or "") for c in COLUMNS}
            rows.append(row)
            by_id[rid] = row
            added += 1
    write(d, rows)
    print(f"merged: {changed} fields updated, {added} rows added from the shared log")


def cmd_stats(d):
    rows = [r for r in read(d) if r["Status"] == "posted"]
    out = {}
    for key in ["Format", "Hook pattern"]:
        groups = {}
        for r in rows:
            m = r["Views"] if str(r["Views"]).isdigit() else r["Likes"]
            if str(m).isdigit() and r[key]:
                groups.setdefault(r[key], []).append(int(m))
        out[key] = {k: {"n": len(v), "avg": round(statistics.mean(v)), "median": statistics.median(v)}
                    for k, v in sorted(groups.items(), key=lambda kv: -statistics.mean(kv[1]))}
    metric = "views where present, else likes"
    print(json.dumps({"posted": len(rows), "metric": metric, **out}, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ["init", "check", "add", "update", "merge", "export", "list", "stats"]:
        s = sub.add_parser(name)
        s.add_argument("brand_dir")
        if name == "merge":
            s.add_argument("file")
        if name in ("check", "add"):
            s.add_argument("--message", required=True)
            for o in ["--keywords", "--hook", "--hook-pattern", "--format", "--proof"]:
                s.add_argument(o)
        if name == "check":
            s.add_argument("--json", action="store_true")
        if name == "add":
            for o in ["--id", "--title"]:
                s.add_argument(o, required=True)
            for o in ["--pillar", "--doc", "--status", "--notes", "--date"]:
                s.add_argument(o)
        if name == "update":
            s.add_argument("--id", required=True)
            for o in ["--status", "--posted-url", "--views", "--likes", "--comments", "--doc", "--notes",
                      "--add-note", "--remove-note"]:
                s.add_argument(o)
        if name == "export":
            s.add_argument("--id")
            s.add_argument("--unsynced", action="store_true")
        if name == "list":
            s.add_argument("--last", type=int, default=20)
    a = ap.parse_args()
    d = a.brand_dir

    if a.cmd == "init":
        if not path(d).exists():
            write(d, [])
        print(f"log ready: {path(d)} ({len(read(d))} rows)")
    elif a.cmd == "check":
        r = check(d, a)
        if a.json:
            print(json.dumps(r, indent=1))
        else:
            print(f"{r['verdict']} (checked against {r['logged']} scripts)")
            for m in r["matches"]:
                perf = f", {m['likes']} likes" if m["likes"] else ""
                print(f"  {m['level']:<9} {m['id']} [{m['status']}{perf}] topic {m['topic_similarity']}, hook {m['hook_similarity']}: {m['core_message']}")
            for w in r["warnings"]:
                print(f"  WARN {w}")
            if r["posted_median_likes"] is not None:
                print(f"  posted median likes: {r['posted_median_likes']}")
    elif a.cmd == "add":
        cmd_add(d, a)
    elif a.cmd == "update":
        cmd_update(d, a)
    elif a.cmd == "merge":
        cmd_merge(d, a.file)
    elif a.cmd == "export":
        rows = read(d)
        if a.id:
            rows = [r for r in rows if r["Script ID"] == a.id]
        if a.unsynced:
            rows = [r for r in rows if "unsynced" in r["Notes"]]
        print(json.dumps(rows, indent=1))
    elif a.cmd == "list":
        for r in read(d)[-a.last:]:
            print(f"{r['Script ID']:<32} {r['Status']:<9} {r['Format']:<18} {r['Hook pattern']:<14} {r['Title']}")
    elif a.cmd == "stats":
        cmd_stats(d)


if __name__ == "__main__":
    main()
