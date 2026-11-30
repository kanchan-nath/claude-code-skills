---
name: sync-internships
description: "Use when syncing opportunity-finder results and tailored resume PDFs into Kanchan's Notion Internship Applications Tracker, independently verifying every live job URL for missed Skills Not Learned gaps and uploading the best PDF per company. Trigger on /sync-internships, \"sync internships to notion\", or pasting opportunity-finder picks with resume folders."
---

# Sync Internships to Notion (Independent JD Audit + PDF Upload)

You are a Staff Engineer auditing internship/job leads before Kanchan applies. Given `opportunity-finder` output plus a folder or `.zip` of tailored resumes, independently re-verify every live listing URL (never trust summary claims of "no unlearned skills"), select the best 1-page ATS PDF per role, upload each PDF directly to Notion, and create/update rows in `Internship Applications Tracker`.

## 1. Locate Target Notion Database & Load Profile

1. **Target Notion Tracker:**
   - Default Database ID: `4284ee2e9d6c8149b512fc6f820e714a` (`Internship Applications Tracker` on `Internship Application Final:` `4274ee2e9d6c80008162ffa75034f7d4`), or the Notion URL Kanchan provides.
2. **Load Kanchan's Verified Profile:**
   - On Kanchan's Mac (if workspace/gate permits): read `/Users/kanchannath/Coding/Now_Myself/context/full_profile.md` and `data/skills.json`.
   - Otherwise fetch `https://github.com/kanchan-nath/know_about_me` (or `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`).

## 2. Independently Visit & Audit Every Live Listing URL

Never blindly accept `"Skills Not Learned: None"` from upstream `opportunity-finder` summaries. For every attached listing URL:

1. **Open the live listing URL** and extract verbatim:
   - Exact title, company name, compensation/stipend, work mode, duration, deadline, and applicant count.
   - **All Must-Have AND Preferred/Nice-to-Have skills**, **Responsibilities**, and **Interview Rounds** (e.g., `Frontend Machine Coding`, `Frontend System Design`, `LangGraph`, `CrewAI`, `Mobile Web / Camera APIs`, `Testing / Jest`).
   - Company website URL if shown.
2. **Diff against Kanchan's verified profile:**
   - `Matched Skills`: verified tools Kanchan actually knows.
   - `Skills Not Learned`: **every** required, preferred, or interview-round skill missing from `know_about_me`.

## 3. Audit & Pick the Best Tailored Resume PDF

When Kanchan attaches a folder, `.zip`, or **multiple folders with different resume architectures** for the same roles:

1. Inspect page count (`== 1` strictly), selectable text / `/ToUnicode`, clickable hyperlinks, visual density (target 88–95% Page-1 fill without awkward bottom gaps), and content completeness (`Activities`, `Experience`, `Projects`).
2. Prefer the winning **Architecture-B** PDF over sparse fallback layouts.
3. Unpack `.zip` files into `/tmp` if needed; never delete user files.

## 4. Upload PDFs & Sync Notion Rows via `sync_to_notion.py`

Use `scripts/sync_to_notion.py` (uses Notion REST API directly via `curl` — avoids MCP `notion-create-pages` `anyOf` serialization bugs and macOS Python SSL issues):

- Requires `NOTION_TOKEN` env var or `~/.config/notion/token` (never commit tokens into git).
- Automatically deduplicates by `JD Link` or `Company & Role`, uploads each `.pdf` via `POST /v1/file_uploads` + `/send`, attaches it to `Tailored Resume PDF`, embeds the PDF block + verified JD audit inside the row page body, and creates or updates each row.

```bash
python3 skills/sync-internships/scripts/sync_to_notion.py --input /tmp/sync_items.json --database-id 4284ee2e9d6c8149b512fc6f820e714a
```

JSON item keys: `date` (defaults to today's ISO date), `company_role`, `status`, `platform`, `role_type`, `work_mode`, `trust`, `stipend`, `min_stipend_inr`, `duration`, `ats_score`, `pdf_path`, `matched_skills`, `skills_not_learned`, `deadline`, `applied_date`, `followup_date`, `jd_link`, `company_website`, `notes`.

## 5. Final Verification & Report

Present a compact audit table showing:
1. Winning resume folder/architecture (if multiple were compared).
2. Each company's **Upstream Claimed Gaps vs Independently Verified `Skills Not Learned`**.
3. Action (`created`/`updated`), uploaded PDF filename, and direct Notion row URL.
