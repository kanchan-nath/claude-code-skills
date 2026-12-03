# Notion & YouTube Video Teardown Workflow (`The Rover Kanchan:`)

## 1. Notion Workspace Map & Safety Boundaries

- **Hub Page**: `The Rover Kanchan:` (`3ee4ee2e-9d6c-8099-b128-e20f41c79e51`)
- **Databases**:
  - `Content Ideas`: `collection://4184ee2e-9d6c-81eb-ae84-000b94df91cd`
    - Filter `Status == "Pending"`, prioritize `Content Potential == "High"`.
    - Status lifecycle: `Pending` -> `Script Made` (set immediately once script is saved) -> `Done` / `Already Made Video` (after Kanchan records/publishes).
  - `Content Idea Source Videos`: `collection://4184ee2e-9d6c-8175-a6ee-000bd58c089a`
    - Follow the `Video` relation from `Content Ideas` to fetch the original `YouTube URL` and `Video Title`.
- **Raw Ideas Page**: `RAW CONTENT IDEA:` (`4094ee2e-9d6c-80de-9bae-ebb492e0c42d`) for unchecked `- [ ]` ideas.

### Strictly Off-Limits Pages (NEVER open, read, or edit)
- `Prompt:`
- `Checklist of Video Editing:`
- `Improvement:`
- `Channel Analysis:`
- `Raw Copy and delete:`
- `My scriptwriting tones:`

---

## 2. Fast YouTube Teardown (`yt-dlp` + `youtube-transcript-api` + `ffmpeg`)

Whenever a topic comes from `Content Ideas` (or Kanchan supplies a reference YouTube URL), inspect **both** how the creator explained it **and** what they showed on screen:

```bash
# 1. Metadata + chapters + duration
yt-dlp -J --skip-download "<YOUTUBE_URL>" > /tmp/yt_meta.json

# 2. Timestamped transcript (extract VIDEO_ID first)
python3 -c "
from youtube_transcript_api import YouTubeTranscriptApi
tx = YouTubeTranscriptApi().fetch('<VIDEO_ID>', languages=['en'])
for entry in tx:
    print(f'[{entry.start:.1f}s] {entry.text}')
" > /tmp/yt_transcript.txt
```

If `youtube_transcript_api` returns nothing, fall back to `yt-dlp`:
```bash
yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en.*" --convert-subs srt -o "/tmp/%(id)s.%(ext)s" "<YOUTUBE_URL>"
```

### Optional Visual Keyframe Check (When Showcase UI / Code Matters)
When the transcript refers to visual actions ("look at this panel", "click here", "this architecture"), grab a short low-res section with `yt-dlp --download-sections "*MM:SS-MM:SS"` + extract frames with `ffmpeg` (`-vf fps=0.5`) into `/tmp/` and inspect those frames with `read_file` so your `[SHOW ON LAPTOP]` and `[HOW IT WORKS]` cues are exact.

---

## 3. Extraction Output (Before Drafting)

Map two tracks from the source video before writing Kanchan's script:
1. **Explanation Spine**: How the creator opened, simplified the concept, handled objections, and proved the payoff.
2. **Laptop Showcase & Working Map**:
   - Exact tools, tabs, files, commands, or UI screens to show on Kanchan's MacBook
   - How each step actually happens under the hood (no hand-waving)
   - For Shorts: 2-section OBS vertical layout (`[TOP SCREEN]` = MacBook screen, `[BOTTOM CAM]` = MacBook camera — both stay live together, no separate camera cuts)
   - For Long-form: MacBook-only OBS scenes (`[OBS: SCREEN + PiP]`, `[OBS: FULL MACBOOK CAM]`, `[ZOOM ON SCREEN]`)

---

## 4. Notion Save Format (`21: ...`, `22: ...`)

1. List existing child `<page>` tags on `The Rover Kanchan:` (`3ee4ee2e-9d6c-8099-b128-e20f41c79e51`) without touching the 6 off-limits pages, find the highest sequence number (e.g., `20→16: ...`), and increment (`21: <Title>`, `22: <Title>`, matching Google Drive numbering).
2. Create the new child page under `parent: {"type": "page_id", "page_id": "3ee4ee2e-9d6c-8099-b128-e20f41c79e51"}`.
3. Put the complete script inside **one single `txt` fenced code block** (matching pages `15` and `20→16`) so Kanchan can click Copy once and record directly. Include concise `[SHOW ON LAPTOP]`, `[HOW IT WORKS]`, and `[SAY]` markers inside that block.
4. Update the picked `Content Ideas` row `Status` from `Pending` to `Script Made` via `notion-update-page`.
