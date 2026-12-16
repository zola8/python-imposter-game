from pydantic import BaseModel
from pydantic import Field
from pydantic import field_validator

from core.config import GameConfig
from core.types import Message


class StartRequest(BaseModel):
    """Request to start a new game."""
    config: GameConfig | None = Field(
        default=None,
        description="Optional game configuration. Uses defaults if not provided."
    )


class CharacterInfo(BaseModel):
    """Public information about a character (no secrets)."""
    name: str
    role: str
    opening_statement: str = Field(
        ...,
        description="The character's initial alibi statement",
    )


class StartResponse(BaseModel):
    """Response after starting a new game."""
    game_id: str
    scene: str
    characters: list[CharacterInfo] = Field(
        ...,
        description="List of characters in the game"
    )
    questions_budget: int = Field(
        ...,
        description="Total number of questions allowed for this difficulty"
    )


class AskRequest(BaseModel):
    """Request to ask a question."""
    question: str = Field(..., min_length=1, max_length=500)
    addressee: str | None = Field(
        default=None,
        description="Character name to address, or None for 'everyone'"
    )

    @field_validator("addressee", mode="before")
    @classmethod
    def normalize_addressee(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        return v if v else None


class AskResponse(BaseModel):
    """Response containing character replies."""
    questions_left: int
    replies: dict[str, str] = Field(
        ...,
        description="Map of character name to their reply text"
    )


class AccuseRequest(BaseModel):
    """Request to accuse a character."""
    accused: str = Field(
        ...,
        description="Name of the character to accuse"
    )


class AccuseResponse(BaseModel):
    """Response after accusation with verdict."""
    correct: bool
    imposter: str
    explanation: str = Field(
        ...,
        description="Explanation of why the imposter was guilty"
    )


class GameStateResponse(BaseModel):
    """Public view of game state (no secrets)."""
    game_id: str
    phase: str
    questions_left: int
    player_names: list[str] = Field(
        ...,
        description="Names of all characters in the game"
    )
    conversation_history: list[Message] = Field(
        default_factory=list,
        description="History of questions and replies"
    )
