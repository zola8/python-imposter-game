"""In-memory game store. Swap for Redis/DynamoDB later."""
import asyncio
import logging
from typing import Any

logger = logging.getLogger(__name__)

_games: dict[str, dict[str, Any]] = {}
_lock = asyncio.Lock()


async def save(game_id: str, game: dict[str, Any]) -> None:
    """Save game state asynchronously."""
    async with _lock:
        _games[game_id] = game
        logger.debug("Saved game '%s'", game_id)


async def load(game_id: str) -> dict[str, Any] | None:
    """Load game state asynchronously."""
    return _games.get(game_id)


async def list_all() -> dict[str, dict[str, Any]]:
    """Return a shallow copy of all games (for debug inspection)."""
    async with _lock:
        return dict(_games)


async def delete(game_id: str) -> bool:
    """Delete a single game. Returns True if it existed."""
    async with _lock:
        if game_id in _games:
            del _games[game_id]
            logger.info("Deleted game '%s'", game_id)
            return True
        logger.warning("Attempted to delete non-existent game '%s'", game_id)
        return False


async def clear_all() -> int:
    """Clear all games. Returns the number of games removed."""
    async with _lock:
        count = len(_games)
        _games.clear()
        logger.info("Cleared all games (count=%d)", count)
        return count
