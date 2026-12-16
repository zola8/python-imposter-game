from typing import Literal
from typing import TYPE_CHECKING
from typing import TypedDict

if TYPE_CHECKING:
    # Avoid circular import at runtime — only used for type hints
    from game.agents import BaseAgent

PHASE_INTERROGATION: Literal["interrogation"] = "interrogation"
PHASE_ENDED: Literal["ended"] = "ended"


class Message(TypedDict):
    """A single message in a conversation history."""
    role: str  # "user", "assistant", or "system"
    content: str


class CharacterPublicInfo(TypedDict):
    """Public character information (no secrets)."""
    name: str
    role: str
    opening_statement: str


class QuestionTurn(TypedDict):
    """A single turn in the conversation history."""
    type: Literal["question"]
    question: str
    addressee: str | None
    replies: dict[str, str]


class GameState(TypedDict):
    """Full internal game state.

    WARNING: Contains non-serializable fields (agents).
    Use engine.public_view() before sending to the client.
    """
    game_id: str
    phase: Literal["interrogation", "ended"]
    questions_left: int
    imposter_name: str
    character_info: list[CharacterPublicInfo]
    agents: dict[str, "BaseAgent"]
    conversation_history: list[QuestionTurn]
    scene_intro: str


class AskResult(TypedDict):
    """Result of a player question.

    On success: {"replies": {"Captain": "...", "others": "..."}}
    On error:   {"replies": {}, "error": "No questions remaining"}
    """
    replies: dict[str, str]
    error: str | None


class AccuseResult(TypedDict):
    """Result of a player accusation."""
    correct: bool
    imposter: str
    explanation: str
