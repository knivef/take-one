#!/usr/bin/env python3
"""Check a short-form video script against its brand profile and the house rules.

Usage:
  python3 check_script.py <script.md> --profile <profile.md> [--json]

Banned phrases = the reference creator's identity + the profile's "Never say" list + the brain's
Active [avoid] rules (<brand>/brain/rules.md, found next to the profile).

Prints one summary line (paste it into the script's "## Check" section), then details.
Exit code 1 if any check FAILs, 0 otherwise (warnings don't fail).
Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = ["Hook options", "Script", "Camera notes", "Edit notes", "Post", "Open questions"]

# Every reference style's source-creator identity is banned in every script (styles/*/banned.txt).
STYLES_DIR = Path(__file__).resolve().parent.parent.parent / "styles"


def reference_banned():
    pats = []
    for f in sorted(STYLES_DIR.glob("*/banned.txt")):
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                pats.append(line)
    return pats


TEASER_HOOKS = [
    r"wait (for it|till the end|until the end)",
    r"you won'?t believe",
    r"stay (till|until|to) the end",
    r"watch (till|until|to) the end",
    r"nobody is talking about",
    r"\bin this video\b",
]

NUMBER_WORDS = (r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|"
                r"hundred|thousand|million|billion|percent|half|double|triple|twice)\b")
NUMBER_RE = re.compile(r"\d[\d,.]*%?|\[NUMBER:|" + NUMBER_WORDS, re.I)
PLACEHOLDER_RE = re.compile(r"\[(NUMBER|ASSET):[^\]]*\]")

STYLE_WORDS = {
    "desk": ["desk", "talking head"], "walk": ["walk"], "voiceover": ["voiceover", "voice-over", "b-roll"],
    "greenscreen": ["green screen", "greenscreen", "screen recording"], "gag": ["gag", "text-overlay", "text overlay"],
    "documentary": ["documentary", "in the moment"], "reply": ["reply", "comment"], "skit": ["skit", "character"],
}


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip()
    return out


def as_int(v, default):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return default


def section(text, name):
    m = re.search(r"^##\s+" + re.escape(name) + r"\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def never_say(profile_text):
    body = section(profile_text, "Never say") or ""
    items = []
    for line in body.splitlines():
        line = line.strip()
        if line.startswith("- "):
            item = line[2:].strip().strip('"').strip()
            if item and not item.startswith("<"):
                items.append(item)
    return items


def brain_avoid(profile_path):
    """Active [avoid] "phrase" rules from <brand>/brain/rules.md, next to the profile."""
    rules = Path(profile_path).resolve().parent / "brain" / "rules.md"
    if not rules.exists():
        return []
    active = section(rules.read_text(), "Active") or ""
    return [m.group(1) for l in active.splitlines() if (m := re.match(r'\s*-\s*\[avoid\]\s*"([^"]+)"', l))]


def table_rows(block):
    rows = [l for l in (block or "").splitlines() if l.strip().startswith("|")]
    if len(rows) < 3:
        return [], []
    split = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
    header = [h.lower() for h in split(rows[0])]
    body = [split(r) for r in rows[2:] if not re.match(r"^\|?\s*:?-+", r.strip().strip("|").strip())]
    return header, body


def words(s):
    return re.findall(r"[A-Za-z0-9$%'’]+", PLACEHOLDER_RE.sub(" X ", s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--profile", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    text = Path(a.script).read_text()
    ptext = Path(a.profile).read_text()
    p = frontmatter(ptext)
    wpm = as_int(p.get("wpm"), 200)
    max_len = as_int(p.get("max_length_seconds"), 90)
    w_receipts = as_int(p.get("weight_receipts"), 2)
    w_structure = as_int(p.get("weight_structure"), 2)

    results = []  # (level, check, message)
    add = lambda lvl, chk, msg: results.append((lvl, chk, msg))

    # 1. Sections
    missing = [s for s in REQUIRED_SECTIONS if section(text, s) is None]
    add("FAIL" if missing else "PASS", "sections", f"missing: {', '.join(missing)}" if missing else "all present")

    # 2. Script table
    header, rows = table_rows(section(text, "Script"))
    si = next((i for i, h in enumerate(header) if "spoken" in h), None)
    vi = next((i for i, h in enumerate(header) if "visual" in h), None)
    if si is None or vi is None or not rows:
        add("FAIL", "table", "no Script table with 'Spoken words' and 'Visuals and on-screen text' columns")
        spoken_cells, visual_cells = [], []
    else:
        spoken_cells = [r[si] if si < len(r) else "" for r in rows]
        visual_cells = [r[vi] if vi < len(r) else "" for r in rows]
        empty_vis = [str(i + 1) for i, c in enumerate(visual_cells) if not c.strip()]
        add("WARN" if empty_vis else "PASS", "visuals",
            f"rows with no visual direction: {', '.join(empty_vis)}" if empty_vis else f"{len(rows)} beats, all directed")

    spoken = " ".join(spoken_cells)
    n_words = len(words(spoken))
    est = round(n_words / wpm * 60) if wpm else 0

    # 3. Length
    tm = re.search(r"\*\*Target:\*\*\s*(\d+)\s*s", text)
    target = int(tm.group(1)) if tm else None
    if est > max_len * 1.1:
        add("FAIL", "length", f"~{est}s at {wpm} wpm ({n_words} words) is over the profile max of {max_len}s")
    elif target and abs(est - target) > max(5, target * 0.15):
        add("WARN", "length", f"~{est}s at {wpm} wpm ({n_words} words) vs target {target}s")
    else:
        add("PASS", "length", f"~{est}s at {wpm} wpm ({n_words} words)" + (f", target {target}s" if target else ""))

    # 4. Hook
    first = spoken_cells[0] if spoken_cells else ""
    first_sentence = re.split(r"(?<=[.!?])\s", first.strip(), maxsplit=1)[0] if first else ""
    fw = len(words(first_sentence))
    teaser = [t for t in TEASER_HOOKS if re.search(t, first, re.I)]
    if teaser:
        add("FAIL", "hook", "teaser hook; state the claim or event outright")
    elif w_structure >= 1 and fw > 25:
        add("WARN", "hook", f"first sentence is {fw} words; aim for under 20")
    elif fw == 0 and n_words > 15:
        add("WARN", "hook", "beat 1 has no spoken words")
    else:
        add("PASS", "hook", f"first sentence {fw} words")

    # 5. Receipts
    nums = len(NUMBER_RE.findall(spoken))
    early_words = " ".join(words(spoken)[: max(1, int(wpm * 10 / 60))])
    early = bool(NUMBER_RE.search(early_words)) or bool(PLACEHOLDER_RE.search(spoken_cells[0] if spoken_cells else ""))
    if w_receipts >= 3 and n_words > 40:
        ok = early and nums >= 2
        add("PASS" if ok else "WARN", "receipts",
            f"{nums} numbers, {'one' if early else 'none'} in the first 10 s" + ("" if ok else " (weight 3 wants one early and 2+ total)"))
    elif w_receipts == 2 and n_words > 40:
        add("PASS" if nums >= 1 else "WARN", "receipts", f"{nums} numbers" + ("" if nums else " (weight 2 wants at least one)"))
    else:
        add("PASS", "receipts", f"{nums} numbers (no rule at this weight)")

    # 6. Banned phrases (whole document: spoken, captions, titles)
    hits = [b for b in reference_banned() if re.search(b, text, re.I)]
    banned_terms = never_say(ptext) + brain_avoid(a.profile)
    hits += [n for n in dict.fromkeys(banned_terms) if re.search(r"\b" + re.escape(n) + r"\b", text, re.I)]
    add("FAIL" if hits else "PASS", "banned", f"found: {', '.join(hits)}" if hits else "none")

    # 7. Placeholders
    ph = PLACEHOLDER_RE.findall(text)
    ph_list = sorted(set(m.group(0) for m in PLACEHOLDER_RE.finditer(text)))
    add("WARN" if ph else "PASS", "placeholders", f"{len(ph_list)} open: {'; '.join(ph_list)}" if ph else "none")

    # 8. Filming style allowed by the profile
    sm = re.search(r"\*\*Style:\*\*\s*([^·\n]+)", text)
    allowed = [s.strip() for s in p.get("filming_styles", "").split(",") if s.strip() and not s.strip().startswith("<")]
    if sm and allowed:
        style_text = sm.group(1).lower()
        used = [k for k, ws in STYLE_WORDS.items() if any(w in style_text for w in ws) or k in style_text]
        bad = [u for u in used if u not in allowed]
        add("WARN" if bad else "PASS", "style",
            f"uses {', '.join(bad)}, not in the profile's styles ({', '.join(allowed)})" if bad else f"{', '.join(used) or style_text.strip()}")

    # 9. Caption
    post = section(text, "Post") or ""
    cm = re.search(r"\*\*Caption:\*\*\s*(.+)", post)
    if not cm or not cm.group(1).strip() or cm.group(1).strip().startswith("<"):
        add("WARN", "caption", "no caption")
    elif len(cm.group(1).strip()) > 150:
        add("WARN", "caption", f"{len(cm.group(1).strip())} chars; keep it to one short line")
    else:
        add("PASS", "caption", "ok")

    fails = sum(1 for r in results if r[0] == "FAIL")
    warns = sum(1 for r in results if r[0] == "WARN")
    summary = (f"{'FAIL' if fails else 'PASS'} · ~{est}s at {wpm} wpm ({n_words} words) · "
               f"{fails} fail, {warns} warn" + "".join(f" · {r[1]}: {r[2]}" for r in results if r[0] != "PASS"))
    if a.json:
        print(json.dumps({"summary": summary, "estimated_seconds": est, "words": n_words,
                          "results": [{"level": l, "check": c, "message": m} for l, c, m in results]}, indent=1))
    else:
        print(summary)
        for l, c, m in results:
            print(f"  {l:<4} {c:<12} {m}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
