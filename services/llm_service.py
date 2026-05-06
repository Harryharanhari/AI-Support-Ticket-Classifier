"""
services/llm_service.py — Groq API integration layer.

Handles client initialization, prompt construction, raw API calls,
JSON extraction, and all error recovery logic.
"""

import json
import re
import time
import os
from typing import Optional
from groq import Groq
from utils.constants import GENERATION_TEMPERATURE, MAX_OUTPUT_TOKENS, REQUEST_TIMEOUT


# ── System Prompt Loader ─────────────────────────────────────────────────────

def load_system_prompt() -> str:
    """Load the master system prompt from disk."""
    prompt_path = os.path.join(os.path.dirname(__file__), "..", "prompts", "system_prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read().strip()


# Cache the system prompt to avoid repeated disk reads
_SYSTEM_PROMPT: Optional[str] = None

def get_system_prompt() -> str:
    global _SYSTEM_PROMPT
    if _SYSTEM_PROMPT is None:
        _SYSTEM_PROMPT = load_system_prompt()
    return _SYSTEM_PROMPT


# ── Client Initialization ────────────────────────────────────────────────────

def init_groq_client(api_key: str) -> Groq:
    """
    Initialize and return a Groq client.

    Args:
        api_key: Groq API key string

    Returns:
        Configured Groq client instance

    Raises:
        ValueError: If api_key is empty or clearly invalid
    """
    if not api_key or len(api_key.strip()) < 10:
        raise ValueError("Invalid API key — key appears to be too short or empty.")
    return Groq(api_key=api_key.strip())


# ── JSON Extraction ──────────────────────────────────────────────────────────

def extract_json_from_response(text: str) -> dict:
    """
    Robustly extract a JSON object from the LLM's response text.

    Handles:
    - Clean JSON
    - Markdown code fences (```json ... ```)
    - Leading/trailing whitespace
    - Nested JSON with extra text

    Raises:
        json.JSONDecodeError: If no valid JSON can be extracted
    """
    text = text.strip()

    # Strip markdown fences
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    text = text.strip()

    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to find JSON object in the response using regex
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Last resort: raise with original text for debugging
    raise json.JSONDecodeError(f"Could not extract JSON from: {text[:200]}", text, 0)


# ── Core API Call ────────────────────────────────────────────────────────────

def call_groq_api(
    client: Groq,
    model_id: str,
    user_message: str,
    retries: int = 2,
) -> str:
    """
    Make a Groq API call with retry logic for rate limits.

    Args:
        client:       Initialized Groq client
        model_id:     Groq model string (e.g., "llama3-70b-8192")
        user_message: The ticket text to classify
        retries:      Number of retry attempts on rate limit errors

    Returns:
        Raw response text from the LLM

    Raises:
        Exception: On API errors after all retries exhausted
    """
    system_prompt = get_system_prompt()

    for attempt in range(retries + 1):
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user",   "content": user_message},
                ],
                temperature=GENERATION_TEMPERATURE,
                max_tokens=MAX_OUTPUT_TOKENS,
                timeout=REQUEST_TIMEOUT,
            )
            return response.choices[0].message.content

        except Exception as e:
            error_str = str(e).lower()

            # Rate limit — exponential backoff
            if "rate limit" in error_str or "429" in error_str:
                if attempt < retries:
                    wait = 2 ** (attempt + 1)   # 2s, 4s
                    time.sleep(wait)
                    continue
                raise Exception(
                    "Rate limit exceeded. Please wait a moment and try again."
                ) from e

            # Auth error
            if "401" in error_str or "unauthorized" in error_str or "invalid api key" in error_str:
                raise Exception(
                    "Invalid API key. Please check your Groq API key in the sidebar."
                ) from e

            # Timeout
            if "timeout" in error_str or "timed out" in error_str:
                if attempt < retries:
                    time.sleep(2)
                    continue
                raise Exception(
                    "Request timed out. The model is taking too long — try a faster model."
                ) from e

            # Generic — don't retry
            raise Exception(f"Groq API error: {e}") from e

    raise Exception("All retry attempts failed.")  # Should be unreachable
