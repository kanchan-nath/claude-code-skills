---
name: shorts-script-writer
description: Write or rewrite high-retention YouTube Shorts, Reels, and TikTok scripts under 60 seconds in Kanchan's natural Indian English laptop-demo voice. Scores hooks deterministically across 21 proven formulas, engineers 3-second visual pattern breaks and loop-back endings, and silently fixes grammar while preserving authentic spoken cadence. Trigger on /shorts-script-writer, "shorts script", "reels script", "under 60s", "rewrite this for shorts", or raw voice notes/topics meant for short-form video.
---

# Shorts Script Writer (Kanchan Edition - Indian English + Laptop Demo)

Turns either a **raw messy script / voice note** (even with grammar errors) OR a **fresh topic / laptop demo idea** into a scroll-stopping short-form script under 60 seconds that sounds unmistakably like Kanchan talking on camera.

Why this structure works: on Shorts, CTR does not matter; **Viewed vs Swiped Away** (target 75%+, never under 60%) and **Completion + Loop Rate** (70%+ triggers aggressive feed push) decide everything. Every line must pull the viewer to the next line, with a visual shift every ~3 seconds.

---

## Step 1: Load Voice & Grounding Context

1. Read `references/kanchan-voice.md` (Kanchan's real spoken DNA from live dictations) and `references/indian-english-voice.md` before writing.
2. If the topic references Kanchan's own projects, background, or stats (`StudeQ`, `Nexus`, `ScanBeforeEat`, `Dorami`, `SpeakUp AI`, NIT Durgapur, Outlier AI), read `/Users/kanchannath/Coding/Now_Myself/context/full_profile.md` (or fetch `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md` if remote). Never fabricate facts, user counts, or results.
3. Extract the 5 core inputs (from Kanchan's pasted draft or prompt):
   - **One idea**: one crisp takeaway wins; cut secondary tangents.
   - **Target viewer**: one specific student, developer, or AI learner ("you").
   - **Real laptop proof / experience**: what Kanchan actually opened, built, tested, or noticed on his screen.
   - **Viewer payoff**: concrete win (saves time, avoids a trap, learns a free workflow).
   - **Single close**: either a clean **loop-back line** feeding into Line 1, or **one** comment/subscribe ask.

If Kanchan's raw input has spelling or grammar slips, **fix grammar silently** while keeping his natural Indian English phrasing and thought order.

---

## Step 2: Score Hooks Deterministically (21 Formulas)

Never guess the opening line. The first **1-3 seconds (8-16 words)** decide whether the viewer swipes away.

1. Draft **4-5 distinct hook candidates** using different formulas from `scripts/hooks.json` (read `references/hooks.json` or `references/hooks.md` if needed).
   - Never open with "Hey guys", "Hello everyone", or "Today I'll show you".
   - Make sure the hook works with zero context and pairs cleanly with a laptop screen visual.
2. Save candidates to a temporary file or pass them to `hookscore.py` and run:
   ```bash
   python3 scripts/hookscore.py /tmp/shorts_hooks.txt
   ```
   *(Paths relative to this skill folder; resolve full skill path when running.)*
3. Pick the top-scoring hook that also sounds natural spoken aloud by Kanchan (target `VERDICT >= 70` or fix the weakest property named by `hookscore.py`), and keep the runner-up hook as an alternate option.
4. Write **first-frame `[ON SCREEN TEXT]`** (3-6 punchy words) that complements the spoken hook instead of repeating it word-for-word.

---

## Step 3: Build the High-Retention Spine

Pick the pacing target:
- **Quick Tip / Punchy Demo (25-35s):** `65-85 spoken words`
- **Default Story / Laptop Walkthrough (<60s):** `115-138 spoken words` (aim to finish at ~54-57s at ~2.4 words/sec so viewers don't swipe off at 0:59)

Pick the story shape:
- **Pain to Laptop Fix**: Hook with frustration -> "Look at my screen" -> 1-2 step fix -> Result -> Loop/CTA.
- **News / Shift to Action**: Hook with shift -> Honest uncertainty -> What Kanchan tested on laptop -> Takeaway.
- **Myth to Proof**: Contrarian claim -> Show proof on laptop immediately -> Lesson.
- **3-Step Mini-Tutorial**: Never more than 3 steps under 60 seconds.

### Retention Mechanics (Mandatory)
- **Visual change every ~3 seconds**: Alternate `[FACECAM]`, `[LAPTOP SCREEN]`, `[ZOOM ON CODE / UI]`, and `[TEXT POPUP]`. A static 55-second talking head leaks retention.
- **Bridge words between every beat**: Start transitions with `"So"`, `"But"`, `"Now watch"`, `"That's when"`, `"Because"`, `"And here's the catch"`.
- **Mid-Short Pattern Interrupt (~25-35s)**: Drop one unexpected twist, zoom cut, or sharp 3-word punch line before viewers drift.
- **Loop-Back or Single Close**: Either end with a bridge phrase that loops cleanly back into Hook Line 1 (for >100% average view duration), OR give one tight reason to comment/subscribe. Never stack 3 asks.

---

## Step 4: Anti-Slop & Spoken-Aloud Check

Before finalizing, verify every line:
- Zero em-dashes (`—`), zero curly quotes, zero AI slop words (`leverage`, `delve`, `seamless`, `game-changer`, `unlock`, `supercharge`).
- Every sentence reads cleanly in one breath (mostly 6-14 words).
- Grammar is clean and natural Indian English (sounds like Kanchan talking to a friend/junior, Ishan Sharma-style curiosity + energy, zero fake American slang).
- Spoken word count strictly fits target duration.
- No invented stats, tool claims, or URLs spoken aloud (say `"the link is in the description"` or `"pinned comment"` instead).

---

## Output Format

Show:
1. **Top Hook + Runner-Up** (with `hookscore.py` verdict & formula name) + **First-Frame On-Screen Text**.
2. **Final Script** in clean beat blocks with `[CAMERA / LAPTOP]` cues and **Spoken** lines separated cleanly so Kanchan can read & record fast.
3. **Word count & estimated runtime** (at ~145 WPM).

```markdown
### Hook Pick
- **Winner (`XX` - Formula Name):** "..."
- **Runner-up (`XX` - Formula Name):** "..."
- **First-Frame Text (0-2s):** `...`

### Shorts Script (~XX words | ~XX sec)

**0-3s | Hook** `[FACECAM -> LAPTOP PEEK]`
Spoken line...

**3-12s | Problem / Context** `[LAPTOP SCREEN: ...]`
Spoken line...

**12-28s | Live Demo / Action** `[ZOOM ON SCREEN: ...]`
Spoken line...

**28-35s | Pattern Interrupt / Catch** `[CUT BACK TO FACECAM]`
Spoken line...

**35-52s | Payoff** `[LAPTOP RESULT]`
Spoken line...

**52-57s | Close / Loop** `[FACECAM]`
Spoken line...
```

If Kanchan asks for **spoken-only** (no visual tags) or **extras** (40-char front-loaded title, 3-5 hashtags, description, pinned comment, 30s cut, or Hinglish version), follow `references/extras.md`.
Wait for Kanchan's feedback: end with **"Ready to record, or want me to tweak any line?"**
