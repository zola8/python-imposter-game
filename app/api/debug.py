import logging

from fastapi import APIRouter
from fastapi import HTTPException

from game.engine import agent_debug_view
from game.engine import engine_debug_info
from game.state import clear_all
from game.state import delete
from game.state import list_all
from game.state import load

router = APIRouter(prefix="/api/debug", tags=["debug"])
logger = logging.getLogger(__name__)


@router.get("/state")
async def list_all_games() -> dict:
    """List all active games with sanitized agent info."""
    logger.info("Debug: listing all games")
    games = await list_all()

    result = {}
    for game_id, game in games.items():
        result[game_id] = {
            "game_id": game["game_id"],
            "phase": game["phase"],
            "questions_left": game["questions_left"],
            "imposter_name": game["imposter_name"],
            "character_count": len(game["agents"]),
            "history_length": len(game["conversation_history"]),
            "agents": agent_debug_view(game),
        }

    return {
        "total_games": len(result),
        "games": result,
    }


@router.get("/state/{game_id}")
async def get_game_details(game_id: str) -> dict:
    """Detailed view of a single game including full agent state."""
    logger.info("Debug: inspecting game '%s'", game_id)
    game = await load(game_id)

    if game is None:
        raise HTTPException(status_code=404, detail="game not found")

    return {
        "game_id": game["game_id"],
        "phase": game["phase"],
        "questions_left": game["questions_left"],
        "imposter_name": game["imposter_name"],
        "character_info": game["character_info"],
        "conversation_history": game["conversation_history"],
        "agents": agent_debug_view(game),
    }


@router.post("/generate-scenario")
async def test_director(theme: str = "space_station") -> dict:
    """Test the Director Agent by generating a scenario."""
    from game.director import generate_scenario

    logger.info("Debug: testing Director Agent with theme '%s'", theme)
    scenario = await generate_scenario(theme)

    return {
        "theme": scenario.theme,
        "scene_intro": scenario.scene_intro,
        "character_count": len(scenario.characters),
        "characters": [
            {
                "name": c.name,
                "role": c.role,
                "is_imposter": c.is_imposter,
                "knowledge_count": len(c.knowledge),
                "opening_statement": c.opening_statement,
            }
            for c in scenario.characters
        ],
    }


@router.get("/engine")
async def get_engine_info() -> dict:
    """Return engine constants, default characters, and difficulty settings."""
    logger.info("Debug: returning engine info")
    return engine_debug_info()


@router.delete("/state")
async def clear_all_games() -> dict:
    """Clear all games from the in-memory store."""
    logger.warning("Debug: clearing ALL games")
    count = await clear_all()
    return {"cleared": count}


@router.delete("/state/{game_id}")
async def delete_game(game_id: str) -> dict:
    """Delete a single game by ID."""
    logger.info("Debug: deleting game '%s'", game_id)
    deleted = await delete(game_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="game not found")

    return {"deleted": game_id}


@router.get("/ollama-status")
async def check_ollama_status() -> dict:
    """Check if Ollama is running and list available models."""
    try:
        from game.ollama_agent import get_client
        client = get_client()

        # Try to list models
        response = await client.list()
        models = [m.model for m in response.get("models", [])]

        return {
            "status": "ok",
            "models": models,
            "count": len(models),
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "hint": "Make sure Ollama is running: ollama serve",
        }
