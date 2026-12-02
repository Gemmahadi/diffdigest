"""LLM providers for DiffDigest.

Gemini is the default provider. An OpenAI-compatible provider (OpenAI,
Ollama, OpenRouter, ...) is available as a fallback. The ``google.genai``
package is imported lazily inside the Gemini branch only, so the
OpenAI-only path works even when ``google-genai`` is not installed.
"""

import os
from openai import OpenAI

from .prompts import SYSTEM_PROMPT


def generate_digest(
    prompt: str,
    provider: str | None = None,
    model: str | None = None,
) -> str:
    """Send a (redacted) diff prompt to the selected LLM and return its text."""
    selected_provider = provider or os.getenv("DIFFDIGEST_PROVIDER") or "gemini"

    if selected_provider == "gemini":
        # Lazy import: importing this module must not require google-genai,
        # so the OpenAI-only path keeps working without it.
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError(
                "google-genai is not installed. Install it or use --provider openai."
            ) from exc

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Export it or use --provider openai."
            )
        client = genai.Client(api_key=api_key)
        # Default: gemini-3.5-flash-lite. gemini-2.5-flash is retired for
        # this key (404: "no longer available to new users").
        target_model = model or os.getenv("DIFFDIGEST_MODEL") or "gemini-3.5-flash-lite"
        response = client.models.generate_content(
            model=target_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
            ),
        )
        return (response.text or "").strip()

    if selected_provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is not set.")
        base_url = os.getenv("OPENAI_BASE_URL")
        client = OpenAI(api_key=api_key, base_url=base_url)
        target_model = model or os.getenv("DIFFDIGEST_MODEL") or "gpt-4o-mini"
        response = client.chat.completions.create(
            model=target_model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        )
        return (response.choices[0].message.content or "").strip()

    raise ValueError(f"Unknown provider '{selected_provider}'. Use 'gemini' or 'openai'.")
