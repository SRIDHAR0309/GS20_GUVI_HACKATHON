import re
from typing import List, Dict, Any

try:
    import spacy  # type: ignore
    spacy_error = None
except Exception as exc:  # pragma: no cover
    spacy_error = exc
    spacy = None  # type: ignore


_CLAUSE_HEADINGS = re.compile(r"\b(section|clause|article)\s+\d+[\.:]?\s*", re.IGNORECASE)
_BULLET_START = re.compile(r"^\s*([\-\*•\u2022]|\([a-zA-Z0-9]+\)|\d+\.|\d+\))\s+")


def normalize_whitespace(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"\u00A0", " ", text)
    text = re.sub(r"\t+", " ", text)
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_into_clauses(text: str) -> List[str]:
    """Heuristic clause splitter using headings, double newlines, and bullets."""
    if not text:
        return []
    segments = re.split(r"(\n\n+|\r\n\r\n+|\f)", text)
    chunks: List[str] = []
    buffer: List[str] = []
    for seg in segments:
        if not seg.strip():
            if buffer:
                chunks.append(" ".join(buffer).strip())
                buffer = []
            continue
        if _CLAUSE_HEADINGS.search(seg) or _BULLET_START.search(seg):
            if buffer:
                chunks.append(" ".join(buffer).strip())
                buffer = []
            chunks.append(seg.strip())
        else:
            buffer.append(seg.strip())
    if buffer:
        chunks.append(" ".join(buffer).strip())

    refined: List[str] = []
    if spacy is not None:
        try:
            try:
                nlp = spacy.load("en_core_web_sm")
            except Exception:
                nlp = spacy.blank("en")
                nlp.add_pipe("sentencizer")
            doc = nlp("\n\n".join(chunks))
            for sent in doc.sents:
                clean = sent.text.strip()
                if len(clean) > 20:
                    refined.append(clean)
        except Exception:
            refined = [c for c in chunks if len(c) > 20]
    else:
        refined = [c for c in chunks if len(c) > 20]

    seen = set()
    ordered: List[str] = []
    for c in refined:
        k = re.sub(r"\s+", " ", c)
        if k not in seen:
            seen.add(k)
            ordered.append(c)
    return ordered[:200]


def preprocess_contract(text: str) -> Dict[str, Any]:
    clean = normalize_whitespace(text)
    clauses = split_into_clauses(clean)
    return {"clean_text": clean, "clauses": clauses}
