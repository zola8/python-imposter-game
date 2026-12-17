"""Director Agent — generates game scenarios using LLM.

The Director creates a complete scenario with 4 characters, knowledge,
and designates one as the imposter. Falls back to default_scenario()
if generation fails.
"""
import json
import logging

from core.config import CharacterConfig
from core.llm import OllamaCallError
from core.llm import call_ollama
from core.types import Message
from game.scenario import Scenario
from game.scenario import default_scenario

logger = logging.getLogger(__name__)

# qwen3.5:4b / mistral:7b
DIRECTOR_MODEL = "mistral:7b"
DIRECTOR_TIMEOUT_SECONDS = 180


async def generate_scenario(theme: str = "space_station") -> Scenario:
    """Generate a new game scenario using the Director Agent. """
    logger.info("Director Agent generating scenario: theme=%s", theme)

    messages: list[Message] = [
        {"role": "system", "content": _build_director_system_prompt()},
        {"role": "user", "content": f"Generate a {theme} scenario."},
    ]

    try:
        response_text = await call_ollama(
            model=DIRECTOR_MODEL,
            messages=messages,
            timeout_seconds=DIRECTOR_TIMEOUT_SECONDS,
        )

        scenario = _parse_scenario_response(response_text, theme)

        logger.info(
            "Director Agent generated scenario with %d characters, imposter=%s",
            len(scenario.characters),
            next((c.name for c in scenario.characters if c.is_imposter), "unknown"),
        )
        return scenario

    except OllamaCallError as e:
        logger.error("Director Agent failed: %s", e)
        logger.info("Falling back to default scenario")
        return default_scenario()

    except Exception as e:
        logger.exception("Director Agent unexpected error")
        logger.info("Falling back to default scenario")
        return default_scenario()


def _build_director_system_prompt() -> str:
    """Build system prompt for the Director Agent."""
    return """You are a mystery game scenario designer for children.

Your job: Create engaging mystery scenarios with 4 characters where one is the imposter.

RULES:
- Use simple, child-friendly language
- The mystery should be solvable through logical deduction
- Characters' knowledge must create contradictions that reveal the imposter
- Keep scenarios age-appropriate (no violence, no dark themes)
- The imposter's cover story should contradict at least 2 other characters' knowledge

OUTPUT FORMAT:
You MUST output valid JSON in this exact structure:
{
  "theme": "theme_name",
  "scene_intro": "Brief introduction to the mystery (2-3 sentences)",
  "characters": [
    {
      "name": "Character Name",
      "role": "Their job/role",
      "persona": "Brief personality description",
      "behavior_style": "How they talk (e.g., nervous, confident, friendly)",
      "is_imposter": true or false,
      "knowledge": [
        "Fact 1 they know (truth if innocent, cover story if imposter)",
        "Fact 2 they know",
        "Fact 3 they know"
      ],
      "guilty_knowledge": [
        "Truth they must hide (only if imposter, empty array if innocent)"
      ],
      "opening_statement": "Their initial alibi (1-2 sentences)"
    }
  ]
}

EXAMPLE SCENARIO (for reference):
{
  "theme": "space_station",
  "scene_intro": "Oh no! Someone ate the Captain's special cookies! The cookie jar is empty. Four crew members were nearby. One of them did it!",
  "characters": [
    {
      "name": "Captain Reyes",
      "role": "Station Captain",
      "persona": "Kind but strict",
      "behavior_style": "friendly but firm",
      "is_imposter": false,
      "knowledge": [
        "I was on the bridge from 8:30 to 9:30",
        "I saw Engineer Okafor near the kitchen around 8:45",
        "The kitchen door was locked"
      ],
      "guilty_knowledge": [],
      "opening_statement": "I was on the bridge. I saw Okafor near the kitchen at 8:45."
    },
    {
      "name": "Engineer Okafor",
      "role": "Engineer",
      "persona": "Shy, gets nervous easily",
      "behavior_style": "quiet and nervous",
      "is_imposter": true,
      "knowledge": [
        "I was fixing lights in the hallway at 8:45",
        "I was NOT near the kitchen",
        "I don't have a key to the kitchen"
      ],
      "guilty_knowledge": [
        "I ate the cookies at 8:45",
        "I used my master key to open the kitchen"
      ],
      "opening_statement": "I was fixing lights in the hallway. I wasn't near the kitchen."
    }
  ]
}

IMPORTANT:
- Exactly 4 characters
- Exactly 1 imposter (is_imposter: true)
- The imposter's knowledge should be their COVER STORY (lies)
- The imposter's guilty_knowledge should be the TRUTH
- Other characters' knowledge should CONTRADICT the imposter's cover
- All text must be child-friendly and simple
- Output ONLY the JSON, no other text"""


def _parse_scenario_response(response_text: str, theme: str) -> Scenario:
    """Parse Director Agent response into Scenario object.

    Handles various JSON formats and extracts the JSON from markdown code blocks.
    """
    # Try to extract JSON from markdown code blocks
    json_text = response_text

    # Remove markdown code blocks if present
    if "```json" in response_text:
        start = response_text.find("```json") + 7
        end = response_text.find("```", start)
        json_text = response_text[start:end].strip()
    elif "```" in response_text:
        start = response_text.find("```") + 3
        end = response_text.find("```", start)
        json_text = response_text[start:end].strip()

    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as e:
        logger.error("Failed to parse JSON from Director response: %s", e)
        logger.debug("Response was: %s", response_text[:500])
        raise ValueError(f"Invalid JSON: {e}")

    # Validate structure
    if "characters" not in data or not isinstance(data["characters"], list):
        raise ValueError("Missing or invalid 'characters' field")

    if len(data["characters"]) != 4:
        logger.warning(
            "Expected 4 characters, got %d — using what we have",
            len(data["characters"]),
        )

    # Build CharacterConfig objects
    characters: list[CharacterConfig] = []
    for char_data in data["characters"]:
        try:
            char = CharacterConfig(
                name=char_data.get("name", "Unknown"),
                role=char_data.get("role", "Unknown"),
                persona=char_data.get("persona", ""),
                behavior_style=char_data.get("behavior_style", "neutral"),
                is_imposter=char_data.get("is_imposter", False),
                knowledge=char_data.get("knowledge", []),
                guilty_knowledge=char_data.get("guilty_knowledge", []),
                opening_statement=char_data.get("opening_statement", ""),
            )
            characters.append(char)
        except Exception as e:
            logger.error("Failed to parse character: %s", e)
            logger.debug("Character data: %s", char_data)
            raise

    # Verify exactly one imposter
    imposter_count = sum(1 for c in characters if c.is_imposter)
    if imposter_count != 1:
        logger.warning(
            "Expected 1 imposter, got %d — marking first character as imposter",
            imposter_count,
        )
        for i, c in enumerate(characters):
            c.is_imposter = (i == 0)

    return Scenario(
        theme=data.get("theme", theme),
        scene_intro=data.get("scene_intro", "A mystery has occurred!"),
        characters=characters,
    )
