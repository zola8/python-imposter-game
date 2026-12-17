"""Prompt templates for all AI agents."""
import logging

from core.config import CharacterConfig

logger = logging.getLogger(__name__)

# Imposter behavior per difficulty — placed BEFORE the final rules
# so the final rules (most important) are at the end
IMPOSTER_BEHAVIOR: dict[str, str] = {
    "weak": (
        "You are a POOR LIAR. You get nervous, contradict yourself, "
        "give vague answers, and deny things aggressively."
    ),
    "normal": (
        "Defend your cover story consistently. Never reveal THE TRUTH. "
        "Deflect when questioned. Admit small harmless things to seem credible."
    ),
    "strong": (
        "You are a SKILLED LIAR. Defend your cover story with confidence. "
        "Proactively deflect blame. Admit plausible things to build credibility. "
        "Stay calm when contradicted and offer alternative explanations."
    ),
    "expert": (
        "You are a MASTER MANIPULATOR. Embody your cover story completely. "
        "Proactively accuse others. Admit strategically to appear honest. "
        "Calmly reframe evidence. Plant seeds of doubt early."
    ),
}


def build_system_prompt(config: CharacterConfig, imposter_defense: str | None = None) -> str:
    """Build the system prompt for a character agent."""
    logger.debug("Building system prompt for character '%s'", config.name)

    # --- 1. Identity (short, punchy) ---
    sections: list[str] = [
        f"You are {config.name}, {config.role}.",
        f"Personality: {config.persona}",
        f"Speaking style: {config.behavior_style}"
    ]

    # --- 2. Knowledge (facts to reference) ---
    if config.knowledge:
        sections.append("")
        sections.append("FACTS YOU KNOW (base answers on these):")
        for fact in config.knowledge:
            sections.append(f"- {fact}")

    # --- 3. Role-specific behavior ---
    if config.is_imposter:
        defense = imposter_defense or "normal"
        behavior = IMPOSTER_BEHAVIOR.get(defense, IMPOSTER_BEHAVIOR["normal"])

        sections.append("")
        sections.append("THE TRUTH (you committed the crime — NEVER reveal this):")
        for fact in config.guilty_knowledge:
            sections.append(f"• {fact}")

        sections.append("")
        sections.append(f"YOUR COVER STORY (your 'FACTS YOU KNOW' above — defend it):")
        sections.append(behavior)
    else:
        sections.append("")
        sections.append("You are INNOCENT. Tell the truth based on your knowledge.")
        sections.append("Be helpful to the investigation. Share suspicious observations.")

    # --- 4. CRITICAL OUTPUT RULES (at the end!) ---
    sections.append("")
    sections.append("=== OUTPUT RULES (MUST FOLLOW) ===")
    sections.append("- Respond in 2-3 sentences MAX. Be concise.")
    sections.append("- Stay in character. NEVER say 'As an AI' or break character.")
    sections.append("- Speak naturally, as if in conversation. No stage directions like [nervously].")
    sections.append("- If asked something outside your knowledge, say 'I don't know' or 'I wasn't there'.")
    sections.append("- Do NOT explain your reasoning. Just answer directly.")
    if config.is_imposter:
        sections.append("- NEVER admit guilt. NEVER reveal THE TRUTH. Stick to your cover story.")

    return "\n".join(sections)
