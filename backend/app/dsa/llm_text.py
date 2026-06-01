from __future__ import annotations

from litellm import acompletion

from app.services.llm.litellm_config import resolve_litellm_settings
from app.services.llm import health
from app.utils.logger import logger


async def _call_llm(
    llm: dict,
    system_prompt: str,
    user_prompt: str,
    *,
    temperature: float,
    max_tokens: int,
) -> str:
    response = await acompletion(
        model=llm["model"],
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        api_key=llm["api_key"],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return (response.choices[0].message.content or "").strip()


async def generate_text(
    system_prompt: str,
    user_prompt: str,
    *,
    temperature: float = 0.35,
    max_tokens: int = 220,
) -> str:
    llm = resolve_litellm_settings()
    if not llm.get("api_key"):
        logger.warning("DSA text generation skipped: no OPENAI_API_KEY configured")
        health.record_fail("no_api_key")
        return ""
    try:
        text = await _call_llm(llm, system_prompt, user_prompt, temperature=temperature, max_tokens=max_tokens)
        if text:
            health.record_ok()
        else:
            health.record_fail("empty_response")
        return text
    except Exception as exc:
        logger.warning("DSA text generation failed: %s", exc)
        health.record_exception(exc)
        return ""
