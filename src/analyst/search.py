"""Search the report text: find the chunks that best answer a question.

Run from the project folder (after scripts/build_index.py):
    .venv/bin/python -m analyst.search "SAP cloud revenue risks"
    .venv/bin/python -m analyst.search "Welche KI-Risiken nennt Workday?" --method embedding
    .venv/bin/python -m analyst.search "Oracle debt" --year 2026 -k 3

Three ways to rank the chunks:
- embedding: cosine similarity between the question's vector and each chunk's
  vector (meaning, works across languages).
- bm25: keyword search; chunks that contain the question's rarer words score
  higher (exact names and terms, same language only).
- hybrid: both rankings merged with reciprocal rank fusion (RRF): each list gives
  a chunk 1 / (rrf_k + rank) points, so a chunk near the top of either list rises.

Filters: when the question names a company (or ticker) or a year, only chunks
of that company or fiscal year are searched. With default_to_latest_year in
config.yaml, a question that names no year searches only each company's newest
report (so an old figure is not found and cited as if it were current).
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from analyst.chunk import chunk_header
from analyst.config import load_config
from analyst.embed import embed_query

METHODS = ("embedding", "bm25", "hybrid")
_TOKEN = re.compile(r"\w+")
_YEAR = re.compile(r"(?<!\d)(20\d{2})(?!\d)")  # also inside "FY2024"


def tokenize(text: str) -> list[str]:
    """Lowercase words for BM25 ("Company's" -> "company", "s")."""
    return _TOKEN.findall(text.lower())


class BM25:
    """Classic keyword ranking, written out so the formula is visible.

    For each word of the question that a chunk contains:
        idf(word) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * chunk_length / average_length))
    idf: rare words count more (log of how few chunks contain the word).
    tf: how often the word is in the chunk; k1 makes repeats count less and less.
    b: how much a long chunk is penalised (it contains more words by chance).
    """

    def __init__(self, docs: list[list[str]], k1: float, b: float) -> None:
        self.k1, self.b = k1, b
        self.doc_len = np.array([len(d) for d in docs], dtype=np.float32)
        self.avg_len = float(self.doc_len.mean())
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)  # word -> [(chunk, tf)]
        for i, doc in enumerate(docs):
            for word, tf in Counter(doc).items():
                self.postings[word].append((i, tf))
        n = len(docs)
        self.idf = {w: math.log((n - len(p) + 0.5) / (len(p) + 0.5) + 1) for w, p in self.postings.items()}

    def scores(self, query: str) -> np.ndarray:
        """A BM25 score for every chunk (0 if it shares no word with the question)."""
        scores = np.zeros(len(self.doc_len), dtype=np.float32)
        for word in set(tokenize(query)):
            for i, tf in self.postings.get(word, ()):
                length_norm = self.k1 * (1 - self.b + self.b * self.doc_len[i] / self.avg_len)
                scores[i] += self.idf[word] * tf * (self.k1 + 1) / (tf + length_norm)
        return scores


@dataclass
class Index:
    chunks: list[dict]
    vectors: np.ndarray
    bm25: BM25
    latest: dict[str, int]  # ticker -> newest fiscal year in the index


@lru_cache(maxsize=1)
def load_index(index_dir: Path, k1: float, b: float) -> Index:
    """Load chunks and vectors, and build the BM25 word lists (about a second)."""
    with (index_dir / "chunks.jsonl").open(encoding="utf-8") as f:
        chunks = [json.loads(line) for line in f]
    vectors = np.load(index_dir / "embeddings.npy")
    if len(chunks) != len(vectors):
        raise SystemExit("index/ is inconsistent: rebuild it with scripts/build_index.py")
    bm25 = BM25([tokenize(f"{chunk_header(c)}\n{c['text']}") for c in chunks], k1, b)
    latest: dict[str, int] = {}
    for c in chunks:
        latest[c["ticker"]] = max(latest.get(c["ticker"], 0), c["fiscal_year"])
    return Index(chunks, vectors, bm25, latest)


def detect_filters(question: str, companies: list[dict]) -> tuple[set[str], set[int]]:
    """Companies (by name or ticker) and fiscal years named in the question.

    Names match in any case and with a possessive ("Microsoft's", German "Microsofts");
    tickers only in capitals, so the ticker NOW does not match the word "now".
    """
    tickers = {
        c["ticker"] for c in companies
        if re.search(rf"\b{re.escape(c['name'])}(s|'s|’s)?\b", question, re.I)
        or re.search(rf"\b{re.escape(c['ticker'])}\b", question)
    }
    years = {int(y) for y in _YEAR.findall(question)}
    return tickers, years


def _ranking(scores: np.ndarray, allowed: np.ndarray) -> list[int]:
    """Chunk positions from best to worst, among the allowed ones."""
    return [int(i) for i in allowed[np.argsort(-scores[allowed], kind="stable")]]


def search(question: str, config: dict, method: str | None = None, k: int | None = None,
           tickers: set[str] | None = None, years: set[int] | None = None,
           use_filters: bool = True, latest_year: bool | None = None) -> list[dict]:
    """The top k chunks for a question, best first.

    tickers / years: filters to apply; if not given (and use_filters), they are
    detected in the question. latest_year: when no year is given, search only
    each company's newest report (default: default_to_latest_year in config.yaml).
    Each result has the chunk, a score, and its rank in the embedding and BM25
    rankings (to see why it was found).
    """
    settings = config["retrieval"]
    method = method or settings["method"]
    k = k or settings["top_k"]
    if latest_year is None:
        latest_year = settings["default_to_latest_year"]
    index = load_index(config["paths"]["index_dir"], settings["bm25_k1"], settings["bm25_b"])

    if use_filters and tickers is None and years is None:
        tickers, years = detect_filters(question, config["companies"])
    newest_only = use_filters and latest_year and not years

    def year_ok(c: dict) -> bool:
        if years:
            return c["fiscal_year"] in years
        return not newest_only or c["fiscal_year"] == index.latest[c["ticker"]]

    allowed = np.array([
        i for i, c in enumerate(index.chunks)
        if (not tickers or c["ticker"] in tickers) and year_ok(c)
    ], dtype=int)
    if len(allowed) == 0:
        return []

    emb_scores = index.vectors @ embed_query(question, config) if method != "bm25" else None
    bm25_scores = index.bm25.scores(question) if method != "embedding" else None
    emb_rank = {i: r for r, i in enumerate(_ranking(emb_scores, allowed), 1)} if emb_scores is not None else {}
    bm25_rank = {i: r for r, i in enumerate(_ranking(bm25_scores, allowed), 1)} if bm25_scores is not None else {}

    if method == "embedding":
        order, score = list(emb_rank), {i: float(emb_scores[i]) for i in emb_rank}
    elif method == "bm25":
        order, score = list(bm25_rank), {i: float(bm25_scores[i]) for i in bm25_rank}
    elif method == "hybrid":
        rrf_k = settings["rrf_k"]
        score = {i: 1 / (rrf_k + emb_rank[i]) + 1 / (rrf_k + bm25_rank[i]) for i in allowed.tolist()}
        order = sorted(score, key=lambda i: -score[i])
    else:
        raise ValueError(f"method must be one of {METHODS}")

    return [
        {"rank": r, "score": score[i], "embedding_rank": emb_rank.get(i), "bm25_rank": bm25_rank.get(i),
         "chunk": index.chunks[i]}
        for r, i in enumerate(order[:k], 1)
    ]


def label(chunk: dict) -> str:
    """How a chunk is shown and cited: company, form, fiscal year, section, subheading."""
    title = f" — {chunk['subheading']}" if chunk["subheading"] else ""
    return (f"{chunk['company']} · {chunk['form']} · FY{chunk['fiscal_year']} · "
            f"{chunk['section_id']} {chunk['section_name']}{title}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Search the annual report text.")
    parser.add_argument("question")
    parser.add_argument("--method", choices=METHODS)
    parser.add_argument("-k", type=int, help="number of results (default: top_k in config.yaml)")
    parser.add_argument("--company", help="ticker to filter on, e.g. SAP (default: detect in the question)")
    parser.add_argument("--year", type=int, help="fiscal year to filter on (default: detect in the question)")
    parser.add_argument("--no-filters", action="store_true", help="search all companies and years")
    args = parser.parse_args()

    config = load_config()
    method = args.method or config["retrieval"]["method"]
    if args.no_filters:
        tickers, years = set(), set()
    else:
        tickers, years = detect_filters(args.question, config["companies"])
        tickers = {args.company.upper()} if args.company else tickers
        years = {args.year} if args.year else years
    results = search(args.question, config, method=method, k=args.k, tickers=tickers, years=years,
                     use_filters=not args.no_filters)

    no_year = "newest report" if config["retrieval"]["default_to_latest_year"] and not args.no_filters else "any"
    print(f"Question: {args.question}")
    print(f"Filters:  company {', '.join(sorted(tickers)) or 'any'} | fiscal year "
          f"{', '.join(map(str, sorted(years))) or no_year}   Method: {method}\n")
    if not results:
        print("No chunks match these filters (is that company or fiscal year in the index?).")
    for r in results:
        c = r["chunk"]
        why = []
        if r["embedding_rank"]:
            why.append(f"embedding #{r['embedding_rank']}")
        if r["bm25_rank"]:
            why.append(f"BM25 #{r['bm25_rank']}")
        print(f"{r['rank']}. {label(c)}")
        print(f"   score {r['score']:.4f} ({', '.join(why)})   {c['url']}")
        print(f"   {c['text'][:300].replace(chr(10), ' / ')}...\n")


if __name__ == "__main__":
    main()
