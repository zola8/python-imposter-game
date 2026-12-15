import logging

from core.config import CharacterConfig

logger = logging.getLogger(__name__)


def build_system_prompt(config: CharacterConfig) -> str:
    """Build the system prompt for a character agent.

    Args:
        config: Character configuration including persona and imposter status

    Returns:
        Complete system prompt string
    """
    logger.debug("Building system prompt for character '%s'", config.name)

    base_prompt = f"""You are {config.name}, a {config.role}.

PERSONA: {config.persona}
BEHAVIOR STYLE: {config.behavior_style}

RULES:
- Stay in character at all times
- Respond concisely and naturally (1-3 sentences)
- Only reference knowledge you actually have
- If asked something you don't know, admit it honestly
- Never break character or mention you are an AI"""

    if config.is_imposter:
        base_prompt += """

IMPORTANT: You are THE IMPOSTER. You committed the crime.
- You must lie when your guilt would be exposed
- Deflect blame subtly when possible
- Don't always deny - admit small things to seem credible
- If accused directly, become defensive but never confess
- Your goal is to avoid being identified"""
    else:
        base_prompt += """

You are INNOCENT. Tell the truth based on what you know.
- Be helpful to the investigation
- Share what you observed honestly"""

    return base_prompt


def build_director_prompt(theme: str, difficulty: str) -> str:
    """Build the prompt for the Director Agent (scenario generator).

    TODO: Will be implemented in the Director Agent step.
    """
    logger.debug("Building director prompt for theme '%s'", theme)
    return f"""You are the Director of a mystery game.
Theme: {theme}
Difficulty: {difficulty}

Generate a complete scenario with 4 characters...
"""


def build_reveal_prompt() -> str:
    """Build the prompt for generating the game reveal text.

    TODO: Will be implemented when we add the reveal system.
    """
    return "Generate a reveal explaining who the imposter was and why..."
