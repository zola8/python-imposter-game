import asyncio
import logging
from typing import Any

import ollama

from core.config import CharacterConfig
from core.types import Message
from game.agents import BaseAgent

logger = logging.getLogger(__name__)

_client: ollama.AsyncClient | None = None


def get_client() -> ollama.AsyncClient:
    """Get or create the shared async Ollama client."""
    global _client
    if _client is None:
        _client = ollama.AsyncClient()
        logger.info("Initialized shared Ollama async client")
    return _client


class OllamaAgent(BaseAgent):
    """Real AI agent backed by a local Ollama model.

    Each instance uses the model from its CharacterConfig,
    maintains its own conversation history, and builds a
    persona-specific system prompt.
    """
    SAMPLING_PARAMS = {
        "temperature": 0.4,
        "top_p": 0.9,
        "repeat_penalty": 1.1,
    }

    # Safety limits
    MAX_HISTORY_MESSAGES = 40  # Keep context window manageable
    RESPONSE_TIMEOUT_SECONDS = 60  # LLM calls can be slow

    def __init__(
        self,
        config: CharacterConfig,
        imposter_defense: str | None = None,
    ):
        super().__init__(config, imposter_defense=imposter_defense)
        self._client = get_client()
        logger.info(
            "OllamaAgent '%s' ready with model '%s'",
            config.name, config.model,
        )

    async def respond(self, question: str, context: dict[str, Any]) -> str:
        """Generate a response by calling Ollama."""
        logger.info(
            "OllamaAgent '%s' calling model '%s' for question: %s",
            self.config.name, self.config.model, question[:50],
        )

        # Build the messages array for Ollama
        messages = self._build_messages(question, context)

        try:
            response = await asyncio.wait_for(
                self._client.chat(
                    model=self.config.model,
                    messages=messages,
                    options=self.SAMPLING_PARAMS,
                ),
                timeout=self.RESPONSE_TIMEOUT_SECONDS,
            )

            reply: str = response["message"]["content"].strip()

            # Record in history
            self.add_to_history("user", question)
            self.add_to_history("assistant", reply)

            logger.info(
                "OllamaAgent '%s' response (%d chars): %s",
                self.config.name, len(reply), reply[:80],
            )
            return reply

        except asyncio.TimeoutError:
            logger.error(
                "OllamaAgent '%s' timed out after %ds",
                self.config.name, self.RESPONSE_TIMEOUT_SECONDS,
            )
            return self._fallback_response("took too long to respond")

        except ollama.ResponseError as e:
            logger.error(
                "OllamaAgent '%s' got Ollama error: %s",
                self.config.name, e,
            )
            return self._fallback_response(f"encountered an error: {e}")

        except Exception as e:
            logger.exception(
                "OllamaAgent '%s' unexpected error",
                self.config.name,
            )
            return self._fallback_response("had an unexpected issue")

    def _build_messages(self, question: str, context: dict[str, Any]) -> list[Message]:
        """Build the messages array for the Ollama chat API.

        Includes other characters' recent replies for cross-character awareness.
        """
        messages: list[Message] = []

        # 1. System prompt first
        system_prompt = self.get_system_prompt()

        # 2. Add cross-character context if available
        if "last_replies" in context and context["last_replies"]:
            other_replies = context["last_replies"]
            # Filter out this agent's own reply from last turn
            other_replies_text = "\n".join([
                f"- {name}: {reply}"
                for name, reply in other_replies.items()
                if name != self.config.name
            ])

            if other_replies_text:
                system_prompt += f"\n\nOTHER CHARACTERS SAID IN THE LAST ROUND:\n{other_replies_text}"
                system_prompt += "\n\nYou can reference, agree with, or contradict these statements based on your knowledge."

        messages.append({"role": "system", "content": system_prompt})

        # 3. Conversation history (truncated)
        history = self.conversation_history[-self.MAX_HISTORY_MESSAGES:]
        messages.extend(history)

        # 4. Current question
        messages.append({"role": "user", "content": question})

        logger.debug(
            "Built %d messages for '%s' (history=%d, has_context=%s)",
            len(messages), self.config.name, len(history), "last_replies" in context,
        )
        return messages

    def _fallback_response(self, reason: str) -> str:
        """Return an in-character fallback when the LLM call fails.

        Keeps the game playable even if Ollama hiccups.
        """
        if self.config.is_imposter:
            return (
                f"[{self.config.name} shifts uncomfortably] "
                f"I... I'd rather not talk about that right now. "
                f"Can we move on?"
            )
        return (
            f"[{self.config.name} pauses] "
            f"I'm having trouble finding the words at the moment. "
            f"Please ask again."
        )
