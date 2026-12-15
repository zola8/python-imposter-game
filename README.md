# python-imposter-game

A chat-based interrogation game. You are locked in a room with 4 AI characters.
One of them is secretly the imposter. Interrogate them (limited questions) and
find the imposter before you run out.

## Architecture

- **Backend:** FastAPI (async, fans out questions to all addressed agents in parallel)
- **Agents:** Ollama (local LLM), one agent per character
- **State:** in-memory dicts (swap for Redis/DynamoDB later without engine changes)
- **Front end:** static HTML/JS served by FastAPI

## Prerequisites

- Python 3.11+
- [Ollama](https://ollama.com) running locally (`ollama serve`) with a model pulled, e.g.:
  `ollama pull llama3.1:8b`

```shell
pip install -r requirements.txt
```
