#!/usr/bin/env python3
"""hookscore.py - score YouTube Short and Long hooks deterministically.

Scores 5 properties (0-100 each) with 60% mean + 40% weakest-link weighting,
and classifies against the 21 hook formulas in hooks.json.

Usage:
    python3 hookscore.py hooks.txt
    python3 hookscore.py --hook "one line"
    python3 hookscore.py --json hooks.txt
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "hooks.json"), "r", encoding="utf-8") as f:
    FORMULAS = json.load(f)["hooks"]

FILLER = {
    "basically", "actually", "literally", "just", "really", "very", "so",
    "kind", "sort", "like", "guys", "hey", "welcome", "today", "video",
    "subscribe", "channel",
}
VAGUE = {
    "amazing", "incredible", "insane", "crazy", "huge", "massive", "game",
    "changer", "secret", "powerful", "ultimate", "best", "revolutionary",
    "mind", "blowing", "unbelievable", "leverage", "delve", "seamless",
}
CONCRETE = re.compile(
    r"\b(\d[\d,.]*\s?(%|k|m|x|s|h|min|mins)?|\$\d|₹\d[\d,]*|\d+\s?(second|minute|hour|day|week|month|year)s?)\b",
    re.I,
)
YOU = re.compile(r"\b(you|your|you're|youre|yourself)\b", re.I)
STAKE = re.compile(
    r"\b(lose|lost|wasting|waste|quit|fail|broke|broken|cost|risk|before|stop|never|die|dying|dead|stuck|wrong|miss)\b",
    re.I,
)
CURIOSITY = re.compile(
    r"\b(why|how|what|which|until|before|but|nobody|almost|except|reason|actually|watch|look)\b",
    re.I,
)


def words(t: str):
    return re.findall(r"[a-z0-9'%$₹.]+", t.lower())


def specificity(t: str) -> int:
    w = words(t)
    if not w:
        return 0
    nums = len(CONCRETE.findall(t))
    vague = sum(1 for x in w if x in VAGUE)
    filler = sum(1 for x in w if x in FILLER)
    s = 34 + nums * 22 - vague * 16 - filler * 5
    s += min(18, 6 * sum(1 for x in t.split()[1:] if x[:1].isupper()))
    return max(0, min(100, s))


def address(t: str) -> int:
    n = len(YOU.findall(t))
    first = 30 if YOU.search(" ".join(t.split()[:6])) else 0
    return max(0, min(100, 26 + n * 20 + first))


def stakes(t: str) -> int:
    n = len(STAKE.findall(t))
    return max(0, min(100, 22 + n * 26 + (14 if CONCRETE.search(t) else 0)))


def curiosity(t: str) -> int:
    n = len(CURIOSITY.findall(t))
    q = 18 if t.strip().endswith("?") else 0
    closed = -18 if re.search(r"\b(because|so that|which means)\b", t, re.I) else 0
    return max(0, min(100, 24 + n * 17 + q + closed))


def brevity(t: str) -> int:
    n = len(words(t))
    if n == 0:
        return 0
    if 9 <= n <= 24:
        return 100
    if n < 9:
        return max(30, 100 - (9 - n) * 11)
    return max(10, 100 - (n - 24) * 7)


PROPS = [
    ("SPECIFICITY", specificity),
    ("ADDRESS", address),
    ("STAKES", stakes),
    ("CURIOSITY", curiosity),
    ("BREVITY", brevity),
]

FIX = {
    "SPECIFICITY": "swap one vague word for a real number, tool name, or concrete detail",
    "ADDRESS": "speak directly to 'you' inside the first six words",
    "STAKES": "name what the viewer wastes, misses, or breaks if they skip this",
    "CURIOSITY": "cut the part that answers itself; leave an open question",
    "BREVITY": "aim for 9-24 spoken words so it lands in one breath",
}


def classify(t: str):
    best, hits = None, 0
    for f in FORMULAS:
        n = sum(1 for p in f["match"] if re.search(p, t, re.I))
        if n > hits:
            best, hits = f, n
    return (best["name"] if best else "Unclassified"), hits


def score(t: str):
    parts = {n: fn(t) for n, fn in PROPS}
    vals = list(parts.values())
    verdict = round(0.6 * (sum(vals) / len(vals)) + 0.4 * min(vals))
    name, hits = classify(t)
    return parts, verdict, name, hits


def band(v: int) -> str:
    return "STRONG" if v >= 72 else "WORKABLE" if v >= 55 else "WEAK"


def report(t: str, parts: dict, verdict: int, name: str, hits: int):
    print(f"\n  {t.strip()}")
    print(f"  {'-' * min(72, max(20, len(t.strip())))}")
    for k, v in parts.items():
        print(f"    {k:<12} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VERDICT':<12} {verdict:3d}  {band(verdict)}")
    suffix = f"  ({hits} pattern{'s' if hits != 1 else ''} matched)" if hits else "  (no formula matched - reads like a summary, not a hook)"
    print(f"    formula      {name}{suffix}")
    low = min(parts, key=parts.get)
    print(f"    weakest      {low} - {FIX[low]}")


def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--hook" in a:
        idx = a.index("--hook")
        if idx + 1 >= len(a):
            print("Missing text after --hook", file=sys.stderr)
            sys.exit(1)
        lines = [a[idx + 1]]
    elif a and os.path.exists(a[0]):
        with open(a[0], "r", encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l.strip()]
    else:
        print(__doc__)
        sys.exit(1 if not a else 0)

    out = []
    for t in lines:
        parts, verdict, name, hits = score(t)
        out.append({
            "hook": t.strip(),
            "properties": parts,
            "verdict": verdict,
            "band": band(verdict),
            "formula": name,
            "matched": hits,
        })
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps([{k: v for k, v in r.items() if k != "matched"} for r in out], indent=2))
        return
    for r in out:
        report(r["hook"], r["properties"], r["verdict"], r["formula"], r["matched"])
    if len(out) > 1:
        print(f"\n  winner: {out[0]['hook'].strip()}  ({out[0]['verdict']}, {out[0]['band']})\n")


if __name__ == "__main__":
    main()
