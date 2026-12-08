"""Turn an annual report (HTML) into clean text lines.

Why not just strip the tags: an annual report is a web page with layout
(paragraphs, tables), hidden XBRL data, page numbers and "Table of Contents"
links on every page. To search the text later we want readable lines:
one paragraph or one table row per line, nothing hidden, no page furniture.

Python's built-in HTMLParser is enough here: since about 2020 these reports are
inline XBRL, a strict form of HTML where every tag is closed.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser

# Tags that start a new line (paragraph-like blocks).
_BLOCK_TAGS = {"p", "div", "br", "li", "ul", "ol", "table", "h1", "h2", "h3", "h4", "h5", "h6",
               "section", "hr", "center", "blockquote"}
# Tags with no closing tag in plain HTML; they must not change the nesting count.
_VOID_TAGS = {"br", "img", "hr", "meta", "link", "input", "col", "area", "base", "wbr", "source"}
# Never visible: the page head, scripts, and the hidden XBRL header.
_SKIP_TAGS = {"head", "script", "style", "ix:header"}

_SPACES = re.compile(r"\s+")


def _clean(text: str) -> str:
    """One line of text: non-breaking spaces to spaces, invisible zero-width spaces
    removed (some reports fill empty table cells with them), runs of spaces to one."""
    return _SPACES.sub(" ", text.replace("\xa0", " ").replace("​", "")).strip()


class _TextCollector(HTMLParser):
    """Collect visible text as lines; table rows become 'cell | cell | cell'."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)  # turns &amp; &#8217; etc. into characters
        self.lines: list[str] = []
        self._line: list[str] = []
        self._row: list[str] | None = None  # cells of the table row being read
        self._cell: list[str] | None = None  # text of the table cell being read
        self._skip_depth = 0  # > 0 while inside something invisible

    def _end_line(self) -> None:
        text = _clean("".join(self._line))
        if text:
            self.lines.append(text)
        self._line = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._skip_depth:
            if tag not in _VOID_TAGS:
                self._skip_depth += 1
            return
        style = (dict(attrs).get("style") or "").replace(" ", "").lower()
        if tag in _SKIP_TAGS or "display:none" in style:
            if tag not in _VOID_TAGS:
                self._skip_depth = 1
            return
        if tag == "tr":
            self._end_line()
            self._row = []
        elif tag in ("td", "th"):
            self._cell = []
        elif tag in _BLOCK_TAGS:
            if self._cell is not None:
                self._cell.append(" ")  # a paragraph inside a table cell stays in the cell
            else:
                self._end_line()

    def handle_endtag(self, tag: str) -> None:
        if self._skip_depth:
            if tag not in _VOID_TAGS:
                self._skip_depth -= 1
            return
        if tag in ("td", "th") and self._cell is not None:
            if self._row is not None:
                self._row.append(_clean("".join(self._cell)))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            # Reports use many empty cells for spacing and put "$" or "%" in cells of their own.
            cells = [c for c in self._row if c not in ("", "$", "€", "%", ")")]
            if cells:
                self.lines.append(" | ".join(cells))
            self._row = None
        elif tag in _BLOCK_TAGS and self._cell is None:
            self._end_line()

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        (self._cell if self._cell is not None else self._line).append(data)


def html_to_lines(html: str) -> list[str]:
    """Visible text of an HTML report, one paragraph or table row per line."""
    collector = _TextCollector()
    collector.feed(html)
    collector.close()
    collector._end_line()
    return collector.lines


# ---------------------------------------------------------------------------
# Sections ("Item 1A. Risk Factors")
# ---------------------------------------------------------------------------

# A heading line: "Item", the item number, optional punctuation, then a title that
# starts with a letter: "ITEM 1A. RISK FACTORS", "Item 7 | Management's Discussion ...".
# Page headers ("Item 1A" or "Item 1B, 1C" alone) have no title and do not match.
# The \b after the number matters: without it, "Item 1A" reads as item 1 titled "A".
_HEADING = re.compile(r"^item\s*(\d{1,2}[a-d]?)\b\s*[.:\-–—]?\s*\|?\s*([a-z\[].*)$", re.I)
_MAX_HEADING_CHARS = 200  # longer lines are sentences that happen to start with "Item"

# Lines that repeat on every page and carry no content.
_PAGE_FURNITURE = [
    re.compile(r"\d{1,3}"),  # page number
    re.compile(r"table of contents", re.I),
    re.compile(r"part\s+[ivx]+", re.I),
    re.compile(r"(part\s+[ivx]+\s*)?item\s*\d{1,2}[a-d]?(\s*[,&]\s*\d{1,2}[a-d]?)*", re.I),  # "Item 1B, 1C"
    re.compile(r"index to financial statements", re.I),  # Oracle's link on every page
    re.compile(r"[_=\-–—]{3,}"),  # separator lines
]
_BULLETS = {"•", "●", "◦", "▪", "■", "·", "–", "-"}


def _item_key(item: str) -> tuple[int, str]:
    """Sort key so that 1 < 1A < 1B < 2 < ... < 7 < 7A < 8."""
    return int(re.match(r"\d+", item).group()), item.lstrip("0123456789").upper()


def find_headings(lines: list[str]) -> list[tuple[int, str, str]]:
    """Every line that looks like an item heading: (line number, item, title)."""
    found = []
    for i, line in enumerate(lines):
        match = _HEADING.match(line)
        if match and len(line) <= _MAX_HEADING_CHARS:
            found.append((i, match.group(1).upper(), match.group(2)))
    return found


def find_item(lines: list[str], item: str) -> tuple[int, int] | None:
    """Line range [start, end) of one item, or None if the report has no heading for it.

    A report names each item several times: in the table of contents, in page
    headers, and once as the real heading. The real heading is the one followed
    by the most text before the next item's heading, so we keep that one.
    "Next item" means an item that comes later in the form (1A ends at 1B, 1C or 2),
    so a sentence that mentions an earlier item cannot cut a section short.
    """
    headings = find_headings(lines)
    best: tuple[int, int] | None = None
    for start, number, _ in headings:
        if number != item.upper():
            continue
        later = [i for i, n, _ in headings if i > start and _item_key(n) > _item_key(item)]
        end = later[0] if later else len(lines)
        words = sum(len(line.split()) for line in lines[start:end])
        if best is None or words > sum(len(line.split()) for line in lines[best[0]:best[1]]):
            best = (start, end)
    return best


def find_sub_item(lines: list[str], item: str, title: str) -> tuple[int, int] | None:
    """A part of an item that starts at its own title line, e.g. 20-F Item 3.D "Risk Factors".

    Why: in a 20-F, risk factors are part D of Item 3 (after exchange rates and
    dividends). SAP prints the title "Risk Factors" without the letter D, so we
    look for the title, with or without "D.".
    """
    whole = find_item(lines, item)
    if whole is None:
        return None
    pattern = re.compile(rf"([a-z]\.\s*)?{re.escape(title)}", re.I)
    for i in range(whole[0] + 1, whole[1]):
        if pattern.fullmatch(lines[i]):
            return i, whole[1]
    return None


def remove_page_furniture(lines: list[str]) -> list[str]:
    """Drop page numbers, "Table of Contents" links, page headers and separator lines,
    and join a bullet that stands on its own line to the text it belongs to."""
    out: list[str] = []
    bullet = ""
    for line in lines:
        if any(p.fullmatch(line) for p in _PAGE_FURNITURE):
            continue
        if line in _BULLETS:
            bullet = "• "  # some reports put the bullet in its own box, apart from the text
            continue
        out.append(bullet + line)
        bullet = ""
    return out
