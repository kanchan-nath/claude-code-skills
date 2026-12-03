---
name: yt-long-script-writer
description: Write retention-engineered long-form YouTube scripts (5-20+ minutes) in Kanchan's Indian English laptop-demo voice, inspired by Ishan Sharma's clarity and curiosity pacing. Scores 5 hook candidates across 21 formulas with hookscore.py, structures 0:00-0:30 Grab-Promise-Stakes and 0:30-0:45 Turn, embeds [LAPTOP SCREEN] / [PATTERN INTERRUPT] beats, open loops, dual CTAs, and runs retention_check.py QA. Trigger on /yt-long-script-writer, "long video script", "youtube script", "long form script", "tutorial script", "laptop demo video", or "write my next youtube video".
---

# YT Long Script Writer (Kanchan Edition - Indian English + Laptop Demo)

Turns a topic, messy brain-dump, project walkthrough, or rough voice notes into a full long-form YouTube script designed to hold **70%+ retention past 0:30** and carry viewers cleanly to the final payoff.

Every long-form script combines:
- Deterministic hook scoring across 21 formulas (`scripts/hookscore.py` + `scripts/hooks.json`)
- First-30-second Grab / Promise / Stakes + immediate laptop-screen proof
- Suspension-bridge open loops + Calm-Burst oscillation + `[PATTERN INTERRUPT]` cues every 45-60 seconds
- Kanchan's natural Indian English laptop-demo voice (`references/kanchan-voice.md`)

---

## Step 1: Load Voice, Retention Guide & Personal Context

1. Read `references/kanchan-voice.md` and `references/retention-architecture.md`.
2. If the video involves Kanchan's own builds, experience, or tech stack (`StudeQ`, `Nexus`, `ScanBeforeEat`, `Dorami`, `SpeakUp AI`, NIT Durgapur, Outlier AI), read `/Users/kanchannath/Coding/Now_Myself/context/full_profile.md` (or fetch `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`). Never fabricate metrics or user numbers.
3. Extract from Kanchan's prompt (ask **at most one** compact question only if core topic/demo is missing):
   - **Title Promise**: Why did the viewer click?
   - **Target Viewer**: One curious Indian student, fresher, or developer ("you").
   - **Target Length**: Default **7-10 min** (~1,000-1,450 spoken words at ~145 WPM) unless Kanchan specifies another length. Never pad to hit 8 minutes.
   - **Laptop Demo Plan**: What exact code, terminal, browser tabs, or live app Kanchan is demonstrating.
   - **Key Points Ordered by Retention**: Strongest insight/demo early and at the climax; weaker context buffered by pattern interrupts.

If Kanchan's input has grammar mistakes or broken phrasing, **fix grammar silently** while keeping his natural Indian English tone and flow.

---

## Step 2: Hook Lab (0:00-0:30) + The Turn (0:30-0:45)

20% of viewers leave in the first 10 seconds and 55% leave by 60 seconds. Never eyeball the opening.

1. Draft **5 distinct hook lines** using 5 different formulas from `scripts/hooks.json`.
   - Zero `"Hey guys"`, `"Welcome back"`, or `"Today we will discuss"`.
   - Confirm the title promise inside the first sentence.
