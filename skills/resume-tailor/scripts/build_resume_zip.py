#!/usr/bin/env python3
"""
Zero-dependency 1-Page ATS Resume PDF & Zip Packager.
Generates clean, single-column, selectable-text PDFs (PDF 1.4 Type1 Helvetica)
organized into per-company folders inside a single .zip archive.
Optionally generates .docx alongside .pdf when python-docx is installed and --with-docx is passed.
"""

import argparse
import json
import os
import re
import sys
import zipfile
import zlib
from datetime import date

# Approximate Helvetica character widths (in 1/1000 em) for accurate wrapping without external libs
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
    "x": 500, "y": 500, "z": 500, "{": 334, "|": 260, "}": 334, "~": 584,
}


def sanitize_ascii(text: str) -> str:
    """Replace common Unicode punctuation with clean ASCII equivalents for WinAnsi PDF."""
    replacements = {
        "\u2013": "-", "\u2014": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2022": "-", "\u00b7": "|",
        "\u20b9": "INR ", "\u00a0": " ",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", "replace").decode("latin-1")


def text_width(text: str, font_size: float, bold: bool = False) -> float:
    scale = 1.05 if bold else 1.0
    total = sum(CHAR_WIDTHS.get(ch, DEFAULT_WIDTH) for ch in text)
    return (total / 1000.0) * font_size * scale


def wrap_text(text: str, max_width: float, font_size: float, bold: bool = False) -> list[str]:
    text = sanitize_ascii(text).strip()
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


def pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def slugify(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", name.strip()).strip("_")
    return cleaned or "Company"


def render_single_page_pdf(spec: dict, out_path: str) -> dict:
    """Render a 1-page ATS PDF. Auto-tightens spacing slightly if needed to stay strictly 1 page."""
    page_w, page_h = 612.0, 792.0  # US Letter
    margin_x = 36.0
    top_y = 756.0
    bottom_y = 32.0
    content_w = page_w - 2 * margin_x

    # Try normal scale first, then compact scale if needed to guarantee 1 page
    scales = [
        {"body": 9.5, "lead": 12.2, "hdr": 10.5, "sec_gap": 8.0, "item_gap": 4.0},
        {"body": 9.0, "lead": 11.2, "hdr": 10.0, "sec_gap": 6.0, "item_gap": 3.0},
        {"body": 8.5, "lead": 10.4, "hdr": 9.5, "sec_gap": 4.5, "item_gap": 2.0},
    ]

    chosen_ops = None
    overflow = False

    for cfg in scales:
        ops = []
        y = top_y

        def draw_text(x: float, y_pos: float, txt: str, size: float, bold: bool = False):
            font = "/F2" if bold else "/F1"
            safe = pdf_escape(sanitize_ascii(txt))
            ops.append(f"BT {font} {size:.2f} Tf {x:.2f} {y_pos:.2f} Td ({safe}) Tj ET")

        def draw_rule(y_pos: float):
            ops.append(f"0.6 w {margin_x:.2f} {y_pos:.2f} m {page_w - margin_x:.2f} {y_pos:.2f} l S")

        def section_header(title: str):
            nonlocal y
            y -= cfg["sec_gap"]
            draw_text(margin_x, y, title.upper(), cfg["hdr"], bold=True)
            y -= 3.5
            draw_rule(y)
            y -= cfg["lead"]

        cand = spec.get("candidate", {})
        name = cand.get("name", "Kanchan Nath")
        headline = cand.get("headline", "")
        contact = cand.get("contact_line", "")

        draw_text(margin_x, y, name, 16.0, bold=True)
        y -= 15.0
        if headline:
            draw_text(margin_x, y, headline, 9.8, bold=False)
            y -= 12.0
        if contact:
            for line in wrap_text(contact, content_w, 8.6):
                draw_text(margin_x, y, line, 8.6)
                y -= 10.5

        if spec.get("summary"):
            section_header("Summary")
            for line in wrap_text(spec["summary"], content_w, cfg["body"]):
                draw_text(margin_x, y, line, cfg["body"])
                y -= cfg["lead"]

        if spec.get("skills"):
            section_header("Skills")
            for row in spec["skills"]:
                cat = sanitize_ascii(row.get("category", "")).strip()
                items = sanitize_ascii(row.get("items", "")).strip()
                prefix = f"{cat}: " if cat else ""
                full_line = f"{prefix}{items}"
                wrapped = wrap_text(full_line, content_w, cfg["body"])
                for idx, line in enumerate(wrapped):
                    if idx == 0 and prefix and line.startswith(prefix):
                        draw_text(margin_x, y, prefix, cfg["body"], bold=True)
                        pw = text_width(prefix, cfg["body"], bold=True)
                        draw_text(margin_x + pw, y, line[len(prefix):], cfg["body"], bold=False)
                    else:
                        draw_text(margin_x, y, line, cfg["body"])
                    y -= cfg["lead"]

        if spec.get("experience"):
            section_header("Experience")
            for exp in spec["experience"]:
                left = f"{exp.get('role', '')} | {exp.get('company', '')}".strip(" |")
                right = " | ".join(p for p in [exp.get("period", ""), exp.get("location", "")] if p)
                draw_text(margin_x, y, left, cfg["body"], bold=True)
                if right:
                    rw = text_width(sanitize_ascii(right), cfg["body"], bold=False)
                    draw_text(max(margin_x + 220, page_w - margin_x - rw), y, right, cfg["body"])
                y -= cfg["lead"]
                for b in exp.get("bullets", []):
                    for idx, line in enumerate(wrap_text(b, content_w - 12, cfg["body"])):
                        prefix = "- " if idx == 0 else "  "
                        draw_text(margin_x + 4, y, f"{prefix}{line}", cfg["body"])
                        y -= cfg["lead"]
                y -= cfg["item_gap"]

        if spec.get("projects"):
            section_header("Projects")
            for proj in spec["projects"]:
                title = proj.get("name", "")
                tech = proj.get("tech", "")
                header_txt = f"{title} ({tech})" if tech else title
                for idx, line in enumerate(wrap_text(header_txt, content_w, cfg["body"], bold=True)):
                    draw_text(margin_x, y, line, cfg["body"], bold=(idx == 0))
                    y -= cfg["lead"]
                for b in proj.get("bullets", []):
                    for idx, line in enumerate(wrap_text(b, content_w - 12, cfg["body"])):
                        prefix = "- " if idx == 0 else "  "
                        draw_text(margin_x + 4, y, f"{prefix}{line}", cfg["body"])
                        y -= cfg["lead"]
                y -= cfg["item_gap"]

        if spec.get("education"):
            section_header("Education")
            for edu in spec["education"]:
                left = f"{edu.get('degree', '')} - {edu.get('institution', '')}".strip(" -")
                right = " | ".join(p for p in [edu.get("period", ""), edu.get("score", "")] if p)
                draw_text(margin_x, y, left, cfg["body"], bold=True)
                if right:
                    rw = text_width(sanitize_ascii(right), cfg["body"], bold=False)
                    draw_text(max(margin_x + 260, page_w - margin_x - rw), y, right, cfg["body"])
                y -= cfg["lead"]

        chosen_ops = ops
        if y >= bottom_y:
            overflow = False
            break
        overflow = True

    stream_data = "\n".join(chosen_ops).encode("latin-1")
    compressed = zlib.compress(stream_data)

    objs = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        (
            f"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 {int(page_w)} {int(page_h)}] "
            f"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >> endobj\n"
        ).encode("latin-1"),
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >> endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >> endobj\n",
        f"6 0 obj << /Length {len(compressed)} /Filter /FlateDecode >>\nstream\n".encode("latin-1")
        + compressed
        + b"\nendstream endobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for obj in objs:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(
        f"trailer << /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )

    with open(out_path, "wb") as f:
        f.write(pdf)

    return {"pages": 1, "overflow_warning": overflow, "path": out_path}


def maybe_write_docx(spec: dict, out_path: str) -> bool:
    try:
        from docx import Document
        from docx.shared import Inches, Pt
    except ImportError:
        return False

    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.45)
        sec.bottom_margin = Inches(0.45)
        sec.left_margin = Inches(0.55)
        sec.right_margin = Inches(0.55)

    cand = spec.get("candidate", {})
    p = doc.add_paragraph()
    r = p.add_run(cand.get("name", "Kanchan Nath"))
    r.bold = True
    r.font.size = Pt(15)
    if cand.get("headline"):
        doc.add_paragraph(cand["headline"])
    if cand.get("contact_line"):
        doc.add_paragraph(cand["contact_line"])

    if spec.get("summary"):
        doc.add_heading("SUMMARY", level=2)
        doc.add_paragraph(spec["summary"])

    if spec.get("skills"):
        doc.add_heading("SKILLS", level=2)
        for row in spec["skills"]:
            sp = doc.add_paragraph()
            sr = sp.add_run(f"{row.get('category', '')}: ")
            sr.bold = True
            sp.add_run(row.get("items", ""))

    if spec.get("experience"):
        doc.add_heading("EXPERIENCE", level=2)
        for exp in spec["experience"]:
            ep = doc.add_paragraph()
            er = ep.add_run(f"{exp.get('role', '')} | {exp.get('company', '')} ({exp.get('period', '')})")
            er.bold = True
            for b in exp.get("bullets", []):
                doc.add_paragraph(b, style="List Bullet")

    if spec.get("projects"):
        doc.add_heading("PROJECTS", level=2)
        for proj in spec["projects"]:
            pp = doc.add_paragraph()
            pr = pp.add_run(f"{proj.get('name', '')} ({proj.get('tech', '')})")
            pr.bold = True
            for b in proj.get("bullets", []):
                doc.add_paragraph(b, style="List Bullet")

    if spec.get("education"):
        doc.add_heading("EDUCATION", level=2)
        for edu in spec["education"]:
            doc.add_paragraph(
                f"{edu.get('degree', '')} - {edu.get('institution', '')} | {edu.get('period', '')} | {edu.get('score', '')}"
            )

    doc.save(out_path)
    return True


def main():
    parser = argparse.ArgumentParser(description="Build 1-page ATS resumes and package per company in a zip.")
    parser.add_argument("--input", required=True, help="JSON file with list of resume specs (or {resumes: [...]})")
    parser.add_argument("--output-dir", default=".", help="Directory to write folder outputs and zip")
    parser.add_argument("--zip-name", default=f"tailored_resumes_{date.today().isoformat()}.zip", help="Output zip filename")
    parser.add_argument("--with-docx", action="store_true", help="Also generate .docx if python-docx is available")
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
        for spec in resumes:
            company = slugify(spec.get("company", "Company"))
            role = slugify(spec.get("role", "Developer"))
            cand_name = slugify(spec.get("candidate", {}).get("name", "Kanchan_Nath"))
            folder = os.path.join(args.output_dir, company)
            os.makedirs(folder, exist_ok=True)

            base_name = f"{cand_name}_{company}_{role}"
            pdf_path = os.path.join(folder, f"{base_name}.pdf")
            info = render_single_page_pdf(spec, pdf_path)
            zf.write(pdf_path, arcname=f"{company}/{base_name}.pdf")

            files_written = [f"{company}/{base_name}.pdf"]
            if args.with_docx:
                docx_path = os.path.join(folder, f"{base_name}.docx")
                if maybe_write_docx(spec, docx_path):
                    zf.write(docx_path, arcname=f"{company}/{base_name}.docx")
                    files_written.append(f"{company}/{base_name}.docx")

            results.append({
                "company": spec.get("company"),
                "role": spec.get("role"),
                "files": files_written,
                "pages": info["pages"],
                "overflow_warning": info["overflow_warning"],
            })

    print(json.dumps({"zip_path": os.path.abspath(zip_path), "results": results}, indent=2))


if __name__ == "__main__":
    main()
