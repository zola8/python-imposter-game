import logging

from fastapi import APIRouter
from fastapi import HTTPException

import engine
import state

router = APIRouter(prefix="/api/debug", tags=["debug"])
logger = logging.getLogger(__name__)


@router.get("/state")
async def list_all_games() -> dict:
    """List all active games with sanitized agent info."""
    logger.info("Debug: listing all games")
    games = await state.list_all()

    result = {}
    for game_id, game in games.items():
        result[game_id] = {
            "game_id": game["game_id"],
            "phase": game["phase"],
            "questions_left": game["questions_left"],
            "imposter_name": game["imposter_name"],
            "character_count": len(game["agents"]),
            "history_length": len(game["conversation_history"]),
            "agents": engine.agent_debug_view(game),
        }

    return {
        "total_games": len(result),
        "games": result,
    }


@router.get("/state/{game_id}")
async def get_game_details(game_id: str) -> dict:
    """Detailed view of a single game including full agent state."""
    logger.info("Debug: inspecting game '%s'", game_id)
    game = await state.load(game_id)

    if game is None:
        raise HTTPException(status_code=404, detail="game not found")

    return {
        "game_id": game["game_id"],
        "phase": game["phase"],
        "questions_left": game["questions_left"],
        "imposter_name": game["imposter_name"],
        "character_info": game["character_info"],
        "conversation_history": game["conversation_history"],
        "agents": engine.agent_debug_view(game),
    }


@router.get("/engine")
async def get_engine_info() -> dict:
    """Return engine constants, default characters, and difficulty settings."""
    logger.info("Debug: returning engine info")
    return engine.engine_debug_info()


@router.delete("/state")
async def clear_all_games() -> dict:
    """Clear all games from the in-memory store."""
    logger.warning("Debug: clearing ALL games")
    count = await state.clear_all()
    return {"cleared": count}


@router.delete("/state/{game_id}")
async def delete_game(game_id: str) -> dict:
    """Delete a single game by ID."""
    logger.info("Debug: deleting game '%s'", game_id)
    deleted = await state.delete(game_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="game not found")

    return {"deleted": game_id}
