"""
Agent API Routes — HTTP and WebSocket endpoints for the autonomous audit agent.
POST /api/agent/start-audit   → starts an audit session, returns session_id + WS URL
GET  /api/agent/sessions/{id} → poll session status
DELETE /api/agent/sessions/{id} → cancel a session
WS   /ws/agent/{id}           → stream agent events in real time
"""
import asyncio
import json
import logging
from typing import Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from agent.agent_session import AgentSession, SessionStatus
from agent.agent_controller import AgentController
from agent.llm_client import get_llm_client

logger = logging.getLogger("finai_guard.agent_routes")
router = APIRouter(prefix="/agent", tags=["Agent Audit"])
ws_router = APIRouter(tags=["Agent Audit"])


# ── In-memory session store (keyed by session_id) ─────────────────────────────
# For production, replace with Redis.
_sessions: dict[str, AgentSession] = {}
_background_tasks: dict[str, asyncio.Task] = {}


# ── Request / Response schemas ─────────────────────────────────────────────────

class StartAuditRequest(BaseModel):
    project_path: str = Field(..., description="Absolute path to the user's ML project directory.")
    dataset_path: str = Field(..., description="Absolute path to the dataset CSV file.")
    target_column: Optional[str] = Field(None, description="Target/label column name. Agent auto-detects if omitted.")
    sensitive_columns: list[str] = Field(
        default_factory=list,
        description="Sensitive demographic columns for bias checks (e.g. ['age', 'gender']).",
    )


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.post("/start-audit")
async def start_audit(
    request: StartAuditRequest,
    db: Session = Depends(get_db),
):
    """
    Start an autonomous audit session.
    Returns session_id and WebSocket URL for live event streaming.
    """
    # Rate limit: max 5 concurrent sessions
    active = sum(1 for s in _sessions.values() if s.status == SessionStatus.RUNNING)
    if active >= 5:
        raise HTTPException(status_code=429, detail="Too many concurrent audit sessions. Please wait.")

    # Create session
    session = AgentSession(
        session_id="",  # Will be set by SEE on setup
        project_path=request.project_path,
        dataset_path=request.dataset_path,
        target_column=request.target_column or "",
        sensitive_columns=request.sensitive_columns,
    )
    # Generate session ID upfront
    import uuid
    session.session_id = f"ses_{uuid.uuid4().hex[:12]}"

    _sessions[session.session_id] = session

    # Build controller + launch background task
    try:
        llm_client = get_llm_client()
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

    controller = AgentController(db=db, llm_client=llm_client)

    task = asyncio.create_task(controller.run(session))
    _background_tasks[session.session_id] = task

    logger.info("Agent audit started: session=%s project=%s", session.session_id, request.project_path)

    return {
        "session_id": session.session_id,
        "status": "started",
        "websocket_url": f"ws://localhost:8000/ws/agent/{session.session_id}",
        "poll_url": f"/api/agent/sessions/{session.session_id}",
    }


@router.get("/sessions/{session_id}")
async def get_session_status(session_id: str):
    """Poll the current status of an audit session (fallback for non-WS clients)."""
    session = _sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")
    return session.to_status_dict()


@router.delete("/sessions/{session_id}")
async def cancel_session(session_id: str):
    """Cancel a running audit session."""
    session = _sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found.")

    task = _background_tasks.get(session_id)
    if task and not task.done():
        task.cancel()

    session.mark_cancelled()
    return {"session_id": session_id, "status": "cancelled"}


# ── WebSocket streaming ────────────────────────────────────────────────────────

@ws_router.websocket("/ws/agent/{session_id}")
async def websocket_agent_stream(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint that streams agent events in real time.
    Client connects immediately after POST /start-audit.
    Events are JSON objects with a "type" field.
    """
    await websocket.accept()

    session = _sessions.get(session_id)
    if not session:
        await websocket.send_json({"type": "error", "message": f"Session '{session_id}' not found."})
        await websocket.close()
        return

    logger.info("WebSocket connected for session: %s", session_id)

    try:
        while True:
            # Wait for next event from the agent (30s timeout = heartbeat)
            event = await session.get_next_event(timeout=30.0)

            if event is None:
                # Heartbeat ping to keep connection alive
                await websocket.send_json({"type": "ping"})
                # Check if session is done
                if session.status in (SessionStatus.COMPLETE, SessionStatus.FAILED, SessionStatus.CANCELLED):
                    break
                continue

            await websocket.send_json(event)

            # Close WS if session reached a terminal state
            if event.get("type") in ("complete", "failed", "cancelled"):
                break

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected for session: %s", session_id)
    except Exception as e:
        logger.error("WebSocket error for session %s: %s", session_id, e)
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass
