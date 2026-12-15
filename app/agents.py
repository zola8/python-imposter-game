import asyncio
import logging
from abc import ABC
from abc import abstractmethod
from typing import Any

from config import CharacterConfig

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for AI agents."""

    def __init__(self, config: CharacterConfig):
        self.config = config
        self.conversation_history: list[dict[str, str]] = []
        logger.info(
            "Initialized agent '%s' with role '%s' using model '%s'",
            config.name, config.role, config.model
        )

    @abstractmethod
    async def respond(self, question: str, context: dict[str, Any]) -> str:
        """
        Generate a response to a question.

        Args:
            question: The player's question
            context: Additional context (game state, other characters' responses, etc.)

        Returns:
            The agent's response text
        """
        pass

    def add_to_history(self, role: str, content: str) -> None:
        """Add a message to the conversation history."""
        self.conversation_history.append({"role": role, "content": content})
        logger.debug("Added to %s's history: %s", self.config.name, role)

    def get_system_prompt(self) -> str:
        """Build the system prompt for this agent."""
        base_prompt = f"""You are {self.config.name}, a {self.config.role}.
Your persona: {self.config.persona}
Behavior style: {self.config.behavior_style}

Stay in character. Respond concisely and naturally."""

        if self.config.is_imposter:
            base_prompt += "\n\nYou are the imposter. You must lie to deflect suspicion."

        return base_prompt


class DummyAgent(BaseAgent):
    """Dummy agent for testing - returns canned responses."""

    async def respond(self, question: str, context: dict[str, Any]) -> str:
        """Return a dummy response based on character type."""
        logger.info(
            "DummyAgent '%s' responding to question: %s",
            self.config.name, question[:50]
        )

        # Simulate processing delay
        await asyncio.sleep(0.5)

        if self.config.is_imposter:
            response = f"[{self.config.name} nervously] I... I don't know what you're talking about. I was just doing my job."
        else:
            response = f"[{self.config.name}] That's an interesting question. Let me think... I believe the answer is straightforward."

        self.add_to_history("user", question)
        self.add_to_history("assistant", response)

        logger.debug("DummyAgent '%s' response: %s", self.config.name, response)
        return response


class AgentFactory:
    """Factory for creating agents based on configuration."""

    @staticmethod
    def create_agent(config: CharacterConfig) -> BaseAgent:
        """Create an agent instance based on configuration."""
        logger.info("Creating agent for character '%s'", config.name)

        # For now, always return DummyAgent
        # Later, we'll add OllamaAgent, etc.
        return DummyAgent(config)
