from typing import List, Dict, Any

RISK_WEIGHTS = {"High": 1.0, "Medium": 0.5, "Low": 0.0}


def compute_overall_risk_score(analyses: List[Dict[str, Any]]) -> int:
    if not analyses:
        return 0
    weighted = sum(RISK_WEIGHTS.get(x.get("risk_level", "Low"), 0.0) for x in analyses)
    avg = weighted / len(analyses)
    score = int(round(avg * 100))
    return max(0, min(100, score))


def summarize_risk_counts(analyses: List[Dict[str, Any]]) -> Dict[str, int]:
    counts = {"High": 0, "Medium": 0, "Low": 0}
    for x in analyses:
        lvl = x.get("risk_level", "Low")
        if lvl in counts:
            counts[lvl] += 1
    return counts
