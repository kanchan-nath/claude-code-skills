---
name: yt-long-script-writer
description: Write retention-engineered long-form YouTube scripts (5-20+ minutes) in Kanchan's Indian English laptop-demo voice, inspired by Ishan Sharma's clarity and curiosity pacing. Automatically pulls pending topics from Notion (The Rover Kanchan / Content Ideas), inspects source YouTube links via yt-dlp for explanation + laptop showcase flow, scores 5 hooks across 21 formulas with hookscore.py, runs retention_check.py QA, saves numbered Notion pages (21, 22...) as a copy-ready txt block, and marks status Script Made. Trigger on /yt-long-script-writer, "long video script", "youtube script", "long form script", "tutorial script", "laptop demo video", or "write my next youtube video".
---

# YT Long Script Writer (Kanchan Edition - Indian English + Laptop Demo + Notion Sync)

Turns a **Notion `Content Ideas` / `RAW CONTENT IDEA:` topic**, a **source YouTube teardown**, or a **project walkthrough** into a full long-form YouTube script built to hold **70%+ retention past 0:30** and carry viewers cleanly to the final payoff.

---

## Step 1: Load Voice, Retention Guide & Topic Source

1. Read `references/kanchan-voice.md`, `references/retention-architecture.md`, and `references/youtube-teardown.md`.
2. If Kanchan asks to pick a topic from Notion (or says `"next long video"` / `"pull from content ideas"`):
   - Query `Content Ideas` (`collection://4184ee2e-9d6c-81eb-ae84-000b94df91cd`) where `Status == "Pending"` (prioritize `Content Potential == "High"`), OR check `RAW CONTENT IDEA:` (`4094ee2e-9d6c-80de-9bae-ebb492e0c42d`).
   - **Strictly off-limits**: NEVER open, read, or edit `Prompt:`, `Checklist of Video Editing:`, `Improvement:`, `Channel Analysis:`, `Raw Copy and delete:`, or `My scriptwriting tones:`.
   - Follow the `Video` relation to `Content Idea Source Videos` (`collection://4184ee2e-9d6c-8175-a6ee-000bd58c089a`) to inspect the source `YouTube URL`.
3. When a source `YouTube URL` is available, run the fast `yt-dlp` + `youtube-transcript-api` teardown (and `ffmpeg` keyframes when visual demo screens matter) from `references/youtube-teardown.md` to extract:
   - **Explanation Spine**: How the creator opened, simplified concepts, and kept curiosity alive.
   - **Laptop Showcase & Working Map**: Exact tabs, code, prompts, commands, UI screens, and *how* the workflow actually functions under the hood.
4. If referencing Kanchan's own projects or metrics (`StudeQ`, `Nexus`, `ScanBeforeEat`, `Dorami`, `SpeakUp AI`, NIT Durgapur, Outlier AI), read `/Users/kanchannath/Coding/Now_Myself/context/full_profile.md` (or fetch `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`). Never fabricate metrics.
5. Fix grammar slips from raw notes **silently** while preserving Kanchan's authentic Indian English voice.

---

## Step 2: Scope & Structure Check

- Default target: **7-10 min** (`~1,000-1,450` spoken words at ~145 WPM), or whatever duration fits the depth cleanly without padding (never stretch a 6-minute video to 8 minutes just for mid-roll ads).
- If the idea actually fits cleanly under 60 seconds with one single win, tell Kanchan and route to `shorts-script-writer` instead.

---

## Step 3: Hook Lab (0:00-0:30) + The Turn (0:30-0:45)

20% of viewers leave in 0:00-0:10 and 55% leave by 0:60. Never eyeball the opening.

1. Draft **5 distinct hook lines** across 5 different formulas from `scripts/hooks.json`.
   - Zero `"Hey guys"`, `"Welcome back"`, or `"Today we will discuss"`.
   - Confirm the title promise inside the first sentence.
