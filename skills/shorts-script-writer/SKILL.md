---
name: shorts-script-writer
description: Write or rewrite high-retention YouTube Shorts, Reels, and TikTok scripts under 60 seconds in Kanchan's natural Indian English laptop-demo voice. Automatically pulls pending topics from Notion (The Rover Kanchan / Content Ideas), inspects source YouTube links via yt-dlp for explanation + laptop showcase flow, splits big topics into synchronized multi-part Shorts when needed, scores hooks across 21 formulas, creates numbered Notion pages (21, 22...) with a copy-ready txt block, and marks status Script Made. Trigger on /shorts-script-writer, "shorts script", "reels script", "under 60s", "next shorts topic", or raw voice notes/topics meant for short-form video.
---

# Shorts Script Writer (Kanchan Edition - Indian English + Laptop Demo + Notion Sync)

Turns either a **Notion `Content Ideas` / `RAW CONTENT IDEA:` topic**, a **source YouTube link**, or a **raw voice note** (even with grammar slips) into high-retention Shorts under 60 seconds that sound unmistakably like Kanchan on camera.

On Shorts, CTR does not decide reach; **Viewed vs Swiped Away** (target 75%+, never under 60%) and **Completion + Loop Rate** (70%+ triggers aggressive feed push) decide everything.

---

## Step 1: Load Voice, Context & Topic Source

1. Read `references/kanchan-voice.md`, `references/indian-english-voice.md`, and `references/youtube-teardown.md` before writing.
2. If Kanchan asks to pick a topic from Notion (or says `"next shorts script"`, `"pull from content ideas"`):
   - Query `Content Ideas` (`collection://4184ee2e-9d6c-81eb-ae84-000b94df91cd`) where `Status == "Pending"` (prioritize `Content Potential == "High"`), OR read `RAW CONTENT IDEA:` (`4094ee2e-9d6c-80de-9bae-ebb492e0c42d`).
   - **Strictly off-limits**: NEVER open, read, or edit `Prompt:`, `Checklist of Video Editing:`, `Improvement:`, `Channel Analysis:`, `Raw Copy and delete:`, or `My scriptwriting tones:`.
   - Follow the row's `Video` relation to `Content Idea Source Videos` (`collection://4184ee2e-9d6c-8175-a6ee-000bd58c089a`) to get the source `YouTube URL`.
3. If a `YouTube URL` exists, run the fast `yt-dlp` + `youtube-transcript-api` teardown (plus `ffmpeg` keyframes when UI/screen actions matter) from `references/youtube-teardown.md` so you capture **both** how the creator explained it **and** what to show live on Kanchan's laptop.
4. If the topic touches Kanchan's own builds (`StudeQ`, `Nexus`, `ScanBeforeEat`, `Dorami`, `SpeakUp AI`, NIT Durgapur, Outlier AI), read `/Users/kanchannath/Coding/Now_Myself/context/full_profile.md` (or fetch `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`).
5. Fix any grammar slips from raw notes **silently** while keeping Kanchan's authentic Indian English cadence.

---

## Step 2: Single Short vs Synchronized Multi-Part Decision

Before drafting, evaluate scope honestly:

1. **Fits in 1 Short (<60s / 115-138 spoken words):**
   - One core idea, one clear laptop demo, one payoff. Ship **1 standalone Short**.
2. **Too Big for 60s (e.g., `"How to use Claude Code"`, multi-step setup + automation + live build):**
   - Never cram 5 steps into 55 rushed seconds.
   - Decide whether to split into **2-3 Synchronized Shorts** (Part 1, Part 2, ...) OR recommend **`yt-long-script-writer`** (if it needs a continuous 8-12 min deep walkthrough). State your reasoning in 1 line.
   - **Synchronized Series Rules (Mandatory when splitting):**
     - **Each part must stand alone** so cold feed viewers understand it in 2 seconds without watching earlier parts first.
     - **Part 1**: Standalone scroll-stop hook -> delivers Laptop Win #1 -> ends with a sharp open-loop tease for Part 2 (*"That gets the agent running. In Part 2, I'll show you how to make it run automatically at 9am every day. Follow so you don't miss it."*).
     - **Part 2+**: Opens with a crisp 1-line anchor to Part 1 (*"In Part 1 we built the skill on my laptop. Now watch how I run it on autopilot..."*) -> delivers Laptop Win #2 -> either bridges to Part 3 or closes the series cleanly.
     - **Synced Numbering**: Name Notion pages cleanly in sequence (`21 (Part 1): ...`, `21 (Part 2): ...` or `21: ...`, `22: ...` matching Google Drive numbering).

