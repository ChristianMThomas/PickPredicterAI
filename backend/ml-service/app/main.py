from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.models.predictor import PropPredictor
from app.routers import games, predictions, players, props

predictor: PropPredictor = None  # type: ignore[assignment]


@asynccontextmanager
async def lifespan(app: FastAPI):
    global predictor
    predictor = PropPredictor()
    yield


app = FastAPI(
    title="PickPredictAI ML Service",
    description="Data-driven NBA player prop predictions. For educational use only.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(games.router)
app.include_router(predictions.router)
app.include_router(players.router)
app.include_router(props.router)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": predictor is not None and predictor._model is not None}
