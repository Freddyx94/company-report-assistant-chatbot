"""Source ids for citations, and a check that an answer cites only real sources.

Why ids: each value from the database and each report passage a tool returns
gets a short id, D1, D2, ... for data and T1, T2, ... for text. The model cites
them in its answer ("EUR 34,176 million [D1]"), and the app lists what each id
points to (filing, fiscal year, section, link). Code can then check every
citation: an id the tools never returned means the model made a source up.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_CITATION = re.compile(r"\[([DT]\d+)\]")


@dataclass
class Source:
    id: str  # "D3" or "T7"
    kind: str  # "data" (a reported value) or "text" (a report passage)
    label: str  # what it is, e.g. "SAP · 20-F · FY2024 · Revenue"
    url: str  # the filing on sec.gov
    detail: str  # the value with its source tag, or the start of the passage


@dataclass
class SourceRegistry:
    """All sources returned in one conversation, so ids stay the same across questions."""

    sources: dict[str, Source] = field(default_factory=dict)
    _by_key: dict[str, str] = field(default_factory=dict)
    _counts: dict[str, int] = field(default_factory=lambda: {"D": 0, "T": 0})

    def add(self, kind: str, key: str, label: str, url: str, detail: str) -> str:
        """Register a source and return its id; the same fact or passage keeps its first id."""
        if key in self._by_key:
            return self._by_key[key]
        prefix = "D" if kind == "data" else "T"
        self._counts[prefix] += 1
        source_id = f"{prefix}{self._counts[prefix]}"
        self.sources[source_id] = Source(source_id, kind, label, url, detail)
        self._by_key[key] = source_id
        return source_id


def cited_ids(answer: str) -> list[str]:
    """The source ids cited in an answer, in order of first appearance."""
    return list(dict.fromkeys(_CITATION.findall(answer)))


def check_citations(answer: str, registry: SourceRegistry) -> tuple[list[Source], list[str]]:
    """(sources the answer cites, cited ids that no tool returned)."""
    ids = cited_ids(answer)
    return ([registry.sources[i] for i in ids if i in registry.sources],
            [i for i in ids if i not in registry.sources])
