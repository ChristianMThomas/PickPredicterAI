from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.models.predictor import SportPredictor
from app.routers import games, predictions

# Global predictor instance — loaded once at startup
predictor: SportPredictor = None  # type: ignore[assignment]


@asynccontextmanager
async def lifespan(app: FastAPI):
    global predictor
    predictor = SportPredictor()
    yield
    # Cleanup (none needed)


app = FastAPI(
    title="PickPredictAI ML Service",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(games.router)
app.include_router(predictions.router)


@app.get("/health")
def health():
    return {"status": "ok"}
