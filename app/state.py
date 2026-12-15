import asyncio

_games: dict[str, dict] = {}
_lock = asyncio.Lock()


async def save(game_id: str, game: dict) -> None:
    async with _lock:
        _games[game_id] = game


async def load(game_id: str) -> dict | None:
    return _games.get(game_id)
