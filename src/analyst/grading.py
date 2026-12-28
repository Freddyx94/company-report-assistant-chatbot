"""Grading by code (Stage 5): numbers, unsupported numbers and citations.

Why code and not a model: a number is right or wrong, and code checks it the same
way every time, for free. The model judge (judge.py) is used only for what needs
reading: does the answer decline, does it cover the key points, is every
explanation backed by a passage.

When a number counts as right:
- Money: within 0.1 billion (50 million either way), and for small values within 1%,
  so "USD 0.4 billion" does not count for USD 367 million. The currency must be right.
- Percentages and percentage points: within 0.05, i.e. right when rounded to 0.1.
- Counts (employees): within 0.5%.
- The sign is not checked: "a loss of USD 367 million" and "USD -367 million" both
  match -367. Whether the answer says it was a loss is a must-mention point for the judge.

Reading numbers from text is the hard part. "41.525" is 41525 in a German answer and
41.525 in an English one, so an unclear number keeps both readings and matches if
either does. Years (2024), list numbers and days of a date are skipped.
"""

from __future__ import annotations

import bisect
import json
import re
from dataclasses import dataclass
from typing import Any

from analyst.citations import cited_ids

_CITATION = re.compile(r"\[[DT]\d+\??\]")
# 34,176.5 / 34.176,5 / 41.525 / 9,6 / 12.7 / 2024
_NUMBER = re.compile(r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)")
_SCALE = re.compile(r"\s?(millions?|mn|mio\.?|millionen|m|billions?|bn|b|mrd\.?|milliarden|"
                    r"thousands?|tsd\.?|k|trillions?)(?!\w)", re.I)
_POINTS = re.compile(r"\s?(percentage points?|points?\b|pp\b|pts\b|prozentpunkte?n?\b|%-punkte?n?)", re.I)
_PERCENT = re.compile(r"\s?(%|percent\b|per cent\b|prozent\b)", re.I)
_CURRENCY = re.compile(r"(?<![A-Za-z])(USD|US\$|EUR|€|\$|US-Dollar|dollars?|euros?)(?![A-Za-z])", re.I)
_CURRENCY_BEFORE = re.compile(r"(USD|US\$|EUR|€|\$)\s?[-−–(]?\s?$", re.I)
# A currency after a number belongs to it only if no number follows: in "Geschäftsjahr 2024
# USD 88.136 Millionen" the USD belongs to 88.136, not to the year.
_CURRENCY_AFTER = re.compile(r"^\s?(USD|EUR|€|\$|US-Dollar|dollars?|euros?)(?![A-Za-z])(?!\s?[-−–(]?\s?\d)", re.I)
_BILLION_WORD = re.compile(r"(?<![A-Za-z])(billions?|bn|mrd\.?|milliarden)(?![A-Za-z])", re.I)
_MILLION_WORD = re.compile(r"(?<![A-Za-z])(millions?|mn|mio\.?|millionen)(?![A-Za-z])", re.I)
_MONTH = re.compile(r"(?<![A-Za-z])(jan|feb|mar|mär|apr|may|mai|jun|jul|aug|sep|oct|okt|nov|dec|dez)"
                    r"[a-zä]*\.?(?![A-Za-z])", re.I)

# German dates, alone or as a period: 31.12.2024 / 1.1.–31.12.2024. Without this, "1.1" and
# "31.12" were read as decimal numbers that no tool returned (found in dev-v3, C05).
_DAY_MONTH = r"(?:0?[1-9]|[12]\d|3[01])\.(?:0?[1-9]|1[0-2])\."
_DATE = re.compile(rf"(?<![\d.,])(?:{_DAY_MONTH}\s?[-–]\s?)?{_DAY_MONTH}\s?(?:19|20)\d{{2}}(?!\d|[.,]\d)")


