"""Cut report sections into chunks: pieces of about 300 words that can be searched and cited.

Why chunks: a section has ~10,000 words, but a question is usually answered by
one or two paragraphs. Small pieces can be compared with the question one by
one, and the best few handed to the language model.

How:
- Cut along the report's own subheadings where possible, so a chunk is about
  one topic. A subheading starts a new chunk once the current one has at least
  `min_words`, so short subsections are kept together instead of becoming tiny chunks.
- No chunk is longer than `max_words`. When a chunk has to be cut in the middle
  of a topic, the next one repeats its last `overlap_words` words, so a sentence
  cut at the border is still whole in one of them.
- Every chunk keeps its labels (company, form, fiscal year, section, subheading,
  link), so a search result can always be cited.
"""

from __future__ import annotations

import re

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def is_subheading(line: str) -> bool:
    """A short title line such as "Subscription Revenue Backlog" or "Strategic Risks".

    Table rows (with " | "), bullets, sentences ending in punctuation and lines
    starting with a lowercase letter, a bracket or a digit are not titles.
    """
    words = line.split()
    return (
        0 < len(words) <= 12
        and " | " not in line
        and line[0].isupper()
        and not line.startswith("•")
        and line[-1] not in ".,;:"
    )


Unit = tuple[str, bool, bool]  # (text, starts a new line, is a subheading)


def _units(text: str, max_words: int) -> list[Unit]:
    """Split a section into small units: one sentence, one table row or one subheading.

    Chunks are packed from whole units, so a chunk border never falls inside a
    sentence. A "sentence" longer than max_words (rare: long lists without full
    stops) is cut into pieces.
    """
    units: list[Unit] = []
    for line in text.split("\n"):
        if is_subheading(line):
            units.append((line, True, True))
            continue
        parts = [line] if " | " in line else _SENTENCE_END.split(line)
        first = True
        for part in parts:
            words = part.split()
            for i in range(0, len(words), max_words):
                units.append((" ".join(words[i:i + max_words]), first, False))
                first = False
    return units


def _join(units: list[Unit]) -> str:
    """Units back to text: sentences of one paragraph on one line, paragraphs on new lines."""
    text = ""
    for unit_text, new_line, _ in units:
        if text:
            text += "\n" if new_line else " "
        text += unit_text
    return text


def _n_words(units: list[Unit]) -> int:
    return sum(len(u[0].split()) for u in units)


def chunk_section(section: dict, max_words: int, overlap_words: int, min_words: int) -> list[dict]:
    """All chunks of one section (a dict from data/processed/sections.jsonl)."""
    packed: list[tuple[str, list[Unit]]] = []  # (subheading, units) per finished chunk
    current: list[Unit] = []
    n_repeated = 0  # how many units at the start of `current` repeat the chunk before
    subheading = chunk_subheading = ""

    def new_words() -> int:
        return _n_words(current[n_repeated:])

    def close(with_overlap: bool) -> None:
        """Finish the current chunk; optionally start the next one with its last sentences."""
        nonlocal current, n_repeated, chunk_subheading
        packed.append((chunk_subheading, current))
        keep: list[Unit] = []
        if with_overlap:
            for unit in reversed(current):
                if _n_words(keep) + len(unit[0].split()) > overlap_words:
                    break
                keep.insert(0, unit)
        current, n_repeated = keep, len(keep)
        chunk_subheading = subheading

    for unit in _units(section["text"], max_words):
        if unit[2]:  # a subheading: a new topic starts
            subheading = unit[0]
            if new_words() >= min_words:
                close(with_overlap=False)
            elif new_words() == 0:
                current, n_repeated = [], 0  # repeated words from another topic are not needed
            if not current:
                chunk_subheading = subheading
        elif new_words() > 0 and _n_words(current) + len(unit[0].split()) > max_words:
            close(with_overlap=True)
        current.append(unit)

    if new_words() > 0:
        if packed and new_words() < min_words:
            # A short last piece joins the chunk before it (which may then pass max_words a little).
            heading, units = packed.pop()
            current, chunk_subheading = units + current[n_repeated:], heading
        close(with_overlap=False)
    texts = [(heading, _join(units)) for heading, units in packed]

    labels = {k: section[k] for k in ("ticker", "company", "cik", "form", "fiscal_year", "fiscal_year_end",
                                      "filing_date", "accession_number", "url", "section_id", "section_name")}
    slug = section["section_id"].replace("Item ", "item").replace(".", "")
    return [
        {"chunk_id": f"{section['ticker']}-{section['fiscal_year']}-{slug}-{i:03d}", **labels,
         "subheading": heading, "n_words": len(text.split()), "text": text}
        for i, (heading, text) in enumerate(texts)
    ]


def chunk_header(chunk: dict) -> str:
    """A one-line label put in front of the chunk text for searching.

    Why: the text of a risk factor rarely names the company or the year; with
    the label, "Workday 2024 AI risks" can match on all three.
    """
    title = f": {chunk['subheading']}" if chunk["subheading"] else ""
    return (f"{chunk['company']} {chunk['form']} fiscal year {chunk['fiscal_year']}, "
            f"{chunk['section_id']} {chunk['section_name']}{title}")
