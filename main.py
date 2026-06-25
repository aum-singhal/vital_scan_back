from fastapi import FastAPI, Request
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from core.config import settings
from core.limiter import limiter
from api.routers import vitals, reports, ai

app = FastAPI(title=settings.PROJECT_NAME)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(vitals.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")

@app.get("/api/v1/health/ping", tags=["health"])
@limiter.limit("10/minute")
async def ping(request: Request):
    return {"status": "ok", "service": settings.PROJECT_NAME}