def _scale(word: str) -> float:
    """A unit word as a factor in millions: billion 1000, million 1, thousand 0.001."""
    w = word.lower()
    if w.startswith(("milliard", "mrd", "b")):
        return 1000.0
    if w.startswith("tr"):
        return 1_000_000.0
    if w.startswith(("th", "ts", "k")):
        return 0.001
    return 1.0  # million, mn, mio, millionen, m


def _currency(word: str) -> str:
    return "EUR" if word.lower().startswith(("eur", "€")) else "USD"


@dataclass
class Token:
    """One number found in a text, with what is written around it."""

    values: list[float]  # possible readings ("41.525": 41525 and 41.525)
    scale: float | None  # unit word right after it, in millions: million 1, billion 1000, thousand 0.001
    percent: bool
    points: bool
    currency: str | None  # USD or EUR next to the number, or else in its line or table header
    context_scale: float | None  # "million"/"billion" elsewhere in the line or table header
    bare: bool  # a whole number with nothing around it: maybe a year, a list number or a day
    context: str  # the text around it, for the review file

    def money(self) -> list[float]:
        """Readings in millions, for comparing with money values."""
        if self.percent or self.points:
            return []
        scale = self.scale or self.context_scale or 1.0
        out = [v * scale for v in self.values]
        if self.scale is None:  # written out in full: 88136000000
            out += [v / 1e6 for v in self.values if v >= 1e7]
        return out

    def units(self) -> list[float]:
        """Readings as plain counts (employees): 223,000 or 223 thousand."""
        if self.percent or self.points:
            return []
        return [v * self.scale * 1e6 if self.scale else v for v in self.values]


def readings(s: str) -> list[float]:
    """All sensible values of a written number, in English and German formats."""
    if "," in s and "." in s:  # the last separator is the decimal one
        decimal = "," if s.rfind(",") > s.rfind(".") else "."
        group = "." if decimal == "," else ","
        return [float(s.replace(group, "").replace(decimal, "."))]
    for sep in (",", "."):
        if sep in s:
            if re.fullmatch(rf"\d{{1,3}}(\{sep}\d{{3}})+", s):
                grouped = float(s.replace(sep, ""))
                # "1,234,567" can only be grouping; "41.525" or "1,425" can be either.
                return [grouped] if s.count(sep) > 1 else [grouped, float(s.replace(sep, "."))]
            return [float(s.replace(sep, "."))]  # "9,6" or "12.7"
    return [float(s)]


def _table_header(lines: list[str], i: int) -> str:
    """The first row of the Markdown table that line i belongs to ('' if none)."""
    if not lines[i].lstrip().startswith("|"):
        return ""
    while i > 0 and lines[i - 1].lstrip().startswith("|"):
        i -= 1
    return lines[i]


def _nearest_currency(line: str, position: int) -> str | None:
    found = [(abs(m.start() - position), _currency(m.group(1))) for m in _CURRENCY.finditer(line)]
    return min(found)[1] if found else None


def _only_currency(text: str) -> str | None:
    found = {_currency(m.group(1)) for m in _CURRENCY.finditer(text)}
    return found.pop() if len(found) == 1 else None


def _scale_word(text: str) -> float | None:
    has_billion, has_million = bool(_BILLION_WORD.search(text)), bool(_MILLION_WORD.search(text))
    if has_billion != has_million:
        return 1000.0 if has_billion else 1.0
    return None


