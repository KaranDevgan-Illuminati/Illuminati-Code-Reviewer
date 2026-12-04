"""LLM abstraction. Supports anthropic, openai, or a deterministic mock."""
from __future__ import annotations

from app.core.config import settings


SYSTEM_BASE = (
    "You are Illuminati Code Reviewer, an expert software architect. "
    "Produce a detailed, actionable Markdown report. Be concrete, cite file paths, and give fixes."
)


def _mock(prompt: str, system: str) -> str:
    return (
        "# Mock Analysis Report\n\n"
        "LLM_PROVIDER is set to `mock`. Configure ANTHROPIC_API_KEY or OPENAI_API_KEY in `backend/.env` "
        "and set LLM_PROVIDER accordingly to generate real reports.\n\n"
        "## Prompt preview\n\n"
        f"```\n{prompt[:800]}\n```\n"
    )


def complete(prompt: str, system: str = SYSTEM_BASE, max_tokens: int = 4000) -> str:
    provider = (settings.LLM_PROVIDER or "mock").lower()
    try:
        if provider == "anthropic" and settings.ANTHROPIC_API_KEY:
            from anthropic import Anthropic
            client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
            msg = client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": prompt}],
            )
            return "".join(block.text for block in msg.content if getattr(block, "text", None))
        if provider == "openai" and settings.OPENAI_API_KEY:
            from openai import OpenAI
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            resp = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
            )
            return resp.choices[0].message.content or ""
    except Exception as e:
        return f"# LLM Error\n\nProvider `{provider}` failed: `{e}`\n\nFalling back to mock.\n\n" + _mock(prompt, system)
    return _mock(prompt, system)
