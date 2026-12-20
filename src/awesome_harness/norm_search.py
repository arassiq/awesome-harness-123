"""Lexical ranking for optional discovery. This never selects required policy."""

import math
import re
from collections import Counter
from collections.abc import Sequence

from awesome_harness.norms import Norm

_WORDS = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    [
        "a",
        "an",
        "the",
        "and",
        "or",
        "to",
        "of",
        "on",
        "in",
        "is",
        "are",
        "be",
        "as",
        "at",
        "by",
        "it",
        "i",
        "for",
        "from",
        "with",
        "if",
        "when",
        "how",
        "my",
        "our",
        "do",
        "does",
        "can",
        "we",
        "that",
        "this",
        "after",
        "but",
        "have",
        "has",
    ]
)


def _words(value: str) -> list[str]:
    return [w for w in _WORDS.findall(value.casefold()) if w not in _STOP]


def rank_norms(visible: Sequence[Norm], query: str) -> list[Norm]:
    """BM25 over visible cards; stable ID breaks ties. Return no zero-overlap hits."""
    terms = set(_words(query))
    if not terms or not visible:
        return []
    docs = [
        Counter(
            _words(
                " ".join(
                    (n.id, n.title, *n.scope.areas, *(section.content for section in n.sections))
                )
            )
        )
        for n in visible
    ]
    lengths = [d.total() for d in docs]
    average = sum(lengths) / len(docs) or 1
    idf = {}
    for term in sorted(terms):
        df = sum(term in doc for doc in docs)
        if df:
            idf[term] = math.log1p((len(docs) - df + 0.5) / (df + 0.5))
    ranked = []
    for norm, counts, length in zip(visible, docs, lengths, strict=True):
        scale = 1.2 * (0.25 + 0.75 * length / average)
        score = sum(weight * counts[t] * 2.2 / (counts[t] + scale) for t, weight in idf.items())
        if score > 0:
            ranked.append((-score, norm.id, norm))
    return [n for _, _, n in sorted(ranked, key=lambda row: row[:2])]
