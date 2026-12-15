from pydantic import BaseModel

from config import GameConfig


class StartRequest(BaseModel):
    config: GameConfig | None = None


class StartResponse(BaseModel):
    game_id: str
    scene: str


class AskRequest(BaseModel):
    question: str
    addressee: str | None = None


class AskResponse(BaseModel):
    questions_left: int
    replies: dict[str, str]


class AccuseRequest(BaseModel):
    accused: str  # character name


class AccuseResponse(BaseModel):
    correct: bool
    imposter: str
    explanation: str  # why the imposter was guilty
