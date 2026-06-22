"""
FinAI Guard – Responsible AI Governance Platform for Financial ML Models
FastAPI Backend Entry Point
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.db.database import create_tables
from app.api import dataset_routes, model_routes, evaluation_routes, report_routes, dashboard_routes
from app.core.config import CHARTS_DIR

app = FastAPI(
    title="FinAI Guard API",
    description="Responsible AI Governance Platform for Financial ML Models",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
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
    print("✅ FinAI Guard API started. Database tables ready.")
