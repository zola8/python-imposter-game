"""Model assignment strategy for characters.

The backend decides which Ollama model each character uses.
This allows variety and testing different models without UI changes.
"""
import logging

from core.config import CharacterConfig

logger = logging.getLogger(__name__)

# Default model assignments per character
DEFAULT_MODEL_ASSIGNMENTS: dict[str, str] = {
    "Captain Reyes": "mistral:7b",
    "Engineer Okafor": "mistral:7b",
    "Medic Chen": "mistral:7b",
    "Scientist Volkov": "mistral:7b",
}


def assign_models(characters: list[CharacterConfig]) -> list[CharacterConfig]:
    """Assign models to characters based on backend strategy."""
    result: list[CharacterConfig] = []

    for char in characters:
        # Look up assigned model, fall back to default
        model = DEFAULT_MODEL_ASSIGNMENTS.get(char.name, "mistral:7b")

        updated_char = char.model_copy(update={"model": model})
        result.append(updated_char)

        logger.info(
            "Assigned model '%s' to character '%s'",
            model, char.name
        )

    return result
