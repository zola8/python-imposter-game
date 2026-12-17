from typing import Literal
from typing import TYPE_CHECKING
from typing import TypedDict
from typing import Union

if TYPE_CHECKING:
    # Avoid circular import at runtime — only used for type hints
    from game.agents import BaseAgent

# --- Phase constants ---
PHASE_INTERROGATION: Literal["interrogation"] = "interrogation"
PHASE_ENDED: Literal["ended"] = "ended"


# --- Message types ---
class Message(TypedDict):
    """A single message in an agent's personal conversation history."""
    role: str  # "user", "assistant", or "system"
    content: str


class CharacterPublicInfo(TypedDict):
    """Public character information (no secrets)."""
    name: str
    role: str
    opening_statement: str


# --- History entry types (discriminated union) ---
class OpeningStatement(TypedDict):
    """Character's initial alibi at game start."""
    type: Literal["opening_statement"]
    character: str
    statement: str


class QuestionTurn(TypedDict):
    """A single turn in the conversation history."""
    type: Literal["question"]
    question: str
    addressee: str | None
    replies: dict[str, str]


# Discriminated union — any of these can appear in conversation_history.
# The UI switches on `type` to render each entry differently.
HistoryEntry = Union[OpeningStatement, QuestionTurn]


# --- Result types ---
class AskResult(TypedDict):
    """Result of a player question."""
    replies: dict[str, str]
    error: str | None


class AccuseResult(TypedDict):
    """Result of a player accusation."""
    correct: bool
    imposter: str
    explanation: str


# --- Game state ---
class GameState(TypedDict):
    """Full internal game state."""
    game_id: str
    phase: Literal["interrogation", "ended"]
    questions_left: int
    imposter_name: str
    character_info: list[CharacterPublicInfo]
    agents: dict[str, "BaseAgent"]
    conversation_history: list[QuestionTurn]
    scene_intro: str
