"""Shared LLM infrastructure for Ollama.

This module provides common functionality for making Ollama API calls,
used by both character agents and story-generating agents (Director).
"""
import asyncio
import logging
from typing import Any

import ollama

from core.types import Message

logger = logging.getLogger(__name__)

# Shared async client - connection pooling across all agents
_client: ollama.AsyncClient | None = None

# Default sampling parameters - tuned for instruction following
DEFAULT_SAMPLING_PARAMS = {
    "temperature": 0.4,
    "top_p": 0.9,
    "repeat_penalty": 1.1,
}

# Safety limits
DEFAULT_RESPONSE_TIMEOUT_SECONDS = 60


def get_client() -> ollama.AsyncClient:
    """Get or create the shared async Ollama client."""
    global _client
    if _client is None:
        _client = ollama.AsyncClient()
        logger.info("Initialized shared Ollama async client")
    return _client


async def call_ollama(
    model: str,
    messages: list[Message],
    *,
    sampling_params: dict[str, Any] | None = None,
    timeout_seconds: int = DEFAULT_RESPONSE_TIMEOUT_SECONDS,
) -> str:
    """Make an Ollama chat API call with error handling.

    This is the core function for all Ollama interactions.
    Both character agents and story agents use this.

    Args:
        model: Ollama model name (e.g., "mistral:7b", "llama3.1:8b")
        messages: List of messages in Ollama format
        sampling_params: Optional sampling parameters (temperature, top_p, etc.)
        timeout_seconds: Timeout for the API call

    Returns:
        The model's response text (stripped)

    Raises:
        OllamaCallError: If the call fails for any reason
    """
    client = get_client()
    params = sampling_params or DEFAULT_SAMPLING_PARAMS

    logger.debug(
        "Calling Ollama model '%s' with %d messages (timeout=%ds)",
        model, len(messages), timeout_seconds,
    )

    try:
        response = await asyncio.wait_for(
            client.chat(
                model=model,
                messages=messages,
                options=params,
            ),
            timeout=timeout_seconds,
        )

        reply: str = response["message"]["content"].strip()

        logger.debug(
            "Ollama model '%s' response (%d chars): %s",
            model, len(reply), reply[:80],
        )
        return reply

    except asyncio.TimeoutError:
        logger.error(
            "Ollama call timed out after %ds (model=%s)",
            timeout_seconds, model,
        )
        raise OllamaCallError(f"Call timed out after {timeout_seconds}s")

    except ollama.ResponseError as e:
        logger.error("Ollama API error: %s", e)
        raise OllamaCallError(f"Ollama API error: {e}")

    except Exception as e:
        logger.exception("Unexpected error during Ollama call")
        raise OllamaCallError(f"Unexpected error: {e}")


class OllamaCallError(Exception):
    """Raised when an Ollama API call fails."""
    pass
