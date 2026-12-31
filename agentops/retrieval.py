"""Read-only retrieval over synthetic runbooks; no external calls."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Runbook:
    evidence_id: str
    title: str
    text: str


RUNBOOKS = (
    Runbook("runbook:api", "API health",
            "Inspect synthetic API error rates and request latency."),
    Runbook("runbook:database", "Database latency",
            "Inspect synthetic database query duration and connection saturation."),
)


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(query: str, limit: int = 2) -> tuple[Runbook, ...]:
    """Rank positive token overlaps; break ties by stable evidence ID."""
    if limit <= 0:
        return ()
    terms = _tokens(query)
    ranked = []
    for doc in RUNBOOKS:
        score = len(terms & _tokens(f"{doc.title} {doc.text}"))
        if score:
            ranked.append((score, doc))
    ranked.sort(key=lambda item: (-item[0], item[1].evidence_id))
    return tuple(doc for _, doc in ranked[:limit])
