"""Game engine. Pure functions on GameState dicts — no I/O, no FastAPI."""
import asyncio
import logging
import random
from typing import Any

from core.config import CharacterConfig
from core.config import DIFFICULTY_CONFIG
from core.config import GameConfig
from core.types import AccuseResult
from core.types import AskResult
from core.types import CharacterPublicInfo
from core.types import GameState
from core.types import HistoryEntry
from core.types import OpeningStatement
from core.types import PHASE_ENDED
from core.types import PHASE_INTERROGATION
from core.types import QuestionTurn
from game.agents import AgentFactory
from game.agents import BaseAgent
from game.scenario import Scenario

logger = logging.getLogger(__name__)


def create_game(
    game_id: str,
    scenario: Scenario,
    config: GameConfig | None = None,
) -> GameState:
    """Create a new game instance from a scenario."""
    if config is None:
        config = GameConfig()
        logger.info("Using default game configuration")
    else:
        logger.info("Using custom game configuration: difficulty=%s", config.difficulty)

    characters = _select_imposter(scenario.characters)
    imposter_defense = config.get_imposter_defense()
    logger.info("Imposter defense level: %s", imposter_defense)

    agents: dict[str, BaseAgent] = {}
    character_info: list[CharacterPublicInfo] = []

    for char_config in characters:
        if config.character_models and char_config.name in config.character_models:
            char_config.model = config.character_models[char_config.name]

        defense_for_this_agent = imposter_defense if char_config.is_imposter else None

        agent = AgentFactory.create_agent(
            char_config,
            imposter_defense=defense_for_this_agent,
        )
        agents[char_config.name] = agent

        char_public: CharacterPublicInfo = {
            "name": char_config.name,
            "role": char_config.role,
            "opening_statement": char_config.opening_statement,
        }
        character_info.append(char_public)
        logger.info("Created agent for character '%s'", char_config.name)

    imposter_name = next(c.name for c in characters if c.is_imposter)

    # --- Emit opening statements as history entries ---
    history: list[HistoryEntry] = []
    for char_config in characters:
        if not char_config.opening_statement:
            logger.warning(
                "Character '%s' has no opening_statement — skipping",
                char_config.name,
            )
            continue

        entry: OpeningStatement = {
            "type": "opening_statement",
            "character": char_config.name,
            "statement": char_config.opening_statement,
        }
        history.append(entry)

        agents[char_config.name].add_to_history("assistant", char_config.opening_statement)

        logger.info(
            "Opening statement from '%s': %s",
            char_config.name, char_config.opening_statement[:60],
        )

    game_state: GameState = {
        "game_id": game_id,
        "phase": PHASE_INTERROGATION,
        "questions_left": config.get_questions_budget(),
        "imposter_name": imposter_name,
        "character_info": character_info,
        "agents": agents,
        "conversation_history": history,
        "scene_intro": scenario.scene_intro,
    }

    logger.info(
        "Created game '%s' with %d questions, %d opening statements, imposter is '%s'",
        game_id, game_state["questions_left"], len(history), imposter_name,
    )
    return game_state


def _select_imposter(characters: list[CharacterConfig]) -> list[CharacterConfig]:
    """Randomly assign imposter role to one character."""
    # Clear all existing imposter flags
    chars = [c.model_copy(update={"is_imposter": False}) for c in characters]

    # Randomly select one
    imposter_idx = random.randint(0, len(chars) - 1)
    chars[imposter_idx].is_imposter = True
    logger.info("Selected imposter: %s", chars[imposter_idx].name)
    return chars


