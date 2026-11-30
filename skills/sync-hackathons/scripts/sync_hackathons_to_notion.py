#!/usr/bin/env python3
"""
Deterministic Notion Hackathon Sync for sync-hackathons.
Uses Notion REST API directly via curl (reads NOTION_TOKEN from env or ~/.config/notion/token).
Deduplicates by Hackathon URL or Hackathon & Organizer title and writes Gemini-Desktop-ready
structured properties + full rules/judging/idea page body blocks.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import date

DEFAULT_DB_ID = "4284ee2e9d6c81a089e3e81a7ec14333"
NOTION_VERSION = "2022-06-28"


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
        "Create a Notion Internal Integration, connect your Hackathons Tracker database, and set NOTION_TOKEN.",
        file=sys.stderr,
    )
    sys.exit(1)


def curl_json(method: str, url: str, token: str, payload: dict | None = None) -> dict:
    cmd = [
        "curl", "-sS", "-X", method, url,
        "-H", f"Authorization: Bearer {token}",
        "-H", f"Notion-Version: {NOTION_VERSION}",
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


def query_existing_rows(db_id: str, token: str) -> dict[str, str]:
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
            h_url = props.get("Hackathon URL", {}).get("url")
            if h_url:
                existing[h_url.strip()] = pid
            title_arr = props.get("Hackathon & Organizer", {}).get("title", [])
            title_txt = "".join(t.get("plain_text", "") for t in title_arr).strip()
            if title_txt:
                existing[title_txt.lower()] = pid
        has_more = resp.get("has_more", False)
        cursor = resp.get("next_cursor")
    return existing


def build_properties(item: dict) -> dict:
    props = {
        "Date": {"date": {"start": item.get("date") or date.today().isoformat()}},
        "Hackathon & Organizer": {"title": [{"text": {"content": item["hackathon_organizer"]}}]},
    }
    if item.get("status"):
        props["Status"] = {"status": {"name": item["status"]}}
    for prop_name, key in [
        ("Platform", "platform"),
        ("Mode", "mode"),
        ("Entry", "entry"),
        ("Certificate", "certificate"),
    ]:
        if item.get(key):
            props[prop_name] = {"select": {"name": item[key]}}

    for prop_name, key in [
        ("Team / Solo", "team_solo"),
        ("Prize / Perks", "prize_perks"),
        ("Track / Theme", "track_theme"),
        ("Judging Criteria", "judging_criteria"),
        ("Rules Summary", "rules_summary"),
        ("Winning Idea", "winning_idea"),
        ("Video / Content Hook", "video_hook"),
        ("Notes", "notes"),
    ]:
        if item.get(key):
            props[prop_name] = {"rich_text": [{"text": {"content": str(item[key])[:2000]}}]}

    if item.get("deadline"):
        props["Deadline"] = {"date": {"start": item["deadline"]}}

    if item.get("tech_stack"):
        props["Tech Stack"] = {"multi_select": [{"name": s} for s in item["tech_stack"]]}
    if item.get("skills_not_learned"):
        props["Skills Not Learned"] = {"multi_select": [{"name": s} for s in item["skills_not_learned"]]}

    for prop_name, key in [
        ("Hackathon URL", "hackathon_url"),
        ("Organizer Website", "organizer_website"),
        ("GitHub / Demo URL", "github_demo_url"),
    ]:
        if item.get(key):
            props[prop_name] = {"url": item[key]}

    return props


def make_heading(text: str) -> dict:
    return {
        "object": "block",
        "type": "heading_2",
        "heading_2": {"rich_text": [{"type": "text", "text": {"content": text}}]},
    }


def make_bullet(text: str) -> dict:
    return {
        "object": "block",
        "type": "bulleted_list_item",
        "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": text[:2000]}}]},
    }


def build_body_children(item: dict) -> list[dict]:
    blocks = [make_heading("Hackathon Brief (For Gemini Desktop /hackathon-winner)")]
    for label, key in [
        ("Hackathon URL", "hackathon_url"),
        ("Mode / Entry / Team", "meta_line"),
        ("Certificate", "certificate_detail"),
        ("Prize / Perks", "prize_perks"),
        ("Rounds & Timeline", "rounds_timeline"),
        ("Themes / Problem Statements", "track_theme"),
        ("Judging Criteria", "judging_criteria"),
        ("Hard Rules & Constraints", "rules_summary"),
        ("Skills Not Learned", "skills_not_learned_line"),
        ("Notes / Caveats", "notes"),
    ]:
        val = item.get(key)
        if val:
            blocks.append(make_bullet(f"{label}: {val}"))

    if item.get("compliance_checklist"):
        blocks.append(make_heading("Rules Compliance Checklist"))
        for chk in item["compliance_checklist"]:
            blocks.append({
                "object": "block",
                "type": "to_do",
                "to_do": {"rich_text": [{"type": "text", "text": {"content": chk[:2000]}}], "checked": False},
            })
    return blocks


def main():
    parser = argparse.ArgumentParser(description="Sync audited hackathons into Notion Hackathons Tracker.")
    parser.add_argument("--input", required=True, help="JSON file with list of hackathon entries")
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
        props = build_properties(item)
        match_id = existing.get((item.get("hackathon_url") or "").strip()) or existing.get(
            item["hackathon_organizer"].strip().lower()
        )
        if match_id:
            resp = curl_json("PATCH", f"https://api.notion.com/v1/pages/{match_id}", token, payload={"properties": props})
            action = "updated"
        else:
            payload = {
                "parent": {"database_id": args.database_id},
                "properties": props,
                "children": build_body_children(item),
            }
            resp = curl_json("POST", "https://api.notion.com/v1/pages", token, payload=payload)
            action = "created"

        results.append({
            "hackathon_organizer": item["hackathon_organizer"],
            "action": action,
            "page_url": resp.get("url"),
            "certificate": item.get("certificate"),
            "deadline": item.get("deadline"),
        })

    print(json.dumps({"database_id": args.database_id, "synced": results}, indent=2))


if __name__ == "__main__":
    main()
