import asyncio
import logging
from abc import ABC
from abc import abstractmethod
from typing import Any

from core.config import CharacterConfig
from core.types import Message
from game.prompts import build_system_prompt

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for AI agents."""

    def __init__(
        self,
        config: CharacterConfig,
        imposter_defense: str | None = None,
    ):
        self.config = config
        self.imposter_defense = imposter_defense
        self.conversation_history: list[Message] = []
        logger.info(
            "Initialized agent '%s' (role='%s', model='%s', imposter_defense=%s)",
            config.name, config.role, config.model, imposter_defense,
        )

    @abstractmethod
    async def respond(self, question: str, context: dict[str, Any]) -> str:
        """Generate a response to a question."""
        pass

    def add_to_history(self, role: str, content: str) -> None:
        """Add a message to the conversation history."""
        message: Message = {"role": role, "content": content}
        self.conversation_history.append(message)
        logger.debug(
            "Added to %s's history: role=%s, content_length=%d",
            self.config.name, role, len(content),
        )

    def get_system_prompt(self) -> str:
        """Build the system prompt for this agent."""
        return build_system_prompt(self.config)


class DummyAgent(BaseAgent):
    """Dummy agent for testing — returns canned responses without LLM."""

    async def respond(self, question: str, context: dict[str, Any]) -> str:
        logger.info(
            "DummyAgent '%s' responding to: %s (has_context=%s)",
            self.config.name, question[:50], "last_replies" in context,
        )
        await asyncio.sleep(0.3)

        # Show awareness of other characters
        if "last_replies" in context and context["last_replies"]:
            other_names = [n for n in context["last_replies"].keys() if n != self.config.name]
            if other_names:
                logger.info("DummyAgent '%s' aware of: %s", self.config.name, other_names)

        if self.config.is_imposter:
            response = (
                f"[{self.config.name} nervously] I... I don't know what "
                f"you're talking about. I was just doing my job."
            )
        else:
            response = (
                f"[{self.config.name}] That's an interesting question. "
                f"Let me think... I believe the answer is straightforward."
            )

        self.add_to_history("user", question)
        self.add_to_history("assistant", response)
        return response


class AgentFactory:
    """Factory for creating agents based on configuration."""

    @staticmethod
    def create_agent(
        config: CharacterConfig,
        imposter_defense: str | None = None,
    ) -> BaseAgent:
        """Create an agent instance based on configuration."""
        logger.info("Creating agent for character '%s'", config.name)

        # Import here to avoid circular imports and allow graceful fallback
        from game.ollama_agent import OllamaAgent
        return OllamaAgent(config, imposter_defense=imposter_defense)
