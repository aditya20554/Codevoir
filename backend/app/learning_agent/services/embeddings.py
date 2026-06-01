from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

DIMENSIONS = 384
LOCAL_MODEL = "local-hash-384"
_TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_+#.-]{1,}")

# Embedding model per LiteLLM provider. Providers without an embeddings API
# (Anthropic, Groq) are absent, so they transparently fall back to the local
# hash embedding below.
_PROVIDER_EMBED_MODEL = {
    "openai": "text-embedding-3-small",
    "gemini": "gemini/text-embedding-004",
}


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in _TOKEN_RE.findall(text or "")]


def _char_ngrams(token: str, n: int = 3) -> list[str]:
    """Character n-grams let morphological variants overlap (car/cars, run/running)."""
    padded = f"<{token}>"
    if len(padded) <= n:
        return [padded]
    return [padded[i : i + n] for i in range(len(padded) - n + 1)]


def _local_embed(text: str) -> list[float]:
    """Deterministic local embedding (no API key required).

    Combines whole-token hashing with character-trigram hashing so that
    near-identical words share signal. This stays lexical, but is the resilient
    fallback used whenever no embedding-capable provider is configured.
    """
    tokens = tokenize(text)
    if not tokens:
        return [0.0] * DIMENSIONS
    counts = Counter(tokens)
    vector = [0.0] * DIMENSIONS
    for token, count in counts.items():
        weight = 1.0 + math.log(count)
        for feature in (token, *_char_ngrams(token)):
            digest = hashlib.sha256(feature.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % DIMENSIONS
            sign = -1.0 if digest[4] % 2 else 1.0
            vector[index] += sign * weight
    norm = math.sqrt(sum(value * value for value in vector)) or 1.0
    return [value / norm for value in vector]


def _provider_embed_settings() -> tuple[str, str, str] | None:
    """Return (provider, embedding_model, api_key) when a provider supports
    embeddings, else None."""
    try:
        from app.services.llm.litellm_config import resolve_litellm_settings

        settings = resolve_litellm_settings()
    except Exception:
        return None
    provider = settings.get("provider", "")
    api_key = settings.get("api_key", "")
    model = _PROVIDER_EMBED_MODEL.get(provider)
    if not (model and api_key):
        return None
    return provider, model, api_key


def _provider_embed(text: str, model: str | None = None, api_key: str | None = None) -> list[float] | None:
    """Call the provider embedding API via LiteLLM. Returns None on any failure
    so callers fall back to the local embedding."""
    if model is None or api_key is None:
        resolved = _provider_embed_settings()
        if not resolved:
            return None
        _, model, api_key = resolved
    try:
        from litellm import embedding

        response = embedding(model=model, input=[text or ""], api_key=api_key)
        data = response["data"] if isinstance(response, dict) else response.data
        vector = data[0]["embedding"] if isinstance(data[0], dict) else data[0].embedding
        floats = [float(value) for value in vector]
        if not floats:
            return None
        # Normalize to unit length so cosine_similarity (a dot product) is valid
        # across providers; OpenAI is already unit-norm, Gemini is not.
        norm = math.sqrt(sum(value * value for value in floats)) or 1.0
        return [value / norm for value in floats]
    except Exception:
        return None


def embed_text(text: str) -> list[float]:
    """Backward-compatible local embedding. Deterministic, no network."""
    return _local_embed(text)


def embed_with_model(text: str) -> tuple[list[float], str]:
    """Embed a document chunk at index time.

    Tries the configured provider's embedding model for true semantic vectors,
    and falls back to the local hash embedding. Returns (vector, model_tag) so
    the tag can be stored and the query embedded in the same space later.
    """
    resolved = _provider_embed_settings()
    if resolved:
        provider, model, api_key = resolved
        vector = _provider_embed(text, model, api_key)
        if vector is not None:
            return vector, model
    return _local_embed(text), LOCAL_MODEL


def embed_for_model(text: str, model_tag: str) -> list[float]:
    """Embed a query in the same space as a stored chunk's model_tag."""
    if not model_tag or model_tag == LOCAL_MODEL:
        return _local_embed(text)
    resolved = _provider_embed_settings()
    if resolved and resolved[1] == model_tag:
        _, model, api_key = resolved
        vector = _provider_embed(text, model, api_key)
        if vector is not None:
            return vector
    # Provider changed/unavailable since indexing — degrade to local so the
    # query still scores against any local-embedded chunks.
    return _local_embed(text)


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    return sum(a * b for a, b in zip(left, right))
