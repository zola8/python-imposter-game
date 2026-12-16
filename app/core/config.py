import logging
from enum import Enum
from typing import Literal

from pydantic import BaseModel
from pydantic import Field


def configure_logging():
    logging.basicConfig(
        level="DEBUG",
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    for name in ("httpcore", "httpx", "urllib3"):
        logging.getLogger(name).setLevel(logging.WARNING)


logger = logging.getLogger(__name__)


class Difficulty(str, Enum):
    """Difficulty levels affecting question budget and imposter behavior."""
    NOVICE = "novice"
    NORMAL = "normal"
    HARD = "hard"
    EXPERT = "expert"


class DifficultySettings(BaseModel):
    """Settings for each difficulty level."""
    questions: int = Field(..., description="Number of questions allowed")
    imposter_defense: Literal["weak", "normal", "strong", "expert"] = Field(
        ..., description="How sophisticated the imposter's lies are"
    )


DIFFICULTY_CONFIG: dict[Difficulty, DifficultySettings] = {
    Difficulty.NOVICE: DifficultySettings(questions=20, imposter_defense="weak"),
    Difficulty.NORMAL: DifficultySettings(questions=15, imposter_defense="normal"),
    Difficulty.HARD: DifficultySettings(questions=12, imposter_defense="strong"),
    Difficulty.EXPERT: DifficultySettings(questions=8, imposter_defense="expert"),
}


class GameConfig(BaseModel):
    """Configuration for a new game instance."""
    difficulty: Difficulty = Field(
        default=Difficulty.NORMAL,
        description="Game difficulty level"
    )
    theme: str = Field(
        default="space_station",
        description="Game theme/scenario type"
    )
    character_models: dict[str, str] | None = Field(
        default=None,
        description="Optional model selection per character. Keys are character names."
    )

    def get_questions_budget(self) -> int:
        """Get the question budget for this difficulty."""
        return DIFFICULTY_CONFIG[self.difficulty].questions

    def get_imposter_defense(self) -> str:
        """Get the imposter defense level for this difficulty."""
        return DIFFICULTY_CONFIG[self.difficulty].imposter_defense


class CharacterConfig(BaseModel):
    """Configuration for a single character/agent."""
    name: str
    role: str
    persona: str
    model: str = Field(default="mistral:7b", description="Ollama model to use")
    is_imposter: bool = False
    behavior_style: str = Field(
        default="neutral",
        description="Communication style: authoritative, defensive, empathetic, etc."
    )
    knowledge: list[str] = Field(
        default_factory=list,
        description="Facts this character knows to be true (their alibi, observations)",
    )
    guilty_knowledge: list[str] = Field(
        default_factory=list,
        description="Truth the imposter must hide. Empty for innocent characters.",
    )
    opening_statement: str = Field(
        default="",
        description="Initial alibi statement shown to the player at game start",
    )


logger.info("Configuration module loaded with %d difficulty levels", len(DIFFICULTY_CONFIG))
