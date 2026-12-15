import logging

from fastapi import HTTPException

import state

logger = logging.getLogger(__name__)


def get_game(game_id: str) -> dict:
    """FastAPI dependency to load a game or raise 404."""
    game = state.load(game_id)
    if game is None:
        logger.warning("Game not found: %s", game_id)
        raise HTTPException(status_code=404, detail="game not found")
    return game
