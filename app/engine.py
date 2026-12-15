"""Game engine. Pure functions on plain dicts — no I/O, no FastAPI.

Game state shape:
    {
        "game_id": str,
        "phase": "interrogation" | "accusation" | "ended",
        "questions_left": int,
        "imposter_name": str,          # server-side only, never sent to UI
        "players": { name: {"role", "persona", "secret", "history"} },
    }
"""

QUESTION_BUDGET = 15

SCENE_INTRO = (
    "Cargo Bay 3 was vented at 21:00. One of the four people in this room "
    "did it. Interrogate them — you have a limited number of questions. "
    "Then accuse."
)


def create_game(game_id: str) -> dict:
    """Pick an imposter at random, assign secrets, return initial state."""
    # TODO Step 2: real role assignment + per-character secrets.
    return {
        "game_id": game_id,
        "phase": "interrogation",
        "questions_left": QUESTION_BUDGET,
        "imposter_name": "?",  # chosen randomly in Step 2
        "players": {},  # populated in Step 2
    }


async def ask(game: dict, question: str, addressee: str | None) -> dict:
    """Handle one player question.

    addressee: character name, or None = "everyone".
    Decrements questions_left, fans out to addressed agents IN PARALLEL
    (asyncio.gather), returns {"replies": {name: reply_text}}.
    """
    # TODO Step 2: guard phase/budget, route to agents, real replies.
    game["questions_left"] -= 1
    return {"replies": {}}


def accuse(game: dict, accused: str) -> dict:
    """Resolve the game. Returns verdict + safe reveal payload."""
    # TODO Step 2: real verdict against game["imposter_name"].
    game["phase"] = "ended"
    return {
        "correct": False,
        "imposter": game["imposter_name"],
        "explanation": "TODO: generated reveal text in Step 2",
    }


def public_view(game: dict) -> dict:
    """Secret-stripped view safe to send to the client."""
    return {
        "game_id": game["game_id"],
        "phase": game["phase"],
        "questions_left": game["questions_left"],
        "player_names": list(game["players"].keys()),
    }
