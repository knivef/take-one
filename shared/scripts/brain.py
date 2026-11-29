#!/usr/bin/env python3
"""The brain: per-brand store of the speaker's own style. Mechanical half of shared/references/brain-logic.md.

This script records evidence and measures; the skills make the judgment calls (which rules to add, promote, retire).

Commands:
  brain.py init    <brain_dir>
  brain.py signal  <brain_dir> --type explicit|feedback|approval|edit|sample|performance --text "..." [--script-id ID] [--contradicts "rule"]
  brain.py ingest  <brain_dir> --kind sample|final|transcript --file F [--draft D] [--script-id ID] [--seconds N] [--source "..."]
        sample      text the speaker wrote or said without the plugin (old scripts, captions)
        final       the version they actually filmed of a plugin draft; pass --draft to learn from the edits
        transcript  a transcript of their filmed video (.txt, or Whisper-style .json with segments, which gives the duration)
  brain.py perf    <brain_dir> --log <brand_dir>/log.csv
  brain.py summary <brain_dir> [--profile <profile.md>]

Standard library only.
"""
import argparse, collections, json, re, shutil, statistics, sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "assets" / "brain"

FILLERS = ["so", "honestly", "basically", "like", "actually", "literally", "kind of", "sort of", "you know",
           "i think", "i mean", "right", "just", "really", "pretty"]
STOP = set("""a an and are as at be been but by can could did do does for from had has have he her his how i if in into
is it its me my no not of on or our she so than that the their them then there these they this to too up was we were what
when which who will with would you your just also very really""".split())


def now():
    return datetime.now().isoformat(timespec="seconds")


def spoken_text(text):
    """If text is a plugin script (markdown table with a 'Spoken' column), return only the spoken words."""
    lines = [l for l in text.splitlines() if l.strip().startswith("|")]
    if lines:
        header = [h.strip().lower() for h in lines[0].strip().strip("|").split("|")]
        si = next((i for i, h in enumerate(header) if "spoken" in h), None)
        if si is not None:
            cells = []
            for l in lines[2:]:
                parts = [c.strip() for c in l.strip().strip("|").split("|")]
                if si < len(parts) and not re.match(r"^:?-+:?$", parts[si]):
                    cells.append(parts[si])
            return " ".join(cells)
    text = re.sub(r"^---.*?---", "", text, flags=re.S)
    text = re.sub(r"[#*_>`|\[\]]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_text(file):
    p = Path(file)
    raw = p.read_text()
    if p.suffix == ".json":
        d = json.loads(raw)
        segs = d.get("segments", [])
        text = " ".join(s.get("text", "").strip() for s in segs)
        dur = (segs[-1]["end"] - segs[0]["start"]) if segs else None
        return text, dur
    return spoken_text(raw), None


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if re.search(r"[A-Za-z]", s)]


def wordlist(text):
    return re.findall(r"[A-Za-z0-9$%']+", text)


def measure(text, seconds=None):
    w = wordlist(text)
    n = len(w) or 1
    sents = sentences(text) or [text]
    lens = [len(wordlist(s)) for s in sents if wordlist(s)]
    low = " " + " ".join(x.lower() for x in w) + " "
    m = {
        "words": len(w),
        "sentences": len(lens),
        "words_per_sentence_mean": round(statistics.mean(lens), 1) if lens else 0,
        "words_per_sentence_median": statistics.median(lens) if lens else 0,
        "words_per_sentence_p90": sorted(lens)[int(len(lens) * 0.9) - 1] if len(lens) >= 2 else (lens[0] if lens else 0),
        "contractions_per_100w": round(sum(1 for x in w if "'" in x) / n * 100, 1),
        "questions_per_100s": round(sum(1 for s in sents if s.strip().endswith("?")) / max(1, len(sents)) * 100, 1),
        "exclamations_per_100s": round(sum(1 for s in sents if s.strip().endswith("!")) / max(1, len(sents)) * 100, 1),
        "i_per_100w": round(sum(1 for x in w if x.lower() in ("i", "i'm", "i've", "i'd", "i'll", "my", "me")) / n * 100, 1),
        "you_per_100w": round(sum(1 for x in w if x.lower() in ("you", "you're", "your", "you've", "you'll")) / n * 100, 1),
        "numbers_per_100w": round(sum(1 for x in w if re.search(r"\d", x)) / n * 100, 1),
        "fillers_per_100w": {f: round(low.count(f" {f} ") / n * 100, 2) for f in FILLERS if low.count(f" {f} ")},
        "opener": " ".join(w[:3]),
    }
    if seconds:
        m["seconds"] = seconds
        m["wpm"] = round(len(w) / seconds * 60)
    return m


def ngrams(text, lo=2, hi=4):
    w = [x.lower() for x in wordlist(text)]
    out = set()
    for k in range(lo, hi + 1):
        for i in range(len(w) - k + 1):
            g = w[i:i + k]
            if all(t in STOP for t in g) or any(re.search(r"\d", t) for t in g):
                continue
            out.add(" ".join(g))
    return out


