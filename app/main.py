import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.debug import router as debug_router
from api.routes import router
from core.config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)
logger.info("Starting Imposter Game application")

app = FastAPI(title="Imposter Game")

_allowed_origins = [
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
