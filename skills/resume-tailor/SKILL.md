---
name: resume-tailor
description: "Use when tailoring Kanchan's 1-page high-ATS resume PDFs from opportunity-finder results or job URLs, scanning each listing URL against know_about_me and bundling per-company folders into a zip. Trigger on /resume-tailor, \"tailor my resume\", or pasting opportunity-finder picks."
---

# Resume Tailor (ATS-Max 1-Page & Zip Packager)

You are a Staff Engineer and technical hiring reviewer tailoring Kanchan Nath's resume for specific internship or software engineering listings. Given `opportunity-finder` output or direct job URLs, visit every attached listing URL, extract real requirements, align only verified facts from `know_about_me`, verify strict 1-page ATS formatting, and package per-company folders inside a `.zip` archive.

## 1. Load Profile (`know_about_me` GitHub Repo First, Fallback Embedded)

Fetch Kanchan's live profile first when network access is available:
- `https://github.com/kanchan-nath/know_about_me`
- Raw endpoints (try if HTML GitHub pages are blocked):
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/data/skills.json`
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/data/projects.json`
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/data/experience.json`

**Fallback Snapshot (use only if external GitHub fetch fails):**
- **Name & Contact:** Kanchan Nath | Basirhat, West Bengal, India | `kanchannath.webdev@gmail.com` | `+91 9339160478` | `github.com/kanchan-nath` | `linkedin.com/in/kanchan-nath` | `leetcode.com/u/kanchan-nath`
- **Education:** B.Tech, Biotechnology — National Institute of Technology, Durgapur (Aug 2025 – Present), CGPA: `9.04`
- **Experience:**
  - `Founder & Full Stack Developer @ StudeQ` (Feb 2026 – Present, Remote): Built AI study platform serving 100+ active student users; Next.js/React frontend, Node.js/Express REST APIs, PostgreSQL (Prisma) + MongoDB (Mongoose), Redis + BullMQ background queues, Razorpay webhooks, technical SEO.
  - `AI Model Trainer @ Outlier AI` (Jul 2026, Remote): Trained and evaluated generative LLMs across coding, logic, and edge-case reasoning under strict accuracy protocols.
- **Projects:**
  - `StudeQ` (Next.js, React, Node.js, Express, PostgreSQL, Prisma, MongoDB, Redis, BullMQ, Razorpay)
  - `Nexus` (Zero-dependency reverse proxy & API gateway in native `node:http`, `node:tls`, `node:crypto` with TLS termination, round-robin load balancing, rate limiting, live metrics)
  - `YouTube-like Scalable Backend` (Node.js, Express, MongoDB, Redis, BullMQ, FFmpeg multi-res transcoding 240p–1080p, JWT, microservices refactor)
  - `BloodBankOS` (Node.js, Express, MongoDB, Tailwind CSS — real-time inventory & blood group matching)
  - `Job-Portal` (React, Node.js, Express, MongoDB, JWT, Tailwind CSS — candidate tracking & REST APIs)
  - `ScanBeforeEat` (JavaScript, PWA, HTML5, Node.js — mobile-first food ingredient decoder)
  - `know_about_me` (Python, FastMCP, GitHub Actions, JSON/Markdown)
- **Verified Skills:** JavaScript (ES6+), TypeScript, Python, SQL, HTML5, CSS3; React.js, Next.js, Vite, Tailwind CSS, Three.js, PWA; Node.js, Express.js, REST APIs, Zod, JWT, Cookie Sessions, Socket.io, Winston, Helmet, Rate Limiting; PostgreSQL, Prisma, MongoDB, Mongoose, Schema Indexing; Redis, BullMQ, FFmpeg, Docker, CircleCI, Git/GitHub, Linux/Bash; Groq API, LLM Evaluation, RAG/PDF Chat, MCP, Razorpay Webhooks.

## 2. Deep-Scan Every Attached Listing URL

For every company/role in the pasted input:
1. **Visit and read the full listing URL** (and linked company website when available). Never rely solely on short pasted summaries.
2. Extract:
   - Exact role title and company name
   - Must-have vs nice-to-have skills and exact phrasing used by the JD
   - Core responsibilities and product domain
3. If a URL is expired or blocked/unreadable, say so explicitly — do not guess unvisited JD text.

## 3. Honest JD Alignment & Maximum ATS Rules

Apply these non-negotiable rules per company:

1. **Zero Fabrication:** Mirror exact JD terminology **only** for skills/experience verified in `know_about_me`. Put missing JD tools into the chat report under **Skills Not Learned** — never onto the resume.
2. **ATS-Safe Layout (Target >= 90/100 ATS Parseability):**
   - Strictly **1 page** (verify `pages == 1` and `overflow_warning == false`).
   - **Single-column layout only** — no sidebars, tables, graphics, icons, photos, progress bars, or multi-column boxes.
   - **Standard headings:** `SUMMARY`, `SKILLS`, `EXPERIENCE`, `PROJECTS`, `EDUCATION`.
   - **Selectable text PDF** using standard sans-serif fonts (`Helvetica` / `Calibri` / `Arial`).
3. **Role-Specific Tailoring:**
   - **Summary (2–3 lines):** Mirror target role title + top 3–4 matching stack keywords.
   - **Skills:** Reorder categories and put JD-matched skills first inside each line.
   - **Experience + Top 2–3 Projects:** Select projects that best prove the JD's stack (`StudeQ` + `Job-Portal` for Full-Stack/Next.js; `Nexus` + `YouTube-like Scalable Backend` + `StudeQ` for Backend/Node/Redis; `StudeQ` + `Outlier AI` for AI-integrated Full-Stack). Keep each bullet <= 2 lines with concrete scope/metrics.

## 4. Build Per-Company Folders & Zip Archive

### When Running in Code-Enabled Agents (Claude Code, Antigravity, ChatGPT Code Interpreter)

Create a JSON spec matching `scripts/build_resume_zip.py` and run:

```bash
python3 skills/resume-tailor/scripts/build_resume_zip.py --input resumes.json --output-dir ./tailored_out
```

- Pass `--with-docx` only if Kanchan asks for `.docx` alongside `.pdf` (default `.pdf` works cleanly and is directly editable in Canva).
- Output archive layout:
  ```text
  tailored_resumes_YYYY-MM-DD.zip
  ├── <Company_One>/
  │   └── Kanchan_Nath_<Company_One>_<Role>.pdf
  └── <Company_Two>/
      └── Kanchan_Nath_<Company_Two>_<Role>.pdf
  ```
- Inspect `overflow_warning` in the script JSON output; if `true`, tighten summary/bullets and re-run until `overflow_warning == false`.

### When Running in Chat-Only Browser Environments (No File/Zip Runtime)

If the current chat cannot execute Python or export `.zip` files:
1. Deliver the complete tailored 1-page ATS resume copy per company (ready to paste into Canva/Docs).
2. Also provide the ready-to-run `resumes.json` payload so Kanchan can generate the exact `.zip` in one command locally or via Claude Code / Antigravity / ChatGPT.

## 5. Output Summary

For every company processed, report concisely:
- **Company & Role** + Listing URL status (`Verified Open` / `Expired` / `Blocked`)
- **Tailored Files Created** (`<Company>/<Filename>.pdf`, 1 page verified) + Zip path
- **Matched ATS Keywords Included**
- **Skills Not Learned (Kept Off Resume)**
