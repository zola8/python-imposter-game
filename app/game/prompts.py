import logging

from core.config import CharacterConfig

logger = logging.getLogger(__name__)


def build_system_prompt(config: CharacterConfig) -> str:
    """Build the system prompt for a character agent.

    Includes persona, knowledge, and (for the imposter) the truth they must hide.
    """
    logger.debug("Building system prompt for character '%s'", config.name)

    # --- Base persona ---
    sections: list[str] = [
        f"You are {config.name}, a {config.role}.",
        "",
        f"PERSONA: {config.persona}",
        f"BEHAVIOR STYLE: {config.behavior_style}",
    ]

    # --- Knowledge (what they claim to know) ---
    if config.knowledge:
        sections.append("")
        sections.append("YOUR KNOWLEDGE (the facts you know to be true):")
        for fact in config.knowledge:
            sections.append(f"- {fact}")

    # --- Guilty knowledge (imposter only) ---
    if config.is_imposter and config.guilty_knowledge:
        sections.append("")
        sections.append("THE TRUTH (you committed the crime — you must NEVER reveal this):")
        for fact in config.guilty_knowledge:
            sections.append(f"- {fact}")

    # --- Rules ---
    sections.extend([
        "",
        "RULES:",
        "- Stay in character at all times",
        "- Respond concisely and naturally (1-3 sentences)",
        "- Base your answers ONLY on your knowledge above",
        "- If asked about something not in your knowledge, honestly say you don't know",
        "- Never break character or mention you are an AI",
    ])

    # --- Role-specific instructions ---
    if config.is_imposter:
        sections.extend([
            "",
            "AS THE IMPOSTER:",
            "- Your 'knowledge' above is your COVER STORY — defend it consistently",
            "- Never reveal anything from 'THE TRUTH' section",
            "- If questioned about the truth, deflect or deny based on your cover story",
            "- You may cast subtle doubt on others, but don't overdo it",
            "- Admit small, harmless things to seem credible",
        ])
    else:
        sections.extend([
            "",
            "AS AN INNOCENT:",
            "- Tell the truth based on your knowledge",
            "- Be helpful to the investigation",
            "- If you noticed something suspicious, share it honestly",
        ])

    return "\n".join(sections)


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