def numbers_in(text: str) -> list[Token]:
    """Every number in a text, except those inside citation ids and names like 10-K or Item 1A."""
    text = _CITATION.sub(" ", text)
    lines = text.split("\n")
    whole_currency = _only_currency(text)
    tokens = []
    for i, line in enumerate(lines):
        header = _table_header(lines, i)
        dates = [d.span() for d in _DATE.finditer(line)]
        for m in _NUMBER.finditer(line):
            if any(start <= m.start() < end for start, end in dates):
                continue
            after = line[m.end():]
            scale_match = _SCALE.match(after)
            if (after[:1].isalpha() and not scale_match) or re.match(r"[-–][A-Za-z]\b", after):
                continue  # 1A, 3rd, 10-K, 20-F
            scale = _scale(scale_match.group(1)) if scale_match else None
            rest = after[scale_match.end():] if scale_match else after
            points = bool(_POINTS.match(rest))
            percent = not points and bool(_PERCENT.match(rest))
            before = line[max(0, m.start() - 8):m.start()]
            adjacent = _CURRENCY_BEFORE.search(before) or _CURRENCY_AFTER.match(rest)
            currency = _currency(adjacent.group(1)) if adjacent else (
                _nearest_currency(line, m.start()) or _only_currency(header) or whole_currency)
            s = m.group(1)
            bare = s.isdigit() and scale is None and not percent and not points and not adjacent
            if bare:
                value = int(s)
                around = line[max(0, m.start() - 12):m.end() + 12]
                if 1990 <= value <= 2039 or value <= 12 or (value <= 31 and _MONTH.search(around)):
                    continue  # a year, a small count or list number, a day of a date
            tokens.append(Token(
                values=readings(s), scale=scale, percent=percent, points=points, currency=currency,
                context_scale=None if scale else (_scale_word(line) or _scale_word(header)),
                bare=bare, context=line[max(0, m.start() - 30):m.end() + 30].strip(),
            ))
    return tokens


# ---------- expected numbers ----------

def money_tolerance(expected: float) -> float:
    return max(0.5, min(50.0, 0.01 * abs(expected)))


def _close(values: list[float], expected: float, tolerance: float) -> bool:
    return any(abs(abs(v) - abs(expected)) <= tolerance + 1e-9 for v in values)


def _readings_for(token: Token, kind: str) -> list[float]:
    """The values a token can stand for, read as the kind of number we look for."""
    if kind == "money":
        return token.money()
    if kind == "count":
        return token.units()
    # percent or points: marked as such, or a plain number without currency or unit
    if token.percent or token.points or (token.currency is None and token.scale is None):
        return token.values
    return []


def _matches(token: Token, n: dict) -> bool:
    kind, e = n["kind"], n["value"]
    values = _readings_for(token, kind)
    if kind == "money":
        return _close(values, e, money_tolerance(e))
    if kind == "count":
        return _close(values, e, 0.005 * abs(e))
    # also_accept: a figure as the report itself rounds it ("78%"), only when written exactly so
    return _close(values, e, 0.05) or any(_close(values, a, 0.0) for a in n.get("also_accept", []))


def _nearest(tokens: list[Token], n: dict) -> dict | None:
    """The closest number of the same kind in the answer, for the review file only.

    Without it, a wrong value ("EUR 34.4 billion" for 34,176 million) and a value the
    answer never gives both show as "not found", and the hand check cannot tell them apart.
    It changes no grade.
    """
    best = None
    for t in tokens:
        for v in _readings_for(t, n["kind"]):
            off = abs(abs(v) - abs(n["value"]))
            if best is None or off < best[0]:
                best = (off, t)
    if best is None:
        return None
    off, t = best
    if n["kind"] in ("percent", "points"):  # far away is another number, not a wrong version of this one
        return {"context": t.context, "off": f"{off:.2f} points off"} if off <= 5 else None
    share = off / abs(n["value"]) if n["value"] else 1.0
    return {"context": t.context, "off": f"{100 * share:.1f}% off"} if share <= 0.5 else None


def grade_numbers(answer: str, expected: list[dict]) -> list[dict]:
    """For each expected number: correct, wrong_currency or missing, with what was found."""
    tokens = numbers_in(answer)
    out = []
    for n in expected:
        hits = [t for t in tokens if _matches(t, n)]
        good = [t for t in hits if n["kind"] != "money" or t.currency == n["currency"]]
        status = "correct" if good else "wrong_currency" if hits else "missing"
        found = (good or hits)[0].context if (good or hits) else None
        out.append({"name": n["name"], "expected": n["display"], "required": n["required"],
                    "status": status, "found": found,
                    "nearest": _nearest(tokens, n) if status == "missing" else None})
    return out


