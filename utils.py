from typing import List, Dict
import re
from docx import Document as DocxDocument
from pypdf import PdfReader

LEGAL_HEADING_RE = re.compile(r"^(section|sec\.|article|clause|schedule|annexure)\s+([\w\.\-]+)", re.I)

def load_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def load_docx(path: str) -> str:
    doc = DocxDocument(path)
    return "\n".join(p.text for p in doc.paragraphs)

def load_pdf(path: str) -> str:
    reader = PdfReader(path)
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            texts.append("")
    return "\n".join(texts)

def detect_sections(text: str) -> List[Dict]:
    """Very light section detector by common legal headings; returns list of {id, title, start, end}."""
    lines = text.splitlines()
    sections = []
    current = {"id": "preamble", "title": "Preamble", "start": 0, "end": 0}
    offset = 0
    for line in lines:
        m = LEGAL_HEADING_RE.match(line.strip())
        if m:
            # close previous
            current["end"] = offset
            if current["end"] > current["start"]:
                sections.append(current)
            sec_id = f"{m.group(1).title()} {m.group(2)}"
            current = {"id": sec_id, "title": sec_id, "start": offset, "end": offset}
        offset += len(line) + 1
    # close last
    current["end"] = len(text)
    if current["end"] > current["start"]:
        sections.append(current)
    return sections

def slice_by_spans(text: str, spans: List[Dict]) -> List[Dict]:
    chunks = []
    for s in spans:
        chunks.append({
            "section_id": s["id"],
            "title": s["title"],
            "text": text[s["start"]:s["end"]].strip()
        })
    return chunks