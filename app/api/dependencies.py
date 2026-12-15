import logging

from fastapi import HTTPException

from core.types import GameState
from game import state

logger = logging.getLogger(__name__)


async def get_game(game_id: str) -> GameState:
    """FastAPI dependency to load a game or raise 404. """
    game = await state.load(game_id)
    if game is None:
        logger.warning("Game not found: %s", game_id)
        raise HTTPException(status_code=404, detail="game not found")
    return game