# ---------- numbers no tool returned ----------

def _support(texts: list[str]) -> list[float]:
    """Every number in the tool results (and the question), as written and in millions."""
    values = set()
    for text in texts:
        for t in numbers_in(text):
            for v in t.values:
                values.add(abs(v))
                if t.scale:
                    values.add(abs(v * t.scale))
    return sorted(values)


def _supported(candidates: list[float], support: list[float]) -> bool:
    for a in candidates:
        a = abs(a)
        lo = bisect.bisect_left(support, a - 50.0)
        hi = bisect.bisect_right(support, a + 50.0)
        if any(abs(a - s) <= max(0.05, min(50.0, 0.01 * s)) + 1e-9 for s in support[lo:hi]):
            return True
    return False


def unsupported_numbers(answer: str, tool_texts: list[str]) -> list[str]:
    """Numbers in the answer that appear in no tool result, not even rounded.

    The system prompt says every number comes from a tool result and every growth
    rate or margin from the calculator. A number that matches nothing usually means
    arithmetic done in the model's head, or a figure from memory. The check is
    lenient (within 1%, or 0.05 for small numbers), so a coincidental match can hide
    one; it does not flag too many.
    """
    support = _support(tool_texts)
    out = []
    for t in numbers_in(answer):
        if t.percent or t.points:
            candidates = t.values
        else:
            candidates = list(t.values) + t.money()
        if not _supported(candidates, support):
            out.append(t.context)
    return out


# ---------- citations ----------

def sources_from_steps(steps: list[Any], ticker_of: dict[str, str]) -> dict[str, dict]:
    """What each source id in a trace points to: a database value or a report section."""
    out: dict[str, dict] = {}
    for s in steps:
        if s.kind != "tool" or s.is_error:
            continue
        data = json.loads(s.output)
        facts = [data] if s.name == "get_metric" and data.get("found") else data.get("rows", [])
        for f in facts:
            out[f["source_id"]] = {"kind": "data", "ref": f"{f['ticker']}.{f['metric']}.{f['fiscal_year']}"}
        for p in data.get("results", []) if s.name == "search_reports" else []:
            out[p["source_id"]] = {"kind": "text", "ticker": ticker_of.get(p["company"]),
                                   "fiscal_year": p["fiscal_year"], "section": p["section"]}
    return out


def grade_citations(answer: str, question: dict, sources: dict[str, dict], unknown: list[str]) -> dict:
    """Does the answer cite the database values and report sections it should?

    Only for questions that expect an answer. A calculated number must cite the
    values it was calculated from (the system prompt asks for that), so both count.
    """
    if question["expect"] != "answer":
        return {"ok": None, "unknown": unknown}
    cited = [sources[i] for i in cited_ids(answer) if i in sources]
    cited_refs = {c["ref"] for c in cited if c["kind"] == "data"}
    refs = sorted({r["ref"] for n in question["numbers"] if n["required"] and n["origin"] == "database"
                   for r in n["refs"]})
    missing_refs = [r for r in refs if r not in cited_refs]

    def cites(s: dict) -> bool:
        return any(c["kind"] == "text" and c["ticker"] == s["ticker"] and c["fiscal_year"] == s["fiscal_year"]
                   and (c["section"] == s["section"] or c["section"].startswith(s["section"] + " "))
                   for c in cited)

    missing_sections = [s["label"] for s in question["sources"] if not cites(s)]
    return {"ok": not unknown and not missing_refs and not missing_sections, "unknown": unknown,
            "data_expected": len(refs), "data_missing": missing_refs,
            "sections_expected": len(question["sources"]), "sections_missing": missing_sections}
