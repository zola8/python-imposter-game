import logging
from typing import Any

from core.config import CharacterConfig
from core.llm import OllamaCallError
from core.llm import call_ollama
from core.types import Message
from game.agents import BaseAgent

logger = logging.getLogger(__name__)


class OllamaAgent(BaseAgent):
    """Character agent backed by Ollama.

    Each instance represents one character in the game.
    Uses shared Ollama infrastructure but maintains character-specific state.
    """

    MAX_HISTORY_MESSAGES = 40  # Keep context window manageable

    def __init__(
        self,
        config: CharacterConfig,
        imposter_defense: str | None = None,
    ):
        super().__init__(config, imposter_defense=imposter_defense)
        logger.info(
            "OllamaAgent '%s' ready with model '%s'",
            config.name, config.model,
        )

    async def respond(self, question: str, context: dict[str, Any]) -> str:
        """Generate a character response by calling Ollama."""
        logger.info(
            "OllamaAgent '%s' responding to: %s",
            self.config.name, question[:50],
        )

        messages = self._build_messages(question, context)

        try:
            reply = await call_ollama(
                model=self.config.model,
                messages=messages,
            )

            # Record in history
            self.add_to_history("user", question)
            self.add_to_history("assistant", reply)

            logger.info(
                "OllamaAgent '%s' response: %s",
                self.config.name, reply[:80],
            )
            return reply

        except OllamaCallError as e:
            logger.error(
                "OllamaAgent '%s' call failed: %s",
                self.config.name, e,
            )
            reply = self._fallback_response(str(e))
            self.add_to_history("user", question)
            self.add_to_history("assistant", reply)
            return reply

    def _build_messages(self, question: str, context: dict[str, Any]) -> list[Message]:
        """Build messages array for Ollama chat API.

        Includes:
        1. System prompt (persona + imposter instructions)
        2. Cross-character context (other characters' recent replies)
        3. Conversation history (truncated)
        4. Current question
        """
        messages: list[Message] = []

        # 1. System prompt
        system_prompt = self.get_system_prompt()

        # 2. Cross-character awareness
        if "last_replies" in context and context["last_replies"]:
            other_replies = context["last_replies"]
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
            "Built %d messages for '%s' (history=%d)",
            len(messages), self.config.name, len(history),
        )
        return messages

    def _fallback_response(self, reason: str) -> str:
        """Return in-character fallback when LLM call fails."""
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
