import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.debug import router as debug_router
from api.routes import router
from core.config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)
logger.info("Starting Imposter Game application")

# load_dotenv()
# OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY")

app = FastAPI(title="Imposter Game")

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(router)
app.include_router(debug_router)


@app.get("/")
def index() -> FileResponse:
    """Serve the game UI."""
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    print("Starting server at http://localhost:8080/docs")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8080, reload=True)
