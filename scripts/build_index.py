"""Build the search index: cut the report sections into chunks and embed every chunk.

Run from the project folder (after ingestion.extract_sections):
    .venv/bin/python scripts/build_index.py

Writes (git-ignored, rebuilt by this script):
  index/chunks.jsonl     one chunk per line: labels (company, form, year, section, link) + text
  index/embeddings.npy   one 384-number vector per chunk, same order as chunks.jsonl
  index/manifest.json    model, settings and counts, so a mismatch can be detected
Takes a few minutes, almost all of it embedding.
"""

from __future__ import annotations

import datetime as dt
import json
import statistics
import time
from pathlib import Path

import numpy as np

from analyst.chunk import chunk_header, chunk_section
from analyst.config import load_config
from analyst.embed import count_tokens, embed_passages


def main() -> None:
    config = load_config()
    settings = config["retrieval"]
    index_dir: Path = config["paths"]["index_dir"]
    sections_path: Path = config["paths"]["processed_dir"] / "sections.jsonl"

    with sections_path.open(encoding="utf-8") as f:
        sections = [json.loads(line) for line in f]
    chunks = [
        chunk
        for section in sections
        for chunk in chunk_section(section, settings["chunk_size_words"],
                                   settings["chunk_overlap_words"], settings["chunk_min_words"])
    ]
    words = [c["n_words"] for c in chunks]
    print(f"{len(chunks):,} chunks from {len(sections)} sections; words per chunk: "
          f"median {statistics.median(words):.0f}, min {min(words)}, max {max(words)}")

    texts = [f"{chunk_header(c)}\n{c['text']}" for c in chunks]
    too_long = sum(n > 512 for n in count_tokens(texts, config))
    print(f"{too_long} chunks are longer than the 512 tokens the model reads (it ignores their end)")

    started = time.time()
    vectors = embed_passages(texts, config)
    seconds = time.time() - started
    print(f"embedded in {seconds:.0f} s")

    index_dir.mkdir(parents=True, exist_ok=True)
    with (index_dir / "chunks.jsonl").open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    np.save(index_dir / "embeddings.npy", vectors)
    manifest = {
        "built": dt.datetime.now().isoformat(timespec="seconds"),
        "n_chunks": len(chunks),
        "vector_size": int(vectors.shape[1]),
        "embedding_model": config["models"]["embedding"]["name"],
        "embedding_revision": config["models"]["embedding"]["revision"],
        "chunk_size_words": settings["chunk_size_words"],
        "chunk_overlap_words": settings["chunk_overlap_words"],
        "chunk_min_words": settings["chunk_min_words"],
        "chunks_over_512_tokens": too_long,
        "embedding_seconds": round(seconds),
    }
    (index_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    size_mb = (index_dir / "embeddings.npy").stat().st_size / 1e6
    print(f"saved -> {index_dir} (vectors: {vectors.shape[0]:,} x {vectors.shape[1]}, {size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
