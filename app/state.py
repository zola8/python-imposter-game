"""In-memory game store. Swap for Redis/DynamoDB later"""

_games: dict[str, dict] = {}


def save(game_id: str, game: dict) -> None:
    _games[game_id] = game


def load(game_id: str) -> dict | None:
    return _games.get(game_id)
