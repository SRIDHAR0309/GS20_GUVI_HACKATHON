from typing import List, Dict, Any, Optional
import random
import requests

RISK_LEVELS = ["High", "Medium", "Low"]


def mock_llm_analyze_clauses(clauses: List[str]) -> List[Dict[str, Any]]:
    random.seed(42)
    results: List[Dict[str, Any]] = []
    for idx, clause in enumerate(clauses, start=1):
        lvl = random.choices(RISK_LEVELS, weights=[0.2, 0.5, 0.3], k=1)[0]
        explanation = (
            f"This clause may pose {lvl.lower()} risk due to obligations, liability, or vague terms."
        )
        rewrite = (
            "Replace with clearer obligations, explicit limits of liability, and termination rights."
        )
        results.append(
            {
                "clause_id": idx,
                "text": clause,
                "risk_level": lvl,
                "explanation": explanation,
                "suggested_rewrite": rewrite,
            }
        )
    return results
import os

_ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")


# Claude (Anthropic) chat integration
_ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
_ANTHROPIC_MODEL = "claude-3-5-sonnet-20240620"


def chat_with_claude(user_query: str, context: str, system_prompt: Optional[str] = None) -> Optional[str]:
    try:
        headers = {
            "x-api-key": _ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        sys_prompt = system_prompt or (
            "You are a helpful legal assistant. Answer in short, simple English. "
            "Use only the provided context. If unsure, say you are unsure."
        )
        payload = {
            "model": _ANTHROPIC_MODEL,
            "max_tokens": 512,
            "system": sys_prompt,
            "messages": [
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {user_query}"}
            ],
        }
        resp = requests.post(_ANTHROPIC_URL, json=payload, headers=headers, timeout=30)
        if resp.status_code != 200:
            return None
        data = resp.json()
        # Anthropic messages API returns content as a list of blocks; extract text
        blocks = data.get("content", [])
        parts: List[str] = []
        for b in blocks:
            if isinstance(b, dict) and b.get("type") == "text":
                parts.append(b.get("text", ""))
            elif isinstance(b, str):
                parts.append(b)
        return "\n".join(p for p in parts if p).strip() or None
    except Exception:
        return None