---

## Step 3: Score Hooks Deterministically (21 Formulas)

The first **1-3 seconds (8-16 words)** decide if the viewer swipes away.

1. Draft **4-5 distinct hook candidates** per Short using different formulas from `scripts/hooks.json` (read `scripts/hooks.json` or `references/hooks.md`).
   - Zero `"Hey guys"`, `"Hello everyone"`, or `"Today I'll show you"`.
2. Run deterministic scoring:
   ```bash
   python3 scripts/hookscore.py /tmp/shorts_hooks.txt
   ```
   *(Resolve full path to this skill's `scripts/hookscore.py`.)*
3. Pick the top-scoring hook (target `VERDICT >= 70`; fix weakest property if low) and keep the runner-up hook visible in your chat summary.
4. Pair with **3-6 word First-Frame On-Screen Text** that complements the spoken line instead of repeating it word-for-word.

---

## Step 4: Build the Laptop-Showcase Script

Targets (spoken words only, ~2.3-2.5 words/sec):
- **30s Cut:** `65-80 words`
- **Default <60s Short:** `115-138 words` (finish at ~54-57s so viewers don't drop at 0:59)

Include all four layers clearly inside each beat (calibrated for Kanchan's **OBS 2-Section Shorts Layout: Top Half = MacBook Screen, Bottom Half = MacBook Cam**):
- **`[TOP SCREEN]`**: Exact tab, terminal command, UI click, zoom, or live output shown in the **upper OBS section** (drive a visual change every ~3 seconds inside the top screen — never write separate camera cuts or physically impossible laptop-lid cues).
- **`[BOTTOM CAM / DELIVERY]`**: Specific on-camera face, eye-line, vocal energy, pause, and desk-gesture direction for the **lower OBS section** (e.g., lens lock vs quick screen glance, slight lean-in, 0.5s pause before the catch, fast urgent pace vs calm explain pace, hand count inside frame). Never leave face cues vague like "speak normally".
- **`[HOW IT WORKS]`**: Crisp 1-line note explaining the real underlying mechanism so Kanchan demonstrates with authority.
- **`[SAY]`**: Exact spoken Indian English sentences (short 6-14 word lines, bridge words like `"So"`, `"But"`, `"That's when"`, `"Now look"`, mid-Short pattern interrupt around 28-35s, and loop-back or single close CTA).

### Anti-Slop & Honesty Gate
- Zero em-dashes (`—`), curly quotes, or AI slop (`leverage`, `delve`, `seamless`, `game-changer`, `unlock`, `supercharge`).
- Never speak URLs aloud (`"the link is in the description"` / `"pinned comment"`).
- Never invent stats, revenues, or unverified claims.

---

## Step 5: Save to Notion & Update Status

When working from Notion (unless Kanchan says `"draft only"`):
1. Check numbered child pages under `The Rover Kanchan:` (`3ee4ee2e-9d6c-8099-b128-e20f41c79e51`) without touching the 6 private pages, and pick the next sequence number (`21: ...`, `22: ...`).
2. Create the child page(s) under `The Rover Kanchan:` containing **one single copy-ready `` ```txt `` fenced code block** (matching pages `15` and `20→16`) with the complete `[TOP SCREEN]`, `[BOTTOM CAM / DELIVERY]`, `[HOW IT WORKS]`, and `[SAY]` script inside.
3. Update the `Content Ideas` row's `Status` from `Pending` to `Script Made`.

---

## Output Format

1. In chat: Show **Topic Picked + Single vs Multi-Part Decision**, **Hook Scores** (`Winner` + `Runner-up` from `hookscore.py`), **Source Video Showcase Takeaways** (if analyzed via `yt-dlp`), **Notion Page URL + Status Updated**, and the exact copy-ready `` ```txt `` block.
2. End with: **"Ready to record, or want me to tweak any line?"**
