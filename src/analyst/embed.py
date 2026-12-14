"""Turn text into embedding vectors with a local, free, multilingual model.

An embedding is a list of numbers (384 for this model) that describes what a
text is about. Texts with similar meaning get similar vectors, even across
languages, so a German question can find an English paragraph.

The e5 models were trained with a label in front of every text: "query: " for
a question and "passage: " for a text to be found. Leaving the labels out
makes results worse, so this module adds them and nothing else has to.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any

import numpy as np


@lru_cache(maxsize=1)
def load_model(name: str, revision: str, files: tuple[str, ...]) -> Any:
    """Download the model once (cached in ~/.cache/huggingface) and load it.

    Why download first: only the listed files are fetched, at a fixed revision,
    so the download is ~0.5 GB and the vectors are reproducible.
    The imports are here, not at the top, because loading PyTorch takes a few
    seconds and most code that imports this module does not need the model.
    """
    from huggingface_hub import snapshot_download
    from sentence_transformers import SentenceTransformer

    path = snapshot_download(name, revision=revision, allow_patterns=list(files))
    return SentenceTransformer(path)


def _model(config: dict) -> Any:
    settings = config["models"]["embedding"]
    return load_model(settings["name"], settings["revision"], tuple(settings["files"]))


def embed_passages(texts: list[str], config: dict, show_progress: bool = True) -> np.ndarray:
    """Vectors for texts to be searched (chunks), one row per text, each of length 1."""
    vectors = _model(config).encode(
        [f"passage: {t}" for t in texts],
        batch_size=config["models"]["embedding"]["batch_size"],
        normalize_embeddings=True,  # length 1, so cosine similarity is a plain dot product
        show_progress_bar=show_progress,
        convert_to_numpy=True,
    )
    return vectors.astype(np.float32)


def embed_query(text: str, config: dict) -> np.ndarray:
    """Vector for one question."""
    vector = _model(config).encode([f"query: {text}"], normalize_embeddings=True, convert_to_numpy=True)
    return vector[0].astype(np.float32)


def count_tokens(texts: list[str], config: dict) -> list[int]:
    """How many tokens (word pieces) the model sees per passage.

    Why: the model reads at most 512 tokens and silently ignores the rest,
    so we check how many chunks are longer than that.
    """
    tokenizer = _model(config).tokenizer
    return [len(ids) for ids in tokenizer([f"passage: {t}" for t in texts])["input_ids"]]