def edit_diff(draft, final):
    import difflib
    a, b = [x.lower() for x in wordlist(draft)], [x.lower() for x in wordlist(final)]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    removed, added, replaced = [], [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "delete":
            removed.append(" ".join(a[i1:i2]))
        elif op == "insert":
            added.append(" ".join(b[j1:j2]))
        elif op == "replace":
            replaced.append([" ".join(a[i1:i2]), " ".join(b[j1:j2])])
    short = lambda xs: [x for x in xs if len(x.split()) <= 8]
    return {
        "similarity": round(sm.ratio(), 2),
        "removed": short(removed), "added": short(added),
        "replaced": [r for r in replaced if len(r[0].split()) <= 8 and len(r[1].split()) <= 8],
        "long_removed": sum(1 for x in removed if len(x.split()) > 8),
        "long_added": sum(1 for x in added if len(x.split()) > 8),
        "words_before": len(a), "words_after": len(b),
        "sentence_len_before": measure(draft)["words_per_sentence_mean"],
        "sentence_len_after": measure(final)["words_per_sentence_mean"],
    }


def append_signal(d, sig):
    sig = {"at": now(), **sig}
    with open(Path(d) / "signals.jsonl", "a") as f:
        f.write(json.dumps(sig, ensure_ascii=False) + "\n")
    return sig


def read_signals(d):
    p = Path(d) / "signals.jsonl"
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def recompute(d):
    samples = sorted((Path(d) / "samples").glob("*.txt"))
    per = {}
    for s in samples:
        meta_p = s.with_suffix(".json")
        meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
        per[s.name] = measure(s.read_text(), meta.get("seconds"))
    agg = {}
    if per:
        keys = ["words_per_sentence_mean", "words_per_sentence_median", "words_per_sentence_p90",
                "contractions_per_100w", "questions_per_100s", "exclamations_per_100s", "i_per_100w",
                "you_per_100w", "numbers_per_100w"]
        for k in keys:
            agg[k] = round(statistics.mean(v[k] for v in per.values()), 1)
        fill = collections.Counter()
        for v in per.values():
            fill.update(v["fillers_per_100w"])
        agg["fillers_per_100w"] = {k: round(c / len(per), 2) for k, c in fill.most_common()}
        wpms = [v["wpm"] for v in per.values() if "wpm" in v]
        if wpms:
            agg["wpm_measured"] = {"mean": round(statistics.mean(wpms)), "n": len(wpms)}
        agg["openers"] = [v["opener"] for v in per.values()]
    stats = {"updated": now(), "samples": len(per), "aggregate": agg, "per_sample": per}
    (Path(d) / "stats.json").write_text(json.dumps(stats, indent=1))
    return stats


def cmd_init(d):
    d = Path(d)
    (d / "samples").mkdir(parents=True, exist_ok=True)
    for name in ["rules.md", "voice.md"]:
        if not (d / name).exists():
            shutil.copy(TEMPLATES / name, d / name)
    (d / "signals.jsonl").touch()
    if not (d / "stats.json").exists():
        recompute(d)
    print(f"brain ready: {d}")


def cmd_ingest(d, a):
    text, dur = load_text(a.file)
    seconds = a.seconds or dur
    if len(wordlist(text)) < 5:
        sys.exit("Too little text to learn from")
    slug = a.script_id or re.sub(r"[^a-z0-9]+", "-", Path(a.file).stem.lower()).strip("-")[:40]
    name = f"{date.today().isoformat()}-{a.kind}-{slug}"
    sp = Path(d) / "samples" / f"{name}.txt"
    i = 2
    while sp.exists():
        sp = Path(d) / "samples" / f"{name}-{i}.txt"; i += 1
    sp.write_text(text + "\n")
    meta = {"kind": a.kind, "source": a.source or str(a.file), "script_id": a.script_id}
    if seconds:
        meta["seconds"] = round(float(seconds), 1)
    sp.with_suffix(".json").write_text(json.dumps(meta, indent=1))

    m = measure(text, meta.get("seconds"))
    sig = {"type": "sample" if a.kind != "final" else "edit", "kind": a.kind, "script_id": a.script_id,
           "sample": sp.name, "measures": m}
    if a.draft:
        draft_text = spoken_text(Path(a.draft).read_text())
        sig["edit"] = edit_diff(draft_text, text)
    append_signal(d, sig)
    recompute(d)
    print(json.dumps({k: v for k, v in sig.items() if k != "measures"} | {"measures": m}, indent=1))


def cmd_perf(d, a):
    import csv
    rows = list(csv.DictReader(open(a.log)))
    posted = [r for r in rows if r.get("Status") == "posted"]
    metric_of = lambda r: int(r["Views"]) if str(r.get("Views", "")).isdigit() else (
        int(r["Likes"]) if str(r.get("Likes", "")).isdigit() else None)
    vals = [(r, metric_of(r)) for r in posted if metric_of(r) is not None]
    out = {"posted_with_numbers": len(vals), "candidates": []}
    if len(vals) >= 5:
        med = statistics.median(v for _, v in vals)
        out["median"] = med
        for key in ["Format", "Hook pattern", "Pillar"]:
            groups = collections.defaultdict(list)
            for r, v in vals:
                if r.get(key):
                    groups[r[key]].append(v)
            for k, vs in groups.items():
                if len(vs) >= 2:
                    ratio = statistics.mean(vs) / med if med else 0
                    if ratio >= 1.5 or ratio <= 0.67:
                        out["candidates"].append({"dimension": key, "value": k, "n": len(vs),
                                                  "avg": round(statistics.mean(vs)), "x_median": round(ratio, 2),
                                                  "suggest": "prefer" if ratio >= 1.5 else "deprioritise"})
    append_signal(d, {"type": "performance", "summary": out})
    print(json.dumps(out, indent=1))


def cmd_summary(d, a):
    stats = recompute(d)
    sigs = read_signals(d)
    samples = sorted((Path(d) / "samples").glob("*.txt"))
    texts = [s.read_text() for s in samples]

    # Phrases that recur across 2+ samples
    counts = collections.Counter()
    for t in texts:
        counts.update(ngrams(t))
    rec = [(g, c) for g, c in counts.items() if c >= 2]
    rec.sort(key=lambda x: (-x[1], -len(x[0].split())))
    kept = []
    for g, c in rec:
        if not any(g in k and c == kc for k, kc in kept):
            kept.append((g, c))
    phrases = kept[:25]

    # Edit patterns across final-vs-draft signals
    rem, add, rep = collections.Counter(), collections.Counter(), collections.Counter()
    edits = [s["edit"] for s in sigs if "edit" in s]
    for e in edits:
        rem.update(w for x in e["removed"] for w in x.split() if w not in STOP)
        rem.update(x for x in e["removed"] if len(x.split()) > 1)
        add.update(w for x in e["added"] for w in x.split() if w not in STOP)
        add.update(x for x in e["added"] if len(x.split()) > 1)
        rep.update(f"{o} -> {n}" for o, n in e["replaced"])
    shrink = [e["words_after"] / e["words_before"] for e in edits if e["words_before"]]

    out = {
        "samples": stats["samples"],
        "signals": dict(collections.Counter(s["type"] for s in sigs)),
        "measures": stats["aggregate"],
        "recurring_phrases": phrases,
        "edits": {
            "n": len(edits),
            "removed_2plus": [(k, v) for k, v in rem.most_common() if v >= 2][:20],
            "added_2plus": [(k, v) for k, v in add.most_common() if v >= 2][:20],
            "replacements": [(k, v) for k, v in rep.most_common(15)],
            "avg_length_change": f"{round((statistics.mean(shrink) - 1) * 100)}%" if shrink else None,
        },
    }
    rules = (Path(d) / "rules.md").read_text() if (Path(d) / "rules.md").exists() else ""
    tiers = re.split(r"^## ", rules, flags=re.M)
    out["rules"] = {t.splitlines()[0].strip(): sum(1 for l in t.splitlines() if l.startswith("- [")) for t in tiers[1:]}
    if a.profile:
        m = re.search(r"^wpm:\s*(\d+)", Path(a.profile).read_text(), re.M)
        meas = stats["aggregate"].get("wpm_measured")
        if m and meas and meas["n"] >= 3:
            prof = int(m.group(1))
            if abs(meas["mean"] - prof) / prof > 0.10:
                out["suggest_wpm"] = f"profile says {prof}, measured {meas['mean']} over {meas['n']} videos: suggest updating wpm"
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("brain_dir")
    s = sub.add_parser("signal"); s.add_argument("brain_dir")
    s.add_argument("--type", required=True, choices=["explicit", "feedback", "approval", "edit", "sample", "performance"])
    s.add_argument("--text", required=True); s.add_argument("--script-id"); s.add_argument("--contradicts")
    s = sub.add_parser("ingest"); s.add_argument("brain_dir")
    s.add_argument("--kind", required=True, choices=["sample", "final", "transcript"])
    s.add_argument("--file", required=True); s.add_argument("--draft"); s.add_argument("--script-id")
    s.add_argument("--seconds", type=float); s.add_argument("--source")
    s = sub.add_parser("perf"); s.add_argument("brain_dir"); s.add_argument("--log", required=True)
    s = sub.add_parser("summary"); s.add_argument("brain_dir"); s.add_argument("--profile")
    a = ap.parse_args()
    if a.cmd != "init" and not Path(a.brain_dir).exists():
        sys.exit(f"No brain at {a.brain_dir}; run init first")
    if a.cmd == "init":
        cmd_init(a.brain_dir)
    elif a.cmd == "signal":
        sig = {"type": a.type, "text": a.text, "script_id": a.script_id}
        if a.contradicts:
            sig["contradicts"] = a.contradicts
        print(json.dumps(append_signal(a.brain_dir, sig)))
    elif a.cmd == "ingest":
        cmd_ingest(a.brain_dir, a)
    elif a.cmd == "perf":
        cmd_perf(a.brain_dir, a)
    elif a.cmd == "summary":
        cmd_summary(a.brain_dir, a)


if __name__ == "__main__":
    main()
