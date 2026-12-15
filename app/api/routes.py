from fastapi import APIRouter
from fastapi import Depends

import engine
import state
from api.dependencies import get_game
from api.schemas import AccuseRequest
from api.schemas import AccuseResponse
from api.schemas import AskRequest
from api.schemas import AskResponse

router = APIRouter(prefix="/api/game", tags=["game"])


@router.post("/{game_id}/ask", response_model=AskResponse)
async def ask(
    game_id: str,
    req: AskRequest,
    game: dict = Depends(get_game)
) -> AskResponse:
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
    result = engine.accuse(game, req.accused)
    await state.save(game_id, game)
    return AccuseResponse(**result)


@router.get("/{game_id}/state")
async def game_state(
    game: dict = Depends(get_game)
) -> dict:
    return engine.public_view(game)
