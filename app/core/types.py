from typing import TypedDict


class Message(TypedDict):
    """A single message in a conversation history.  """
    role: str  # "user", "assistant", or "system"
    content: str


class QuestionTurn(TypedDict):
    """A single turn in the conversation history (player question + replies)."""
    type: str  # always "question"
    question: str
    addressee: str | None
    replies: dict[str, str]


class CharacterPublicInfo(TypedDict):
    """Public character information (no secrets).

    Used by engine to build UI-safe character lists.
    """
    name: str
    role: str
