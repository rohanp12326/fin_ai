"""
FinAI Guard – Responsible AI Governance Platform for Financial ML Models
FastAPI Backend Entry Point
"""
import os
import time
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.db.database import create_tables
from app.api import dataset_routes, model_routes, evaluation_routes, report_routes, dashboard_routes
from app.api import agent_routes
from app.core.config import CHARTS_DIR
from app.core.logger import setup_logging

# Initialize logging configuration immediately on startup
setup_logging()
logger = logging.getLogger("finai_guard.main")

app = FastAPI(
    title="FinAI Guard API",
    description="Responsible AI Governance Platform for Financial ML Models",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# ── Logging Middleware ────────────────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    HTTP middleware to log incoming request parameters, status code,
    execution latency, and tracebacks of unhandled exceptions.
    """
    start_time = time.time()
    path = request.url.path
    method = request.method
    client_host = request.client.host if request.client else "unknown"
    
    logger.info("Incoming Request: %s %s from client %s", method, path, client_host)
    
    try:
        response = await call_next(request)
        process_time = (time.time() - start_time) * 1000
        logger.info(
            "Response: %s %s - Status: %d - Duration: %.2fms",
            method, path, response.status_code, process_time
        )
        return response
    except Exception as e:
        process_time = (time.time() - start_time) * 1000
        logger.error(
            "Unhandled Exception: %s %s - Duration: %.2fms - Error: %s",
            method, path, process_time, str(e), exc_info=True
        )
        raise e

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(dataset_routes.router, prefix="/api")
app.include_router(model_routes.router, prefix="/api")
app.include_router(evaluation_routes.router, prefix="/api")
app.include_router(report_routes.router, prefix="/api")
app.include_router(dashboard_routes.router, prefix="/api")
app.include_router(agent_routes.router, prefix="/api")

# WebSocket agent stream (no /api prefix — WS path is /ws/agent/{session_id})
app.include_router(agent_routes.ws_router, prefix="")



# ── Chart file serving ────────────────────────────────────────────────────────
@app.get("/api/charts/{filename}")
def serve_chart(filename: str):
    """Serve generated chart images."""
    path = os.path.join(CHARTS_DIR, filename)
    if not os.path.exists(path):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Chart not found")
    return FileResponse(path=path, media_type="image/png")


# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "FinAI Guard API", "version": "1.0.0"}


# ── Startup: Create DB tables ─────────────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    create_tables()
    logger.info("✅ FinAI Guard API started. Database tables ready.")