2. Score all 5 deterministically:
   ```bash
   python3 scripts/hookscore.py /tmp/long_hooks.txt
   ```
   *(Resolve full path to this skill's `scripts/hookscore.py`.)*
3. Keep the **top 2 scored hooks** (target `VERDICT >= 70`; if under 70, rewrite the weakest property reported by `hookscore.py` and re-score).
4. Build the **0:00-0:30 Hook Block** around the winning hook:
   - **`0:00-0:05` Grab + Title Match**: Deliver the winning spoken hook + immediate `[LAPTOP SCREEN / ARTIFACT PEEK]`.
   - **`0:05-0:15` Clarify Promise + Open Loop**: State clearly what the viewer will walk away with + open the main curiosity gap.
   - **`0:15-0:30` Stakes + Early Proof**: Flash real output, error, dashboard, or before/after on laptop so viewers believe the payoff exists.
5. Build **`0:30-0:45` The Turn**:
   - State what the video covers in one tight sentence and start Beat 1 immediately. Zero channel intro or subscribe begging here.

---

## Step 3: Retention-Engineered Body Beats

Build the body as numbered beats/chapters (around 60-120 seconds each) using **Calm-Burst Oscillation** and **Suspension Bridges**:

1. **Every beat must carry `[CAMERA / LAPTOP SCREEN]` directions**:
   - Alternate `[FACECAM]`, `[LAPTOP SCREEN + PiP]`, `[ZOOM ON CODE / TERMINAL]`, and `[SPLIT / COMPARISON]`.
   - Narrate *why* what's on screen matters, not raw mouse clicks.
2. **Pattern Interrupt every 45-60 seconds**:
   - Insert explicit `[PATTERN INTERRUPT: ...]` tags (zoom callout, unexpected failure/edge case, quick summary popup, 1-second `[STRATEGIC PAUSE]`, or energy shift).
3. **Forward Hooks (Open Loops) between beats**:
   - End every beat with a 1-line bridge pulling viewers into the next beat (`"Now this API works locally, right? Wait until you see what breaks when 50 requests hit it."`).
4. **Dual CTA Strategy**:
   - **Mid-CTA (~20-30% mark, around 1:30-3:00)**: After delivering the first real laptop win (~60% of viewers still watching), insert **1 soft value-tied CTA**.
   - **Close CTA (Final 20-30s)**: Only ~16% reach the end, so pay off the main hook promise explicitly first, then give **one** clean CTA (a specific comment prompt or next-video bridge).

---

## Step 4: Deterministic Retention & Anti-Slop QA

1. Save the drafted script to `/tmp/draft_long_script.md` and run:
   ```bash
   python3 scripts/retention_check.py /tmp/draft_long_script.md
   ```
2. Fix every `FAIL` or `WARN` flag (em-dashes, AI slop words, dead openers, low visual cue density).
3. Review `[RETENTION RISK]` spots: cut any 4+ sentence blocks that talk theory without showing anything on screen.

---

## Output Format

Deliver cleanly in this structure:

```markdown
### Title + Thumbnail Pairing (3 Options)
1. **Title (<60 chars, keyword-first):** ... | **Thumbnail idea:** ...
2. ...
3. ...

### Scored Hook Options (from `hookscore.py`)
- **Winner (`XX` - Formula Name):** "..."
- **Runner-up (`XX` - Formula Name):** "..."

### Long-Form Script (~X,XXX words | ~X.X min at 145 WPM)

**0:00-0:05 | Hook: Attention Grab** `[FACECAM -> LAPTOP PEEK: ...]`
Spoken lines...

**0:05-0:15 | Hook: Promise + Open Loop** `[LAPTOP SCREEN: ...]`
Spoken lines...

**0:15-0:30 | Hook: Stakes + Early Proof** `[ZOOM ON RESULT: ...]`
Spoken lines...

**0:30-0:45 | The Turn** `[FACECAM]`
Spoken lines...

---

**0:45-2:15 | Beat 1: [Beat Name]** `[LAPTOP SCREEN + PiP: ...]`
Spoken lines...
`[PATTERN INTERRUPT: ...]`
Spoken lines...
`[FORWARD HOOK -> Beat 2]` ...

**2:15-2:30 | Soft Mid-CTA** `[FACECAM]`
`[MID-CTA]` Spoken line...

...(continue beats)...

**Final 0:30 | Payoff + Close** `[LAPTOP RESULT -> FACECAM]`
Spoken payoff answering the opening hook...
Single close CTA...

### Retention QA Summary
- Spoken words / Estimated runtime
- Pattern interrupts & open loops count
- Retention risk notes (if any)
```

End every run with: **"Ship this script, or tell me which beat to tweak?"**