2. Score all 5 deterministically:
   ```bash
   python3 scripts/hookscore.py /tmp/long_hooks.txt
   ```
   *(Resolve full path to this skill's `scripts/hookscore.py`.)*
3. Keep the **top 2 scored hooks** (target `VERDICT >= 70`; fix weakest property if low).
4. Build the **0:00-0:30 Hook Block**:
   - **`0:00-0:05` Grab + Title Match**: Deliver the winning spoken hook + immediate `[SHOW ON LAPTOP]` peek.
   - **`0:05-0:15` Clarify Promise + Open Loop**: State exact viewer outcome + open the main curiosity gap.
   - **`0:15-0:30` Stakes + Early Proof**: Flash real output, dashboard, or working demo on screen immediately.
5. Build **`0:30-0:45` The Turn**:
   - State the one-sentence roadmap and jump straight into Beat 1 (prevents the 0:30 cliff).

---

## Step 4: Retention-Engineered Body Beats (Show + Working + Say)

Build numbered beats (~60-120s each) using **Calm-Burst Oscillation** and **Suspension Bridges**:

1. **Every beat pairs four layers (MacBook-only OBS setup — single webcam + MacBook screen, no external camera)**:
   - **`[SHOW ON LAPTOP]`**: Exact OBS scene (`[OBS: SCREEN + PiP]`, `[OBS: FULL MACBOOK CAM]`, `[ZOOM ON CODE / TERMINAL]`, `[SCREEN SPLIT]`) and exact screen element Kanchan points to.
   - **`[FACE / DELIVERY]`**: Specific MacBook-webcam presence direction on every beat (eye-line lock to lens vs brief screen glance, calm-to-burst vocal energy shift, 0.5-1s strategic pause, slight lean-in, desk-level hand gestures).
   - **`[HOW IT WORKS]`**: Crisp note on what actually happens under the hood so Kanchan explains with real technical clarity.
   - **`[SAY]`**: Exact spoken Indian English lines (`"First of all..."`, `"For example..."`, `"That's why..."`, `"After that..."`), alternating calm walkthroughs with sharp punch lines.
2. **Pattern Interrupt every 45-60 seconds**:
   - Insert explicit `[PATTERN INTERRUPT: ...]` tags (zoom callout, unexpected edge case/bug, quick recap graphic, `[STRATEGIC PAUSE]`, or camera cut).
3. **Forward Hooks (Open Loops) between beats**:
   - End every beat with a 1-line bridge pulling viewers into the next beat.
4. **Dual CTA Strategy**:
   - **Mid-CTA (~1:30-3:00 mark, right after first real laptop win)**: 1 soft value-tied CTA (~60% of viewers still watching).
   - **Close CTA (Final 20-30s)**: Deliver full payoff first, then give **one** clean close CTA (comment question or next video bridge).

---

## Step 5: Deterministic Retention & Anti-Slop QA

1. Save the spoken script body to `/tmp/draft_long_script.md` and run:
   ```bash
   python3 scripts/retention_check.py /tmp/draft_long_script.md
   ```
2. Resolve every `FAIL` or `WARN` flag (em-dashes, AI slop words, dead openers, low visual cue density).

---

## Step 6: Save to Notion & Update Status

When working from Notion (unless Kanchan says `"draft only"`):
1. Check numbered child pages under `The Rover Kanchan:` (`3ee4ee2e-9d6c-8099-b128-e20f41c79e51`) without touching the 6 private pages, and pick the next sequence number (`21: ...`, `22: ...`).
2. Create the child page under `The Rover Kanchan:` with **one single copy-ready `` ```txt `` fenced code block** containing the complete `[SHOW ON LAPTOP]`, `[FACE / DELIVERY]`, `[HOW IT WORKS]`, and `[SAY]` script (matching pages `15` and `20→16`).
3. Update the `Content Ideas` row's `Status` from `Pending` to `Script Made`.

---

## Output Format

In chat, present:
1. **3 Title + Thumbnail Pairings** (<60 chars, keyword-first)
2. **Scored Hook Options** (`Winner` + `Runner-up` from `hookscore.py`)
3. **Source Video Showcase Breakdown** (if pulled from `Content Idea Source Videos`)
4. **Copy-ready `` ```txt `` Script Block** + **Retention QA Summary** (`retention_check.py`) + **Notion Page URL & Status Updated**
5. End with: **"Ship this script, or tell me which beat to tweak?"**
