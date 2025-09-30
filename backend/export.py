import json
from io import BytesIO
from typing import Dict, Any
from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas


def to_json(payload: Dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)


def to_pdf_report(payload: Dict[str, Any]) -> bytes:
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=LETTER)
    width, height = LETTER

    title = "Contract Risk Analysis Report"
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, height - 50, title)

    y = height - 80
    c.setFont("Helvetica", 10)

    def draw_line(text: str):
        nonlocal y
        for segment in split_text(text, 90):
            if y < 60:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = height - 50
            c.drawString(40, y, segment)
            y -= 14

    overall = payload.get("overall_risk_score", 0)
    counts = payload.get("risk_counts", {})
    draw_line(f"Overall Risk Score: {overall}")
    draw_line(f"Risk Counts: High={counts.get('High',0)}, Medium={counts.get('Medium',0)}, Low={counts.get('Low',0)}")
    y -= 10

    clauses = payload.get("clauses", [])
    for item in clauses:
        draw_line(f"Clause {item.get('clause_id')}: {truncate(item.get('text',''), 120)}")
        draw_line(f" - Risk: {item.get('risk_level')}")
        draw_line(f" - Explanation: {truncate(item.get('explanation',''), 200)}")
        draw_line(f" - Suggested Rewrite: {truncate(item.get('suggested_rewrite',''), 200)}")
        y -= 6

    c.save()
    return buf.getvalue()


def split_text(text: str, max_width: int):
    words = text.split()
    line = []
    length = 0
    for w in words:
        if length + len(w) + (1 if line else 0) > max_width:
            yield " ".join(line)
            line = [w]
            length = len(w)
        else:
            line.append(w)
            length += len(w) + (1 if line else 0)
    if line:
        yield " ".join(line)


def truncate(text: str, max_len: int) -> str:
    text = text or ""
    return text if len(text) <= max_len else text[: max_len - 3] + "..."
