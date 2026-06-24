from fastapi import FastAPI, Request
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from core.config import settings
from core.limiter import limiter
from api.routers import vitals, reports, ai
from contextlib import asynccontextmanager
from models.risk_model import load_model as load_risk_model
from models.pattern_model import load_model as load_pattern_model
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_risk_model()
    load_pattern_model()
    risk_size = os.path.getsize(os.path.join(os.path.dirname(__file__), "models", "risk_model.pkl"))
    pattern_size = os.path.getsize(os.path.join(os.path.dirname(__file__), "models", "pattern_model.pt"))
    print(f"Models loaded successfully. Risk model: {risk_size} bytes, Pattern model: {pattern_size} bytes")
    yield

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(vitals.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")

@app.get("/api/v1/health/ping", tags=["health"])
@limiter.limit("10/minute")
async def ping(request: Request):
    return {"status": "ok", "service": settings.PROJECT_NAME}
