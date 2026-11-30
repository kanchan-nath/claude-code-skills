#!/usr/bin/env python3
"""
Deterministic Notion Tracker Sync & PDF Uploader for sync-internships.
Uses Notion REST API directly via curl (no external pip deps, avoids macOS Python SSL cert issues
and avoids MCP notion-create-pages anyOf serialization bugs).

Reads NOTION_TOKEN from environment or ~/.config/notion/token. Never stores secrets in code.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import date

DEFAULT_DB_ID = "4284ee2e9d6c8149b512fc6f820e714a"
NOTION_VERSION = "2022-06-28"
FILE_UPLOAD_VERSION = "2026-03-11"


def get_token() -> str:
    tok = os.environ.get("NOTION_TOKEN", "").strip()
    if tok:
        return tok
    token_file = os.path.expanduser("~/.config/notion/token")
    if os.path.exists(token_file):
        with open(token_file, "r", encoding="utf-8") as f:
            tok = f.read().strip()
        if tok:
            return tok
    print(
        "Error: NOTION_TOKEN env var or ~/.config/notion/token not found.\n"
        "Create a Notion Internal Integration, connect your database, and set NOTION_TOKEN.",
        file=sys.stderr,
    )
    sys.exit(1)


def curl_json(method: str, url: str, token: str, payload: dict | None = None, notion_version: str = NOTION_VERSION) -> dict:
    cmd = [
        "curl", "-sS", "-X", method, url,
        "-H", f"Authorization: Bearer {token}",
        "-H", f"Notion-Version: {notion_version}",
        "-H", "Content-Type: application/json",
    ]
    tmp_path = None
    try:
        if payload is not None:
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
                json.dump(payload, tf)
                tmp_path = tf.name
            cmd.extend(["--data-binary", f"@{tmp_path}"])

        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        if data.get("object") == "error":
            raise RuntimeError(f"Notion API error ({data.get('status')}): {data.get('message')}")
        return data
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def upload_pdf_to_notion(pdf_path: str, token: str) -> tuple[str, str]:
    filename = os.path.basename(pdf_path)
    init_resp = curl_json(
        "POST",
        "https://api.notion.com/v1/file_uploads",
        token,
        payload={
            "mode": "single_part",
            "filename": filename,
            "content_type": "application/pdf",
        },
        notion_version=FILE_UPLOAD_VERSION,
    )
    file_id = init_resp["id"]
    send_url = init_resp.get("upload_url") or f"https://api.notion.com/v1/file_uploads/{file_id}/send"

    cmd = [
        "curl", "-sS", "-X", "POST", send_url,
        "-H", f"Authorization: Bearer {token}",
        "-H", f"Notion-Version: {FILE_UPLOAD_VERSION}",
        "-F", f"file=@{pdf_path};type=application/pdf",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    send_resp = json.loads(res.stdout)
    if send_resp.get("object") == "error" or send_resp.get("status") != "uploaded":
        raise RuntimeError(f"File upload failed for {filename}: {send_resp}")
    return file_id, filename


def query_existing_rows(db_id: str, token: str) -> dict[str, str]:
    """Return map of normalized JD Link & Company+Role -> existing page_id to avoid duplicates."""
    existing = {}
    has_more = True
    cursor = None
    while has_more:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        resp = curl_json("POST", f"https://api.notion.com/v1/databases/{db_id}/query", token, payload=body)
        for page in resp.get("results", []):
            pid = page["id"]
            props = page.get("properties", {})
            jd_url = props.get("JD Link", {}).get("url")
            if jd_url:
                existing[jd_url.strip()] = pid
            title_arr = props.get("Company & Role", {}).get("title", [])
            title_txt = "".join(t.get("plain_text", "") for t in title_arr).strip()
            if title_txt:
                existing[title_txt.lower()] = pid
        has_more = resp.get("has_more", False)
        cursor = resp.get("next_cursor")
    return existing


def build_properties(item: dict, file_id: str | None, filename: str | None) -> dict:
    props = {
        "Company & Role": {"title": [{"text": {"content": item["company_role"]}}]},
    }
    if item.get("status"):
        props["Status"] = {"status": {"name": item["status"]}}
    for prop_name, key in [
        ("Platform", "platform"),
        ("Role Type", "role_type"),
        ("Work Mode", "work_mode"),
        ("Trust", "trust"),
    ]:
        if item.get(key):
            props[prop_name] = {"select": {"name": item[key]}}

    for prop_name, key in [
        ("Stipend", "stipend"),
        ("Duration", "duration"),
        ("Notes", "notes"),
    ]:
        if item.get(key):
            props[prop_name] = {"rich_text": [{"text": {"content": str(item[key])[:2000]}}]}

    if item.get("min_stipend_inr") is not None:
        props["Min Stipend INR"] = {"number": item["min_stipend_inr"]}
    if item.get("ats_score") is not None:
        props["ATS Score"] = {"number": item["ats_score"]}

    if item.get("matched_skills"):
        props["Matched Skills"] = {"multi_select": [{"name": s} for s in item["matched_skills"]]}
    if item.get("skills_not_learned"):
        props["Skills Not Learned"] = {"multi_select": [{"name": s} for s in item["skills_not_learned"]]}

    props["Date"] = {"date": {"start": item.get("date") or date.today().isoformat()}}
    for prop_name, key in [
        ("Deadline", "deadline"),
        ("Applied Date", "applied_date"),
        ("Follow-up Date", "followup_date"),
    ]:
        if item.get(key):
            props[prop_name] = {"date": {"start": item[key]}}

    if item.get("jd_link"):
        props["JD Link"] = {"url": item["jd_link"]}
    if item.get("company_website"):
        props["Company Website"] = {"url": item["company_website"]}

    if file_id and filename:
        props["Tailored Resume PDF"] = {
            "files": [{"name": filename, "type": "file_upload", "file_upload": {"id": file_id}}]
        }
        props["Resume File Name"] = {"rich_text": [{"text": {"content": filename}}]}
    elif item.get("resume_file_name"):
        props["Resume File Name"] = {"rich_text": [{"text": {"content": item["resume_file_name"]}}]}

    return props


def build_body_children(item: dict, file_id: str | None) -> list[dict]:
    blocks = []
    if file_id:
        blocks.append({
            "object": "block",
            "type": "pdf",
            "pdf": {"type": "file_upload", "file_upload": {"id": file_id}},
        })
    blocks.append({
        "object": "block",
        "type": "heading_2",
        "heading_2": {"rich_text": [{"type": "text", "text": {"content": "Verified JD Audit"}}]},
    })
    summary_lines = [
        f"Matched Skills: {', '.join(item.get('matched_skills', [])) or 'None'}",
        f"Skills Not Learned: {', '.join(item.get('skills_not_learned', [])) or 'None'}",
    ]
    if item.get("notes"):
        summary_lines.append(f"Notes: {item['notes']}")
    for line in summary_lines:
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": line[:2000]}}]},
        })
    return blocks


def main():
    parser = argparse.ArgumentParser(description="Sync internship audit entries & upload tailored PDFs to Notion.")
    parser.add_argument("--input", required=True, help="JSON file containing list of internship entries")
    parser.add_argument("--database-id", default=DEFAULT_DB_ID, help="Target Notion database UUID")
    args = parser.parse_args()

    token = get_token()
    with open(args.input, "r", encoding="utf-8") as f:
        items = json.load(f)
    if isinstance(items, dict) and "items" in items:
        items = items["items"]

    existing = query_existing_rows(args.database_id, token)
    results = []

    for item in items:
        file_id = None
        filename = None
        pdf_path = item.get("pdf_path")
        if pdf_path and os.path.exists(pdf_path):
            file_id, filename = upload_pdf_to_notion(pdf_path, token)

        props = build_properties(item, file_id, filename)
        match_id = existing.get((item.get("jd_link") or "").strip()) or existing.get(item["company_role"].strip().lower())

        if match_id:
            resp = curl_json("PATCH", f"https://api.notion.com/v1/pages/{match_id}", token, payload={"properties": props})
            action = "updated"
        else:
            payload = {
                "parent": {"database_id": args.database_id},
                "properties": props,
                "children": build_body_children(item, file_id),
            }
            resp = curl_json("POST", "https://api.notion.com/v1/pages", token, payload=payload)
            action = "created"

        results.append({
            "company_role": item["company_role"],
            "action": action,
            "page_url": resp.get("url"),
            "pdf_uploaded": filename,
            "skills_not_learned": item.get("skills_not_learned", []),
        })

    print(json.dumps({"database_id": args.database_id, "synced": results}, indent=2))


if __name__ == "__main__":
    main()
