"""FastAPI application entrypoint with lifespan DB init, security headers, and static UI serving."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router as api_router
from app.config import get_settings
from app.db.database import db_session, init_db
from app.portfolio.engine import portfolio_engine
from app.schemas import PortfolioCreateRequest


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    # Seed a default virtual paper portfolio if none exists so evaluators can inspect immediately
    if not portfolio_engine.list_portfolios():
        portfolio_engine.create_portfolio(
            PortfolioCreateRequest(name="Retail Paper Desk (₹10L Virtual)", initial_cash_inr=1000000.0)
        )
    yield


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Autonomous AI Research Desk for Indian Retail Investors (PROMPTWAVES 2026). "
        "Features 10-role multi-agent debate, passage-level citations, calibrated probabilistic "
        "forecasts, prompt-injection defense, virtual INR paper portfolio, and live Market Shock injection."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error occurred.", "error_type": type(exc).__name__},
    )


@app.get("/health", tags=["System"])
def health_check() -> dict:
    db_ok = False
    try:
        with db_session() as conn:
            conn.execute("SELECT 1").fetchone()
            db_ok = True
    except Exception:
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "version": settings.app_version,
        "eval_mode": settings.eval_mode,
        "database": "connected" if db_ok else "error",
        "paper_trading_only": True,
    }


app.include_router(api_router)

# Serve built React frontend in production / Docker / Cloud Run when present
_FRONTEND_DIST = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    _ASSETS_DIR = _FRONTEND_DIST / "assets"
    if _ASSETS_DIR.is_dir():
        app.mount("/assets", StaticFiles(directory=str(_ASSETS_DIR)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa_fallback(full_path: str):
        candidate = _FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(_FRONTEND_DIST / "index.html"))
