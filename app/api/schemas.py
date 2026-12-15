from pydantic import BaseModel


class StartResponse(BaseModel):
    game_id: str
    scene: str  # intro text shown by the UI


class AskRequest(BaseModel):
    question: str
    addressee: str | None = None  # character name, or None = "everyone"


class AskResponse(BaseModel):
    questions_left: int
    replies: dict[str, str]  # {character name: reply text}


class AccuseRequest(BaseModel):
    accused: str  # character name


class AccuseResponse(BaseModel):
    correct: bool
    imposter: str
    explanation: str  # why the imposter was guilty
