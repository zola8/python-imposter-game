import logging
import uuid

from fastapi import APIRouter
from fastapi import Depends

from game import engine
from game import state
from api.dependencies import get_game
from api.schemas import AccuseRequest
from api.schemas import AccuseResponse
from api.schemas import AskRequest
from api.schemas import AskResponse
from api.schemas import CharacterInfo
from api.schemas import GameStateResponse
from api.schemas import StartRequest
from api.schemas import StartResponse

router = APIRouter(prefix="/api/game", tags=["game"])

logger = logging.getLogger(__name__)


@router.post("/start", response_model=StartResponse)
async def start_game(req: StartRequest) -> StartResponse:
    """Start a new game with optional configuration."""
    game_id = str(uuid.uuid4())
    logger.info("Starting new game: %s", game_id)

    game = engine.create_game(game_id, req.config)
    await state.save(game_id, game)

    logger.info("Game '%s' created and saved", game_id)
    return StartResponse(
        game_id=game_id,
        scene=engine.SCENE_INTRO,
        characters=[CharacterInfo(**c) for c in game["character_info"]],
        questions_budget=game["questions_left"]
    )


@router.post("/{game_id}/ask", response_model=AskResponse)
async def ask(
    game_id: str,
    req: AskRequest,
    game: dict = Depends(get_game)
) -> AskResponse:
    """Ask a question to one or all characters."""
    logger.info("Processing ask request for game '%s'", game_id)

    result = await engine.ask(game, req.question, req.addressee)
    await state.save(game_id, game)

    return AskResponse(
        questions_left=game["questions_left"],
        replies=result["replies"],
    )


@router.post("/{game_id}/accuse", response_model=AccuseResponse)
async def accuse(
    game_id: str,
    req: AccuseRequest,
    game: dict = Depends(get_game)
) -> AccuseResponse:
    """Accuse a character."""
    logger.info("Processing accusation for game '%s'", game_id)

    result = engine.accuse(game, req.accused)
    await state.save(game_id, game)

    return AccuseResponse(**result)


@router.get("/{game_id}/state", response_model=GameStateResponse)
async def game_state(
    game_id: str,
    game: dict = Depends(get_game)
) -> GameStateResponse:
    """Get public game state."""
    logger.debug("Returning public view for game '%s'", game_id)
    return GameStateResponse(**engine.public_view(game))
