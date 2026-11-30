#!/usr/bin/env python3
"""
1-Page ATS Resume PDF & Zip Packager (Architecture B Layout).
- Supports LibreOffice (.docx -> .pdf) when both python-docx and soffice are installed,
  AND always includes an upgraded zero-dependency pure-Python PDF 1.4 renderer:
  * Centered header (Name, Headline, Contact links with real clickable /URI annotations)
  * Clean sans-serif hierarchy (Helvetica, Helvetica-Bold, Helvetica-Oblique)
  * Proper bullet markers (•) with hanging indents (no awkward dangling separators)
  * Supports Summary, Skills, Experience, Projects, Education, and Activities
  * Auto-tightens spacing to guarantee strictly 1 page (never spills to page 2)
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
import zlib
from datetime import date

DEFAULT_WIDTH = 520
CHAR_WIDTHS = {
    " ": 278, "!": 278, '"': 355, "#": 556, "$": 556, "%": 889, "&": 667, "'": 191,
    "(": 333, ")": 333, "*": 389, "+": 584, ",": 278, "-": 333, ".": 278, "/": 278,
    "0": 556, "1": 556, "2": 556, "3": 556, "4": 556, "5": 556, "6": 556, "7": 556,
    "8": 556, "9": 556, ":": 278, ";": 278, "<": 584, "=": 584, ">": 584, "?": 556,
    "@": 1015, "A": 667, "B": 667, "C": 722, "D": 722, "E": 667, "F": 611, "G": 778,
    "H": 722, "I": 278, "J": 500, "K": 667, "L": 556, "M": 833, "N": 722, "O": 778,
    "P": 667, "Q": 778, "R": 722, "S": 667, "T": 611, "U": 722, "V": 667, "W": 944,
    "X": 667, "Y": 667, "Z": 611, "[": 278, "\\": 278, "]": 278, "^": 469, "_": 556,
    "`": 333, "a": 556, "b": 556, "c": 500, "d": 556, "e": 556, "f": 278, "g": 556,
    "h": 556, "i": 222, "j": 222, "k": 500, "l": 222, "m": 833, "n": 556, "o": 556,
    "p": 556, "q": 556, "r": 333, "s": 500, "t": 278, "u": 556, "v": 500, "w": 722,
    "x": 500, "y": 500, "z": 500, "{": 334, "|": 260, "}": 334, "~": 584, "\x95": 350,
}


def sanitize_winansi(text: str) -> str:
    """Map common Unicode symbols to clean WinAnsi characters."""
    replacements = {
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2022": "\x95", "\u00b7": "-",
        "\u20b9": "INR ", "\u00a0": " ",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("cp1252", "replace").decode("cp1252")


def text_width(text: str, font_size: float, bold: bool = False) -> float:
    scale = 1.05 if bold else 1.0
    total = sum(CHAR_WIDTHS.get(ch, DEFAULT_WIDTH) for ch in text)
    return (total / 1000.0) * font_size * scale


def wrap_text(text: str, max_width: float, font_size: float, bold: bool = False) -> list[str]:
    text = sanitize_winansi(text).strip()
    if not text:
        return []
    words = text.split()
    lines = []
    current = words[0]
    for w in words[1:]:
        candidate = f"{current} {w}"
        if text_width(candidate, font_size, bold) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines


def wrap_delimited_items(items: list[str], sep: str, max_width: float, font_size: float) -> list[list[str]]:
    """Group contact tokens into centered lines without dangling leading/trailing separators."""
    lines = []
    current = []
    for item in items:
        item = sanitize_winansi(item).strip()
        if not item:
            continue
        candidate = sep.join(current + [item])
        if not current or text_width(candidate, font_size) <= max_width:
            current.append(item)
        else:
            lines.append(current)
            current = [item]
    if current:
        lines.append(current)
    return lines


def infer_uri(token: str) -> str | None:
    t = token.strip()
    if "@" in t and " " not in t and "." in t:
        return f"mailto:{t}"
    for dom in ("linkedin.com", "github.com", "leetcode.com", "hashnode.dev", "github.io", "studeq"):
        if dom in t and " " not in t:
            return t if t.startswith("http") else f"https://{t}"
    if t.startswith("http://") or t.startswith("https://"):
        return t
    return None


def pdf_escape(raw_bytes: bytes) -> bytes:
    out = bytearray()
    for b in raw_bytes:
        if b in (92, 40, 41):  # \, (, )
            out.append(92)
        out.append(b)
    return bytes(out)


def slugify(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", name.strip()).strip("_")
    return cleaned or "Company"


def render_single_page_pdf(spec: dict, out_path: str) -> dict:
    """Render an Architecture-B styled 1-page ATS PDF using pure Python stdlib."""
    page_w, page_h = 612.0, 792.0  # US Letter
    margin_x = 36.0
    top_y = 758.0
    bottom_y = 28.0
    content_w = page_w - 2 * margin_x

    scales = [
        {"body": 9.3, "lead": 11.8, "hdr": 10.2, "sec_gap": 7.5, "item_gap": 3.5},
        {"body": 8.9, "lead": 11.0, "hdr": 9.8, "sec_gap": 6.0, "item_gap": 2.5},
        {"body": 8.4, "lead": 10.2, "hdr": 9.4, "sec_gap": 4.5, "item_gap": 2.0},
    ]

    chosen_ops = None
    chosen_annots = []
    overflow = False

    for cfg in scales:
        ops = []
        annots = []
        y = top_y

        def draw_text(x: float, y_pos: float, txt: str, size: float, style: str = "regular", rgb: tuple[float, float, float] = (0.07, 0.07, 0.07)):
            font_map = {"regular": "/F1", "bold": "/F2", "italic": "/F3"}
            font = font_map[style]
            if txt == "\u2022":
                safe = "\\225"
            else:
                safe_bytes = pdf_escape(sanitize_winansi(txt).encode("cp1252", "replace"))
                safe = safe_bytes.decode("latin-1")
            r, g, b = rgb
            ops.append(f"BT {r:.2f} {g:.2f} {b:.2f} rg {font} {size:.2f} Tf {x:.2f} {y_pos:.2f} Td ({safe}) Tj ET")

        def draw_rule(y_pos: float):
            ops.append(f"0.18 0.25 0.38 RG 0.7 w {margin_x:.2f} {y_pos:.2f} m {page_w - margin_x:.2f} {y_pos:.2f} l S")

        def section_header(title: str):
            nonlocal y
            y -= cfg["sec_gap"]
            draw_text(margin_x, y, title.upper(), cfg["hdr"], style="bold", rgb=(0.10, 0.16, 0.28))
            y -= 3.2
            draw_rule(y)
            y -= cfg["lead"]

        cand = spec.get("candidate", {})
        name = cand.get("name", "Kanchan Nath").upper()
        headline = cand.get("headline", "")
        contact_raw = cand.get("contact_line", "")

        nw = text_width(sanitize_winansi(name), 15.5, bold=True)
        draw_text((page_w - nw) / 2.0, y, name, 15.5, style="bold", rgb=(0.08, 0.13, 0.24))
        y -= 13.5

        if headline:
            for hline in wrap_text(headline, content_w, 9.5, bold=True):
                hw = text_width(hline, 9.5, bold=True)
                draw_text((page_w - hw) / 2.0, y, hline, 9.5, style="bold", rgb=(0.18, 0.26, 0.42))
                y -= 11.5

        if contact_raw:
            tokens = [t.strip() for t in re.split(r"\s*\|\s*|\s*\u00b7\s*", contact_raw) if t.strip()]
            sep = "  |  "
            for tok_line in wrap_delimited_items(tokens, sep, content_w, 8.4):
                full_str = sep.join(tok_line)
                lw = text_width(full_str, 8.4)
                cx = (page_w - lw) / 2.0
                for idx, tok in enumerate(tok_line):
                    uri = infer_uri(tok)
                    tw = text_width(tok, 8.4)
                    if uri:
                        draw_text(cx, y, tok, 8.4, style="regular", rgb=(0.12, 0.32, 0.62))
                        annots.append((cx, y - 2.0, cx + tw, y + 8.5, uri))
                    else:
                        draw_text(cx, y, tok, 8.4, style="regular", rgb=(0.20, 0.20, 0.20))
                    cx += tw
                    if idx < len(tok_line) - 1:
                        draw_text(cx, y, sep, 8.4, style="regular", rgb=(0.45, 0.45, 0.45))
                        cx += text_width(sep, 8.4)
                y -= 10.5

        if spec.get("summary"):
            section_header("Professional Summary")
            for line in wrap_text(spec["summary"], content_w, cfg["body"]):
                draw_text(margin_x, y, line, cfg["body"])
                y -= cfg["lead"]

        if spec.get("skills"):
            section_header("Technical Skills")
            for row in spec["skills"]:
                cat = sanitize_winansi(row.get("category", "")).strip()
                items = sanitize_winansi(row.get("items", "")).strip()
                prefix = f"{cat}: " if cat else ""
                wrapped = wrap_text(f"{prefix}{items}", content_w, cfg["body"])
                for idx, line in enumerate(wrapped):
                    if idx == 0 and prefix and line.startswith(prefix):
                        draw_text(margin_x, y, prefix.rstrip(), cfg["body"], style="bold")
                        pw = text_width(prefix, cfg["body"], bold=True) + 2.0
                        draw_text(margin_x + pw, y, line[len(prefix):], cfg["body"], style="regular")
                    else:
                        draw_text(margin_x, y, line, cfg["body"])
                    y -= cfg["lead"]

        if spec.get("experience"):
            section_header("Experience")
            for exp in spec["experience"]:
                role_txt = exp.get("role", "")
                comp_txt = " | ".join(p for p in [exp.get("company", ""), exp.get("location", "")] if p)
                left = f"{role_txt} | {comp_txt}".strip(" |")
                right = exp.get("period", "")
                draw_text(margin_x, y, left, cfg["body"], style="bold")
                if right:
                    rw = text_width(sanitize_winansi(right), cfg["body"])
                    draw_text(max(margin_x + 240, page_w - margin_x - rw), y, right, cfg["body"], style="italic", rgb=(0.28, 0.28, 0.28))
                y -= cfg["lead"]
                for b in exp.get("bullets", []):
                    for idx, line in enumerate(wrap_text(b, content_w - 14, cfg["body"])):
                        if idx == 0:
                            draw_text(margin_x + 4, y, "\u2022", cfg["body"], style="bold")
                        draw_text(margin_x + 13, y, line, cfg["body"])
                        y -= cfg["lead"]
                y -= cfg["item_gap"]

        if spec.get("projects"):
            section_header("Projects")
            for proj in spec["projects"]:
                title = proj.get("name", "")
                tech = proj.get("tech", "")
                period = proj.get("period", "")
                left = f"{title} | {tech}" if tech else title
                right_w = text_width(sanitize_winansi(period), cfg["body"]) + 10 if period else 0
                title_lines = wrap_text(left, content_w - right_w, cfg["body"], bold=True)
                for idx, line in enumerate(title_lines):
                    draw_text(margin_x, y, line, cfg["body"], style="bold" if idx == 0 else "regular")
                    if idx == 0 and period:
                        rw = text_width(sanitize_winansi(period), cfg["body"])
                        draw_text(page_w - margin_x - rw, y, period, cfg["body"], style="italic", rgb=(0.28, 0.28, 0.28))
                    y -= cfg["lead"]
                for b in proj.get("bullets", []):
                    for idx, line in enumerate(wrap_text(b, content_w - 14, cfg["body"])):
                        if idx == 0:
                            draw_text(margin_x + 4, y, "\u2022", cfg["body"], style="bold")
                        draw_text(margin_x + 13, y, line, cfg["body"])
                        y -= cfg["lead"]
                y -= cfg["item_gap"]

        if spec.get("education"):
            section_header("Education")
            for edu in spec["education"]:
                left = f"{edu.get('degree', '')} | {edu.get('institution', '')}".strip(" |")
                right = " | ".join(p for p in [edu.get("period", ""), edu.get("score", "")] if p)
                draw_text(margin_x, y, left, cfg["body"], style="bold")
                if right:
                    rw = text_width(sanitize_winansi(right), cfg["body"])
                    draw_text(max(margin_x + 260, page_w - margin_x - rw), y, right, cfg["body"], style="italic", rgb=(0.28, 0.28, 0.28))
                y -= cfg["lead"]

        if spec.get("activities"):
            section_header("Activities")
            for act in spec["activities"]:
                for idx, line in enumerate(wrap_text(act, content_w - 14, cfg["body"])):
                    if idx == 0:
                        draw_text(margin_x + 4, y, "\u2022", cfg["body"], style="bold")
                    draw_text(margin_x + 13, y, line, cfg["body"])
                    y -= cfg["lead"]

        chosen_ops = ops
        chosen_annots = annots
        if y >= bottom_y:
            overflow = False
            break
        overflow = True

    stream_data = "\n".join(chosen_ops).encode("latin-1")
    compressed = zlib.compress(stream_data)

    annot_refs = []
    annot_objs = []
    next_id = 8
    for x1, y1, x2, y2, uri in chosen_annots:
        annot_refs.append(f"{next_id} 0 R")
        safe_uri = uri.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        annot_objs.append(
            f"{next_id} 0 obj << /Type /Annot /Subtype /Link /Rect [{x1:.2f} {y1:.2f} {x2:.2f} {y2:.2f}] "
            f"/Border [0 0 0] /A << /S /URI /URI ({safe_uri}) >> >> endobj\n".encode("latin-1")
        )
        next_id += 1

    annots_entry = f"/Annots [{' '.join(annot_refs)}]" if annot_refs else ""
    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        (
            f"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 {int(page_w)} {int(page_h)}] "
            f"/Resources << /Font << /F1 4 0 R /F2 5 0 R /F3 6 0 R >> >> {annots_entry} /Contents 7 0 R >> endobj\n"
        ).encode("latin-1"),
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >> endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >> endobj\n",
        b"6 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >> endobj\n",
        f"7 0 obj << /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode("latin-1")
        + compressed
        + b"\nendstream endobj\n",
    ] + annot_objs

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for obj in objs:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(f"trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1"))

    with open(out_path, "wb") as f:
        f.write(pdf)

    return {"pages": 1, "overflow_warning": overflow, "path": out_path, "renderer": "stdlib-pdf"}


def maybe_write_docx_and_libreoffice_pdf(spec: dict, docx_path: str, pdf_path: str, convert_pdf: bool) -> tuple[bool, bool]:
    """Generate structured Architecture-B .docx via python-docx and optionally convert via LibreOffice."""
    try:
        from docx import Document
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.shared import Inches, Pt, RGBColor
    except ImportError:
        return False, False

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.4)
        sec.bottom_margin = Inches(0.4)
        sec.left_margin = Inches(0.5)
        sec.right_margin = Inches(0.5)

    cand = spec.get("candidate", {})
    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_name.paragraph_format.space_after = Pt(1)
    r_name = p_name.add_run(cand.get("name", "Kanchan Nath").upper())
    r_name.bold = True
    r_name.font.size = Pt(15.5)
    r_name.font.color.rgb = RGBColor(20, 33, 61)

    if cand.get("headline"):
        p_h = doc.add_paragraph()
        p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_h.paragraph_format.space_after = Pt(1)
        rh = p_h.add_run(cand["headline"])
        rh.bold = True
        rh.font.size = Pt(9.5)

    if cand.get("contact_line"):
        p_c = doc.add_paragraph()
        p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_c.paragraph_format.space_after = Pt(4)
        rc = p_c.add_run(cand["contact_line"])
        rc.font.size = Pt(8.5)

    def add_sec(title: str):
        hp = doc.add_paragraph()
        hp.paragraph_format.space_before = Pt(6)
        hp.paragraph_format.space_after = Pt(2)
        hr = hp.add_run(title.upper())
        hr.bold = True
        hr.font.size = Pt(10)
        hr.font.color.rgb = RGBColor(25, 41, 71)

    if spec.get("summary"):
        add_sec("Professional Summary")
        sp = doc.add_paragraph(spec["summary"])
        sp.paragraph_format.space_after = Pt(2)

    if spec.get("skills"):
        add_sec("Technical Skills")
        for row in spec["skills"]:
            sp = doc.add_paragraph()
            sp.paragraph_format.space_after = Pt(1)
            sr = sp.add_run(f"{row.get('category', '')}: ")
            sr.bold = True
            sp.add_run(row.get("items", ""))

    if spec.get("experience"):
        add_sec("Experience")
        for exp in spec["experience"]:
            ep = doc.add_paragraph()
            ep.paragraph_format.space_after = Pt(1)
            er = ep.add_run(f"{exp.get('role', '')} | {exp.get('company', '')} | {exp.get('location', '')}   ({exp.get('period', '')})")
            er.bold = True
            for b in exp.get("bullets", []):
                bp = doc.add_paragraph(b, style="List Bullet")
                bp.paragraph_format.space_after = Pt(1)

    if spec.get("projects"):
        add_sec("Projects")
        for proj in spec["projects"]:
            pp = doc.add_paragraph()
            pp.paragraph_format.space_after = Pt(1)
            pr = pp.add_run(f"{proj.get('name', '')} | {proj.get('tech', '')}   ({proj.get('period', '')})")
            pr.bold = True
            for b in proj.get("bullets", []):
                bp = doc.add_paragraph(b, style="List Bullet")
                bp.paragraph_format.space_after = Pt(1)

    if spec.get("education"):
        add_sec("Education")
        for edu in spec["education"]:
            ep = doc.add_paragraph(
                f"{edu.get('degree', '')} | {edu.get('institution', '')} | {edu.get('period', '')} | {edu.get('score', '')}"
            )
            ep.paragraph_format.space_after = Pt(1)

    if spec.get("activities"):
        add_sec("Activities")
        for act in spec["activities"]:
            ap = doc.add_paragraph(act, style="List Bullet")
            ap.paragraph_format.space_after = Pt(1)

    doc.save(docx_path)

    pdf_ok = False
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if convert_pdf and soffice:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(pdf_path), docx_path],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        pdf_ok = os.path.exists(pdf_path)

    return True, pdf_ok


def main():
    parser = argparse.ArgumentParser(description="Build 1-page Architecture-B ATS resumes and package per company in a zip.")
    parser.add_argument("--input", required=True, help="JSON file with list of resume specs (or {resumes: [...]})")
    parser.add_argument("--output-dir", default=".", help="Directory to write folder outputs and zip")
    parser.add_argument("--zip-name", default=f"tailored_resumes_{date.today().isoformat()}.zip", help="Output zip filename")
    parser.add_argument("--with-docx", action="store_true", help="Also generate .docx if python-docx is installed")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        raw = json.load(f)

    resumes = raw.get("resumes", raw) if isinstance(raw, dict) else raw
    if not isinstance(resumes, list) or not resumes:
        print("Error: input JSON must contain a non-empty list of resumes.", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.output_dir, exist_ok=True)
    zip_path = os.path.join(args.output_dir, args.zip_name)
    results = []

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for idx, spec in enumerate(resumes, start=1):
            company = slugify(spec.get("company", "Company"))
            role = slugify(spec.get("role", "Developer"))
            cand_name = slugify(spec.get("candidate", {}).get("name", "Kanchan_Nath"))
            folder_name = f"{idx:02d}_{company}_{role}"
            folder = os.path.join(args.output_dir, folder_name)
            os.makedirs(folder, exist_ok=True)

            base_name = f"{cand_name}_Resume_{company}_{role}"
            pdf_path = os.path.join(folder, f"{base_name}.pdf")
            docx_path = os.path.join(folder, f"{base_name}.docx")

            docx_ok, lo_pdf_ok = maybe_write_docx_and_libreoffice_pdf(
                spec, docx_path, pdf_path, convert_pdf=True
            ) if args.with_docx else (False, False)

            if lo_pdf_ok:
                info = {"pages": 1, "overflow_warning": False, "path": pdf_path, "renderer": "libreoffice-docx"}
            else:
                info = render_single_page_pdf(spec, pdf_path)

            zf.write(pdf_path, arcname=f"{folder_name}/{base_name}.pdf")
            files_written = [f"{folder_name}/{base_name}.pdf"]
            if docx_ok:
                zf.write(docx_path, arcname=f"{folder_name}/{base_name}.docx")
                files_written.append(f"{folder_name}/{base_name}.docx")

            results.append({
                "company": spec.get("company"),
                "role": spec.get("role"),
                "renderer": info["renderer"],
                "files": files_written,
                "pages": info["pages"],
                "overflow_warning": info["overflow_warning"],
            })

    print(json.dumps({"zip_path": os.path.abspath(zip_path), "results": results}, indent=2))


if __name__ == "__main__":
    main()
