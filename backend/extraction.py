import io
from typing import Tuple

from PyPDF2 import PdfReader
import docx2txt


def _extract_pdf_bytes(file_bytes: bytes) -> str:
    buffer = io.BytesIO(file_bytes)
    reader = PdfReader(buffer)
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(texts).strip()


def _extract_docx_bytes(file_bytes: bytes) -> str:
    buffer = io.BytesIO(file_bytes)
    text = docx2txt.process(buffer)  # type: ignore
    return (text or "").strip()


def _extract_txt_bytes(file_bytes: bytes) -> str:
    return file_bytes.decode(errors="ignore").strip()


def extract_text(file_name: str, file_bytes: bytes) -> Tuple[str, str]:
    """
    Extract text from uploaded contract bytes.

    Returns: (text, detected_type)
    """
    lower = file_name.lower()
    if lower.endswith(".pdf"):
        return _extract_pdf_bytes(file_bytes), "pdf"
    if lower.endswith(".docx"):
        return _extract_docx_bytes(file_bytes), "docx"
    if lower.endswith(".txt"):
        return _extract_txt_bytes(file_bytes), "txt"
    return _extract_txt_bytes(file_bytes), "unknown"
