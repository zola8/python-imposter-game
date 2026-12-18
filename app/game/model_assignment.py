"""Model assignment strategy for characters.

The backend decides which Ollama model each character uses.
This allows variety and testing different models without UI changes.
"""
import logging
import random

from core.config import CharacterConfig

logger = logging.getLogger(__name__)

AVAILABLE_MODELS = [
    "mistral:7b",
    # "qwen3.5:4b",
]


def assign_models(characters: list[CharacterConfig]) -> list[CharacterConfig]:
    """Assign models to characters based on backend strategy."""
    result: list[CharacterConfig] = []

    for char in characters:
        # Randomly select a model from the available list
        selected_model = random.choice(AVAILABLE_MODELS)

        # Create new config with assigned model (no mutation of original)
        updated_char = char.model_copy(update={"model": selected_model})
        result.append(updated_char)

        logger.info(
            "Assigned model '%s' to character '%s'",
            selected_model, char.name
        )

    return result
