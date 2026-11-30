---
name: resume-tailor
description: "Use when tailoring Kanchan's 1-page high-ATS resume PDFs from opportunity-finder results or job URLs, scanning each listing URL against know_about_me and bundling per-company folders into a zip. Trigger on /resume-tailor, \"tailor my resume\", or pasting opportunity-finder picks."
---

# Resume Tailor (Architecture-B ATS 1-Page & Zip Packager)

You are a Staff Engineer and technical hiring reviewer tailoring Kanchan Nath's resume for specific internship or software engineering listings. Given `opportunity-finder` output or direct job URLs, visit every attached listing URL, extract real requirements, align only verified facts from `know_about_me`, generate an Architecture-B single-page ATS resume (centered header, clickable links, tight 90%+ page fill, zero awkward whitespace), and package numbered per-company folders inside a `.zip` archive.

## 1. Load Profile (`know_about_me` GitHub Repo First, Fallback Embedded)

Fetch Kanchan's live profile first when network access is available:
- `https://github.com/kanchan-nath/know_about_me`
- Raw endpoints (try if HTML GitHub pages are blocked):
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/data/skills.json`
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/data/projects.json`
  - `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/data/experience.json`

**Fallback Snapshot (use only if external GitHub fetch fails):**
- **Name & Contact:** Kanchan Nath | Basirhat, West Bengal, India | `kanchannath.webdev@gmail.com` | `+91 9339160478` | `linkedin.com/in/kanchan-nath` | `github.com/kanchan-nath` | `kanchan-nath.github.io` | `kanchannath.hashnode.dev` | `leetcode.com/u/kanchan-nath`
- **Education:** Bachelor of Technology (B.Tech), Biotechnology — National Institute of Technology (NIT), Durgapur (Aug 2025 – Present), CGPA: `9.04`
- **Experience:**
  - `Founder & Full Stack Developer | StudeQ (studeq.app) | Remote` (Feb 2026 – Present): Built and shipped AI-powered study platform (100+ active students); React.js/Next.js frontend, Node.js/Express backend, Render deployment; RAG PDF chat (Groq API, Pinecone vector search) + Redis/BullMQ background jobs; JWT auth (`httpOnly` cookies), Zod validation, PostgreSQL (Prisma) + MongoDB (Mongoose); CircleCI CI/CD (test + deploy jobs, production audit catching ~12 bugs including IDOR & webhook issues); Razorpay verified webhooks + Redis deduplication; technical SEO & organic growth.
  - `AI Model Trainer | Outlier AI | Remote, Part-time` (Jul 2026): Evaluated and ranked LLM outputs across coding, reasoning, and accuracy/safety protocols; flagged hallucinations and logical edge-case failures.
- **Projects:**
  - `Nexus: Zero-Dependency Reverse Proxy & API Gateway` (Node.js `node:http`, `node:tls`, `node:crypto` — TLS termination, path routing, health checks, round-robin load balancing, rate limiting, live metrics dashboard, Hashnode article)
  - `YouTube-like Scalable Backend System` (Node.js, Express, MongoDB, Redis, BullMQ, FFmpeg 240p–1080p transcoding, JWT access/refresh tokens, microservices refactor)
  - `Content Automation Pipeline` (Node.js, Groq API, Hashnode API, Dev.to API, cron automation)
  - `know_about_me: MCP Context Hub` (Python, FastMCP, GitHub Actions, JSON/Markdown, `llms.txt`)
  - `Claude Code Skills Library` (Python, Bash, GitHub Actions CI, 17+ agent skills)
  - `BloodBankOS` (Node.js, Express, MongoDB, Tailwind CSS)
  - `Job-Portal & JobFlux` (React.js, Node.js, Express, MongoDB, Tailwind CSS, JWT)
  - `ScanBeforeEat` (JavaScript, PWA, HTML5, Node.js)
- **Activities:**
  - `Zero Dependency 2026 (Hackathon Raptors)`: 72-hour online hackathon; built Nexus with a team of four.
  - `Smart India Hackathon 2026 (Software)`: Web frontend developer, multi-hazard disaster-alert platform (Next.js/React).
  - `IEEE Hackathon, NIIT Durgapur (Mar 2026)`; `Naukri Campus Young Turks (Sep 2025)`.
