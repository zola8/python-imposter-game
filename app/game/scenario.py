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
    """Child-friendly scenario: someone ate the captain's cookies."""
    return Scenario(
        theme="space_station",
        scene_intro=(
            "Oh no! Someone ate the Captain's special cookies from the kitchen! "
            "The cookie jar is empty. Four crew members were nearby. "
            "One of them ate the cookies. Ask questions and find out who did it!"
        ),
        characters=[
            CharacterConfig(
                name="Captain Reyes",
                role="Station Captain",
                persona="Kind but strict, loves rules",
                behavior_style="friendly but firm",
                knowledge=[
                    "I was on the bridge from 8:30 to 9:30",
                    "I saw Engineer Okafor near the kitchen around 8:45",
                    "The kitchen door was locked, but someone had the key",
                ],
                guilty_knowledge=[],
                opening_statement=(
                    "I was on the bridge the whole time. I saw Engineer Okafor "
                    "near the kitchen around 8:45. Someone used a key to get in."
                ),
            ),
            CharacterConfig(
                name="Engineer Okafor",
                role="Engineer",
                persona="Shy, loves fixing things, gets nervous easily",
                behavior_style="quiet and nervous",
                is_imposter=True,
                knowledge=[  # Cover story
                    "I was fixing the lights in the hallway at 8:45",
                    "I was NOT near the kitchen",
                    "I don't have a key to the kitchen",
                ],
                guilty_knowledge=[  # Truth
                    "I ate the cookies at 8:45",
                    "I used my master key to open the kitchen",
                    "I hid the empty jar behind the storage boxes",
                ],
                opening_statement=(
                    "I... um... I was fixing the lights in the hallway. "
                    "I wasn't near the kitchen at all. I don't even have a key."
                ),
            ),
            CharacterConfig(
                name="Medic Chen",
                role="Doctor",
                persona="Caring, notices when people are upset",
                behavior_style="warm and observant",
                knowledge=[
                    "I was in the medical bay from 8:00 to 9:30",
                    "Engineer Okafor came by at 8:15 looking very nervous",
                    "Okafor's hands had cookie crumbs on them",
                    "I asked if he was okay but he ran away quickly",
                ],
                guilty_knowledge=[],
                opening_statement=(
                    "I was in the medical bay all evening. Engineer Okafor "
                    "stopped by around 8:15. He looked very nervous and had "
                    "cookie crumbs on his hands. He left quickly when I asked "
                    "if he was okay."
                ),
            ),
            CharacterConfig(
                name="Scientist Volkov",
                role="Scientist",
                persona="Smart, a bit grumpy, loves experiments",
                behavior_style="grumpy but helpful",
                knowledge=[
                    "I was in the lab doing experiments from 8:00 to 10:00",
                    "I heard the kitchen door open at exactly 8:45",
                    "My lab is right next to the kitchen",
                    "I didn't see who it was, but it sounded like someone with heavy boots",
                ],
                guilty_knowledge=[],
                opening_statement=(
                    "I was in my lab working. At exactly 8:45, I heard the "
                    "kitchen door open. Someone with heavy boots went in. "
                    "I didn't see who it was."
                ),
            ),
        ],
    )
