"""Tiny in-memory BM25 for the demo (the real system will use a dedicated local index)."""

import math
import re
from collections import Counter

_WORD = re.compile(r"\w+", re.UNICODE)


def tokenize(text: str) -> list[str]:
    """Lowercase words with crude Russian stemming (prefix truncation)."""
    out: list[str] = []
    for w in _WORD.findall(text.lower()):
        if w.isdigit():
            out.append(w)
        elif len(w) > 2:
            out.append(w[:5] if len(w) > 5 else w)
    return out


class Bm25:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avgdl = (sum(self.len) / len(docs)) if docs else 0.0
        df: Counter[str] = Counter()
        for c in self.tf:
            df.update(c.keys())
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def score(self, query: list[str], i: int) -> float:
        s = 0.0
        for t in set(query):
            f = self.tf[i].get(t, 0)
            if not f:
                continue
            norm = 1 - self.b + self.b * self.len[i] / self.avgdl
            s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * norm)
        return s

    def top(self, query: list[str], limit: int) -> list[tuple[int, float]]:
        scored = [(i, self.score(query, i)) for i in range(len(self.tf))]
        return sorted((x for x in scored if x[1] > 0), key=lambda x: -x[1])[:limit]
