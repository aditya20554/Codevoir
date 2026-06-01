from __future__ import annotations

from app.core.config import settings


def resolve_litellm_settings() -> dict[str, str]:
    model = (settings.OPENAI_MODEL or "gpt-4o-mini").strip()
    return {
        "provider": "openai",
        "model": model,
        "api_key": settings.OPENAI_API_KEY,
    }