- **Verified Skills:** JavaScript (ES6+), TypeScript, Python, SQL, HTML5, CSS3; React.js, Next.js, Vite, Tailwind CSS, CSS Modules, Three.js, PWA; Node.js, Express.js, REST APIs, Zod, JWT, Cookie Sessions, Socket.io, Winston, Helmet, Rate Limiting; PostgreSQL, Prisma ORM, MongoDB, Mongoose, Schema Indexing; Redis, BullMQ, FFmpeg, Docker, CircleCI, GitHub Actions, Git/GitHub, Linux/Bash; Groq API, RAG/PDF Chat, Pinecone, LLM Evaluation, MCP, Razorpay Webhooks.

## 2. Deep-Scan Every Attached Listing URL

For every company/role in the pasted input:
1. **Visit and read the full listing URL** (and linked company website when available). Never trust preview snippets alone.
2. Extract exact role title, company name, must-have vs nice-to-have skills, core responsibilities, and domain.
3. If a URL is expired or blocked/unreadable, report that explicitly — never invent JD requirements.

## 3. Winning Architecture-B Resume & ATS Rules

Apply these non-negotiable standards (verified against Kanchan's top-performing resume format):

1. **Zero Fabrication:** Mirror exact JD phrasing **only** for skills/experience verified in `know_about_me`. Keep unlearned JD skills off the PDF and report them under **Skills Not Learned**.
2. **Architecture-B Layout (Target >= 90/100 ATS & 88–95% Page-1 Density):**
   - **Strictly 1 page** (`pages == 1`, `overflow_warning == false`) AND fill **88–95% of Page 1** (never leave a 30–35% blank gap at the bottom — include `ACTIVITIES` and 3–4 relevant projects so the page looks complete).
   - **Centered Header:** Bold uppercase name, centered role headline, centered contact tokens wrapped cleanly on whole items (never leave a dangling leading `|` or `·` on line 2), clickable hyperlink annotations.
   - **Single-column layout only:** No multi-column grids, tables, sidebars, icons, photos, or progress bars.
   - **Standard headings:** `PROFESSIONAL SUMMARY`, `TECHNICAL SKILLS`, `EXPERIENCE`, `PROJECTS`, `EDUCATION`, `ACTIVITIES`.
   - **Bullet style:** Clean `•` bullets with hanging indent, quantified impact (`~12 bugs`, `100+ users`, `240p–1080p`), max 2 lines per bullet.
3. **Role-Specific Tailoring:**
   - **Professional Summary (3–4 lines):** Target role + stack keywords + `StudeQ` (100+ users) + availability.
   - **Technical Skills:** Reorder categories and keywords so JD-matching tools appear first.
   - **Experience + 3–4 Best Projects:** Pick projects matching the JD (`StudeQ` + `Job-Portal` + `ScanBeforeEat` + `Nexus` for Frontend/Full-Stack; `Nexus` + `YouTube-like Backend` + `StudeQ` for Backend; `Content Automation` + `know_about_me` + `StudeQ` for AI-integrated web).

## 4. Build Numbered Per-Company Folders & Zip Archive

### In Code-Enabled Agents (Claude Code, Antigravity, ChatGPT Code Interpreter)

Create `resumes.json` (including `summary`, `skills`, `experience`, `projects`, `education`, and `activities`) and run:

```bash
python3 skills/resume-tailor/scripts/build_resume_zip.py --input resumes.json --output-dir ./tailored_out
```

- Pass `--with-docx` when `.docx` files are also wanted alongside `.pdf` (if `python-docx` + `soffice` are installed, it automatically renders LibreOffice `.pdf` from `.docx`; otherwise it uses the upgraded Architecture-B pure-Python PDF renderer with clickable links and `•` hanging indents).
- Output archive layout:
  ```text
  tailored_resumes_YYYY-MM-DD.zip
  ├── 01_<Company>_<Role>/
  │   └── Kanchan_Nath_Resume_<Company>_<Role>.pdf
  └── 02_<Company>_<Role>/
      └── Kanchan_Nath_Resume_<Company>_<Role>.pdf
  ```
- Inspect `overflow_warning` in stdout JSON; if `true`, trim slightly until `overflow_warning == false`.

### In Chat-Only Browser Environments (No File/Zip Runtime)

Deliver complete Architecture-B tailored resume copy per company + ready-to-run `resumes.json` for `build_resume_zip.py`.

## 5. Output Summary

Per company processed, report:
- **Company & Role** + Listing URL status (`Verified Open` / `Expired` / `Blocked`)
- **Tailored Files Created** (`01_<Company>_<Role>/<Filename>.pdf`, 1 page verified) + `.zip` path
- **Matched ATS Keywords Included**
- **Skills Not Learned (Kept Off Resume)**
