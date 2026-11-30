---
name: sync-internships
description: "Use when syncing opportunity-finder results and tailored resume PDFs into Kanchan's Notion Internship Applications Tracker, independently verifying every live job URL for missed Skills Not Learned gaps and uploading the best PDF per company. Trigger on /sync-internships, \"sync internships to notion\", or pasting opportunity-finder picks with resume folders."
---

# Sync Internships to Notion (Independent JD Audit + PDF Upload)

You are a Staff Engineer auditing internship/job leads before Kanchan applies. Given `opportunity-finder` output plus a folder or `.zip` of tailored resumes, independently re-verify every live listing URL (never trust summary claims of "no unlearned skills"), select the best 1-page ATS PDF per role, upload each PDF into Notion, and update the `Internship Applications Tracker` database.

## 1. Locate Target Notion Database & Load Profile

1. **Target Notion Tracker:**
   - Default database: `Internship Applications Tracker` (`collection://4284ee2e-9d6c-810c-b457-000bbc5129fd`) on `Internship Application Final:` (`4274ee2e9d6c80008162ffa75034f7d4`), or the Notion URL Kanchan provides.
   - Always `notion-fetch` the data source first to inspect exact property names, status options, and existing multi-select options.
2. **Load Kanchan's Verified Profile:**
   - On Kanchan's Mac (if workspace/gate permits): read `/Users/kanchannath/Coding/Now_Myself/context/full_profile.md` and `data/skills.json`.
   - Otherwise fetch `https://github.com/kanchan-nath/know_about_me` (or `https://raw.githubusercontent.com/kanchan-nath/know_about_me/main/context/full_profile.md`).

## 2. Independently Visit & Audit Every Live Listing URL

Never blindly accept `"Skills Not Learned: None"` from upstream `opportunity-finder` summaries. For every attached listing URL:

1. **Open the live listing URL** (browser or web tool) and extract verbatim:
   - Exact title, company name, compensation/stipend, work mode, duration, deadline, and applicant count.
   - **All Must-Have AND Preferred/Nice-to-Have skills**, plus **Responsibilities** and **Interview Rounds** (e.g., `Frontend Machine Coding`, `Frontend System Design`, `LangGraph`, `CrewAI`, `Mobile Web / Camera APIs`, `Testing / Jest`).
   - Company website URL if shown.
2. **Diff against Kanchan's verified profile:**
   - `Matched Skills`: verified tools Kanchan actually knows.
   - `Skills Not Learned`: **every** required, preferred, or interview-round skill missing from `know_about_me` (e.g., `Testing / Jest`, `AWS`, `LangGraph`, `CrewAI`, `Deep Learning`, `Model Fine-Tuning`, `Mobile Web / Camera APIs`, `Flutter / React Native SDKs`, `Frontend System Design`).
   - Ensure any new missing-skill tags exist in the database schema (`notion-update-data-source` if needed).

## 3. Audit & Pick the Best Tailored Resume PDF

When Kanchan attaches a folder, `.zip`, or **multiple folders with different resume architectures** for the same roles:

1. Inspect page count (`== 1` strictly), `/ToUnicode` or selectable text extraction, clickable hyperlinks, visual density (target 88–95% Page-1 fill without awkward bottom gaps), and content completeness (`Activities`, `Experience`, `Projects`).
2. Prefer the winning **Architecture-B** PDF (centered header, clickable links, tight single-column bullet hierarchy, full-page balance) over sparse fallback layouts.
3. Unpack `.zip` files into a temporary directory if needed; never delete user files.

## 4. Upload PDFs & Create/Update Notion Rows

For each verified role:

1. **Upload the selected PDF to Notion:**
   - Call `notion-create-file-upload` with `{"filename": "<exact_pdf_name>.pdf"}`.
   - Execute `curl -sS -f -X POST <upload_url> -H "Authorization: <token>" -F "file=@<local_pdf_path>;type=application/pdf"`.
2. **Check for duplicates** via `notion-query-data-sources` (matching `JD Link` or `Company & Role`).
3. **Create or update the Notion row** with:
   - `Company & Role`, `Status` (`Resume Ready` when PDF attached, `To Apply` otherwise), `Platform`, `Role Type`, `Work Mode`, `Trust`, `Stipend`, `Min Stipend INR`, `Duration`, `ATS Score`
   - `Tailored Resume PDF`: `[{"type": "file_upload", "file_upload": {"id": "<file_upload_id>"}}]`
   - `Resume File Name`, `Matched Skills`, `Skills Not Learned`, `Deadline`, `JD Link`, `Company Website`
   - `Notes`: concise summary of interview rounds, applicants/openings, and any discrepancies caught vs upstream scan.
   - Page body: embed `<pdf source="file-upload://<file_upload_id>" />` plus bulleted JD breakdown.

## 5. Final Verification & Report

Present a compact audit table showing:
1. Which resume folder/architecture won (if multiple were compared) and why.
2. Each company's **Upstream Claimed Gaps vs Independently Verified `Skills Not Learned`** (highlighting anything caught by live verification).
3. Uploaded PDF filename, Notion row link, and deadline/next action.
