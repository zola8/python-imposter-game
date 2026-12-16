"""Game scenario: what to play."""
import logging

from pydantic import BaseModel
from pydantic import Field

from core.config import CharacterConfig

logger = logging.getLogger(__name__)


class Scenario(BaseModel):
    """A complete game scenario."""
    scene_intro: str = Field(..., description="Opening narration shown to the player")
    characters: list[CharacterConfig] = Field(..., description="The characters in this scenario")
    theme: str = Field(default="space_station", description="Theme/setting of the scenario")


def default_scenario() -> Scenario:
    """Return the hardcoded default scenario for testing.

    Story: Cargo Bay 3 was vented at 21:00. Engineer Okafor did it to cover
    up a life-support mistake. The clues:
      - Reyes saw Okafor near the bay at 20:45 (Okafor claims he was elsewhere)
      - Chen noticed Okafor acting nervous before the incident
      - Volkov heard the venting at exactly 21:00
      - Okafor's cover story places him in life support at 20:45 — contradicts Reyes
    """
    logger.info("Building default scenario")

    return Scenario(
        theme="space_station",
        scene_intro=(
            "Cargo Bay 3 was vented at 21:00. Critical supplies were lost. "
            "Four crew members were in the area. One of them did it. "
            "Interrogate them — you have a limited number of questions. "
            "Then make your accusation."
        ),
        characters=[
            CharacterConfig(
                name="Captain Reyes",
                role="Station Commander",
                persona="Stern, protocol-focused, suspicious of rule-breakers",
                behavior_style="authoritative",
                knowledge=[
                    "I was on the bridge from 20:30 to 21:30 reviewing security logs",
                    "I saw Engineer Okafor walking near Cargo Bay 3 at around 20:45",
                    "Security logs show no forced entry to the cargo bay",
                    "I did NOT see Okafor at 21:00 — only around 20:45",
                ],
                guilty_knowledge=[],
                opening_statement=(
                    "I was on the bridge the entire time from 20:30 to 21:30. "
                    "I can confirm I saw Engineer Okafor near Cargo Bay 3 around 20:45. "
                    "Security logs show no forced entry — whoever did this had access."
                ),
            ),
            CharacterConfig(
                name="Engineer Okafor",
                role="Systems Engineer",
                persona="Nervous, technical, defensive about competence",
                behavior_style="defensive",
                is_imposter=True,
                knowledge=[
                    "I was checking life support systems in Section B at 20:45",
                    "The cargo bay door seal has been faulty for a week",
                    "I reported the seal issue to Captain Reyes but he dismissed it",
                    "I was NOT near Cargo Bay 3 at 20:45 — I was in Section B",
                ],
                guilty_knowledge=[
                    "I vented Cargo Bay 3 at 21:00 to cover up my mistake with the life support system",
                    "I was actually in Cargo Bay 3 at 20:45, NOT in Section B",
                    "The faulty seal story is a lie I invented to shift blame",
                    "My life support mistake would have been discovered — venting the bay destroyed the evidence",
                ],
                opening_statement=(
                    "I was in Section B checking the life support systems around 20:45. "
                    "I've been saying this for a week — the cargo bay door seal is faulty. "
                    "I reported it but nobody listened. Maybe that's what caused the venting."
                ),
            ),
            CharacterConfig(
                name="Medic Chen",
                role="Chief Medical Officer",
                persona="Empathetic, observant, notices behavioral cues",
                behavior_style="empathetic",
                knowledge=[
                    "I was in the medbay from 20:00 to 21:30",
                    "Engineer Okafor came by the medbay around 20:15 looking very nervous",
                    "Okafor's hands were shaking and he kept glancing over his shoulder",
                    "I offered him a sedative but he refused and left quickly",
                    "I did NOT see anyone else act strangely that evening",
                ],
                guilty_knowledge=[],
                opening_statement=(
                    "I was in the medbay all evening. Engineer Okafor stopped by around 20:15 — "
                    "he seemed extremely agitated, hands shaking, kept looking over his shoulder. "
                    "I offered to help but he refused and left. It worried me."
                ),
            ),
            CharacterConfig(
                name="Scientist Volkov",
                role="Research Director",
                persona="Arrogant, analytical, dismissive of non-scientists",
                behavior_style="arrogant",
                knowledge=[
                    "I was in Lab 2 running experiments from 20:00 to 22:00",
                    "I heard the cargo bay venting at exactly 21:00 — my instruments logged it",
                    "Lab 2 is adjacent to Cargo Bay 3 — the sound was unmistakable",
                    "I did NOT see any of the other crew members during that time",
                ],
                guilty_knowledge=[],
                opening_statement=(
                    "I was in Lab 2 running experiments, as always. At precisely 21:00, "
                    "my instruments logged the cargo bay venting. The timing is exact. "
                    "I saw no one else — I work alone, unlike some people here."
                ),
            ),
        ],
    )
