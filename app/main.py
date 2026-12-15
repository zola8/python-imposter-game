"""FastAPI application layer.

Thin: all game logic lives in engine.py, storage in state.py.
This module only maps HTTP requests <-> engine calls, and serves the
static front end.

Endpoints:
    POST /api/game/start           -> create game, return intro scene
    POST /api/game/{id}/ask        -> {question, addressee} -> replies
    POST /api/game/{id}/accuse     -> {accused} -> verdict + reveal
    GET  /api/game/{id}/state      -> stripped public view
    GET  /                        -> static/index.html
"""

import uuid
from pathlib import Path

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import engine
import state

app = FastAPI(title="Imposter Game")

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory="static"), name="static")


# ---------- request / response schemas ----------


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


# ---------- endpoints ----------


@app.get("/")
def index() -> FileResponse:
    """Serve the game UI."""
    return FileResponse("../static/index.html")


@app.post("/api/game/start", response_model=StartResponse)
async def start_game() -> StartResponse:
    game_id = str(uuid.uuid4())
    game = engine.create_game(game_id)
    state.save(game_id, game)
    return StartResponse(game_id=game_id, scene=engine.SCENE_INTRO)


@app.post("/api/game/{game_id}/ask", response_model=AskResponse)
async def ask(game_id: str, req: AskRequest) -> AskResponse:
    game = state.load(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="game not found")

    result = await engine.ask(game, req.question, req.addressee)
    state.save(game_id, game)
    return AskResponse(
        questions_left=game["questions_left"],
        replies=result["replies"],
    )


@app.post("/api/game/{game_id}/accuse", response_model=AccuseResponse)
async def accuse(game_id: str, req: AccuseRequest) -> AccuseResponse:
    game = state.load(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="game not found")

    result = engine.accuse(game, req.accused)
    state.save(game_id, game)
    return AccuseResponse(**result)


@app.get("/api/game/{game_id}/state")
async def game_state(game_id: str) -> dict:
    """Public (secret-stripped) view of the game — the UI polls this."""
    game = state.load(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail="game not found")
    return engine.public_view(game)


if __name__ == "__main__":
    import uvicorn

    print("http://localhost:8080/docs")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8080, reload=True)
