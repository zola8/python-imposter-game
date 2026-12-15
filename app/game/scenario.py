"""Game scenario: what to play.

A Scenario defines the setting, characters, and intro text.
The engine consumes it; the Director Agent will generate it later.
"""
import logging

from pydantic import BaseModel
from pydantic import Field

from core.config import CharacterConfig

logger = logging.getLogger(__name__)


class Scenario(BaseModel):
    """A complete game scenario."""

    scene_intro: str = Field(
        ...,
        description="Opening narration shown to the player"
    )
    characters: list[CharacterConfig] = Field(
        ...,
        description="The characters in this scenario"
    )
    theme: str = Field(
        default="space_station",
        description="Theme/setting of the scenario"
    )


def default_scenario() -> Scenario:
    """Return the hardcoded default scenario for testing.

    Later, the Director Agent will replace this with LLM-generated content.
    """
    logger.info("Building default scenario")
    return Scenario(
        theme="space_station",
        scene_intro=(
            "Cargo Bay 3 was vented at 21:00. One of the four people in this room "
            "did it. Interrogate them — you have a limited number of questions. "
            "Then accuse."
        ),
        characters=[
            CharacterConfig(
                name="Captain Reyes",
                role="Station Commander",
                persona="Stern, protocol-focused, suspicious of rule-breakers",
                behavior_style="authoritative",
            ),
            CharacterConfig(
                name="Engineer Okafor",
                role="Systems Engineer",
                persona="Nervous, technical, defensive about competence",
                behavior_style="defensive",
            ),
            CharacterConfig(
                name="Medic Chen",
                role="Chief Medical Officer",
                persona="Empathetic, observant, notices behavioral cues",
                behavior_style="empathetic",
            ),
            CharacterConfig(
                name="Scientist Volkov",
                role="Research Director",
                persona="Arrogant, analytical, dismissive of non-scientists",
                behavior_style="arrogant",
            ),
        ],
    )
