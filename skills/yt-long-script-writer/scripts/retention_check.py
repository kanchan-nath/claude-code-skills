#!/usr/bin/env python3
"""retention_check.py - deterministic QA check for Kanchan's long-form YouTube scripts.

Checks:
1. Spoken word count & estimated runtime (~145 WPM Indian English demo pace)
2. Presence of visual/laptop cues & pattern interrupts
3. Dead openings ("Hey guys", "welcome back", etc.)
4. AI slop words and banned em-dashes

Usage:
    python3 retention_check.py script.md
"""
import os
import re
import sys

BANNED_WORDS = {
    "leverage", "delve", "seamless", "seamlessly", "robust", "tapestry",
    "game-changer", "unlock", "supercharge", "testament", "cutting-edge",
    "elevate", "moreover", "furthermore", "symphony", "revolutionary",
}
DEAD_OPENERS = [
    r"\bhey guys\b",
    r"\bhello everyone\b",
    r"\bwelcome back to my channel\b",
    r"\bin today's video\b",
    r"\bwithout further ado\b",
]


def strip_stage_directions(text: str) -> str:
    # Remove markdown headings, bracketed cues like [LAPTOP SCREEN: ...], and code blocks
    lines = []
    in_code = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code or s.startswith("#") or s.startswith("---") or s.startswith("|"):
            continue
        cleaned = re.sub(r"\[[^\]]+\]", "", s)
        cleaned = re.sub(r"\*\*[^*]+\*\*", lambda m: m.group(0).strip("*"), cleaned)
        if cleaned.strip():
            lines.append(cleaned.strip())
    return " ".join(lines)


def main():
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        print("Usage: python3 retention_check.py <script.md>")
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        raw = f.read()

    spoken = strip_stage_directions(raw)
    spoken_words = re.findall(r"[A-Za-z0-9'%$₹.-]+", spoken)
    word_count = len(spoken_words)
    est_minutes = word_count / 145.0

    cues = len(re.findall(r"\[(LAPTOP|FACECAM|ZOOM|ON SCREEN|PATTERN INTERRUPT|B-ROLL|FORWARD HOOK|MID-CTA|OBS|TOP SCREEN|BOTTOM CAM|SHOW ON LAPTOP)", raw, re.I))
    interrupts = len(re.findall(r"\[PATTERN INTERRUPT", raw, re.I))
    em_dashes = raw.count("—")

    lower_spoken = spoken.lower()
    slop_hits = sorted({w for w in BANNED_WORDS if re.search(rf"\b{re.escape(w)}\b", lower_spoken)})
    first_40_words = " ".join(spoken_words[:40]).lower()
    opener_hits = [p for p in DEAD_OPENERS if re.search(p, first_40_words, re.I)]

    print("=== Retention & Voice QA Report ===")
    print(f"Spoken words   : {word_count}")
    print(f"Est. runtime   : {est_minutes:.1f} min (at ~145 WPM)")
    print(f"Visual cues    : {cues}")
    print(f"Interrupt tags : {interrupts}")
    print(f"Em-dashes (—)  : {em_dashes}")
    print(f"AI slop hits   : {', '.join(slop_hits) if slop_hits else 'None'}")
    print(f"Dead openers   : {', '.join(opener_hits) if opener_hits else 'None'}")

    issues = []
    if opener_hits:
        issues.append("FAIL: Dead opener detected in first 40 words.")
    if em_dashes > 0:
        issues.append("FAIL: Replace em-dashes (—) with commas or periods.")
    if slop_hits:
        issues.append(f"FAIL: Remove AI slop words ({', '.join(slop_hits)}).")
    if est_minutes >= 3.0 and cues < max(3, int(est_minutes * 1.2)):
        issues.append("WARN: Low visual/laptop cue density; add more [LAPTOP SCREEN] / [PATTERN INTERRUPT] shifts.")

    if issues:
        print("\nFlags:")
        for i in issues:
            print(f" - {i}")
        sys.exit(2 if any(i.startswith("FAIL") for i in issues) else 0)

    print("\nPASS: Clean pacing, voice, and retention structure.")


if __name__ == "__main__":
    main()