async def ask(
    game: GameState,
    question: str,
    addressee: str | None,
) -> AskResult:
    """Handle one player question."""

    # Normalize empty addressee
    if addressee is not None:
        addressee = addressee.strip() or None

    logger.info(
        "Processing question for game '%s': addressee=%s, question=%s",
        game["game_id"], addressee, question[:50],
    )

    if game["phase"] != PHASE_INTERROGATION:
        logger.warning("Attempted to ask question in phase '%s'", game["phase"])
        return {"replies": {}, "error": "Game is not in interrogation phase"}

    if game["questions_left"] <= 0:
        logger.warning("No questions left for game '%s'", game["game_id"])
        return {"replies": {}, "error": "No questions remaining"}

    # Determine which agents to query
    agents: dict[str, BaseAgent] = game["agents"]

    if addressee is None:
        target_agents = agents
        logger.debug("Broadcasting question to all %d agents", len(agents))
    else:
        if addressee not in agents:
            logger.error("Unknown addressee: %s", addressee)
            return {"replies": {}, "error": f"Unknown character: {addressee}"}
        target_agents = {addressee: agents[addressee]}
        logger.debug("Targeting question to agent: %s", addressee)

    # Cross-character awareness: pass last turn's replies into context
    context: dict[str, Any] = {
        "game_id": game["game_id"],
        "conversation_history": game["conversation_history"],
    }
    if game["conversation_history"]:
        last_turn = game["conversation_history"][-1]
        if last_turn["type"] == "question":
            context["last_replies"] = last_turn["replies"]

    tasks = [agent.respond(question, context) for agent in target_agents.values()]
    logger.debug("Launching %d parallel agent tasks", len(tasks))
    responses = await asyncio.gather(*tasks)

    replies: dict[str, str] = dict(zip(target_agents.keys(), responses))

    # Update game state
    game["questions_left"] -= 1

    turn: QuestionTurn = {
        "type": "question",
        "question": question,
        "addressee": addressee,
        "replies": replies,
    }
    game["conversation_history"].append(turn)

    logger.info(
        "Question processed. Questions left: %d. Got %d replies.",
        game["questions_left"], len(replies),
    )
    return {"replies": replies, "error": None}


def accuse(game: GameState, accused: str) -> AccuseResult:
    """Resolve the game with an accusation."""
    logger.info(
        "Accusation in game '%s': accused='%s', imposter='%s'",
        game["game_id"], accused, game["imposter_name"],
    )

    correct = accused == game["imposter_name"]
    game["phase"] = PHASE_ENDED

    result: AccuseResult = {
        "correct": correct,
        "imposter": game["imposter_name"],
        "explanation": "TODO: generated reveal text (will be implemented with Director Agent)",
    }

    logger.info("Game '%s' ended. Correct accusation: %s", game["game_id"], correct)
    return result


def public_view(game: GameState) -> dict[str, Any]:
    """Create a secret-stripped view safe to send to the client.

    Returns:
        Public view without sensitive information
    """
    return {
        "game_id": game["game_id"],
        "phase": game["phase"],
        "questions_left": game["questions_left"],
        "player_names": list(game["agents"].keys()),
        "conversation_history": game["conversation_history"],
    }


def agent_debug_view(game: GameState) -> list[dict[str, Any]]:
    """Extract serializable debug info for all agents in a game."""
    agents: dict[str, BaseAgent] = game.get("agents", {})
    result: list[dict[str, Any]] = []

    for name, agent in agents.items():
        recent_history = agent.conversation_history[-5:]
        result.append({
            "name": agent.config.name,
            "role": agent.config.role,
            "model": agent.config.model,
            "persona": agent.config.persona,
            "behavior_style": agent.config.behavior_style,
            "is_imposter": agent.config.is_imposter,
            "imposter_defense": agent.imposter_defense,
            "knowledge": agent.config.knowledge,
            "guilty_knowledge": agent.config.guilty_knowledge,
            "opening_statement": agent.config.opening_statement,
            "history_length": len(agent.conversation_history),
            "recent_history": recent_history,
        })

    return result


def engine_debug_info() -> dict[str, Any]:
    """Return engine-level constants for inspection."""
    return {
        "difficulty_settings": {
            d.value: {
                "questions": s.questions,
                "imposter_defense": s.imposter_defense,
            }
            for d, s in DIFFICULTY_CONFIG.items()
        },
    }
