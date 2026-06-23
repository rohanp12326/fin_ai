"""
Agent Session — maintains the state of a single audit session:
step log, WebSocket queue, sandbox reference, current status.
"""
import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Any
from agent.sandbox.see import SandboxExecutionEnvironment


class SessionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETE = "complete"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class AgentStep:
    step_num: int
    thought: str
    tool: str
    args: dict
    result: Any = None
    status: str = "running"     # "running" | "ok" | "error"
    duration_ms: float = 0.0
    timestamp: float = field(default_factory=time.time)

    def to_event(self) -> dict:
        return {
            "type": "step",
            "step_num": self.step_num,
            "thought": self.thought,
            "tool": self.tool,
            "status": self.status,
            "duration_ms": round(self.duration_ms, 1),
            "timestamp": self.timestamp,
        }

    def to_output_event(self) -> dict:
        """Summarised tool output event (truncated to avoid flooding the WS)."""
        result_summary = ""
        if isinstance(self.result, dict):
            # Show only a concise summary
            if self.result.get("error"):
                result_summary = f"ERROR: {self.result['error']}"
            elif self.result.get("success") is False:
                result_summary = f"FAILED: {self.result.get('stderr', '')[:200]}"
            else:
                # Collapse large lists
                preview = {}
                for k, v in self.result.items():
                    if isinstance(v, list) and len(v) > 5:
                        preview[k] = f"[{len(v)} items]"
                    elif isinstance(v, str) and len(v) > 300:
                        preview[k] = v[:300] + "..."
                    else:
                        preview[k] = v
                import json
                result_summary = json.dumps(preview, default=str)[:500]
        elif self.result is not None:
            result_summary = str(self.result)[:300]

        return {
            "type": "tool_output",
            "tool": self.tool,
            "summary": result_summary,
        }


class AgentSession:
    """
    Manages the state and event queue for a single agent audit session.
    Each WebSocket client subscribes to this session's event queue.
    """

    MAX_STEPS = 25

    def __init__(
        self,
        session_id: str,
        project_path: str,
        dataset_path: str,
        target_column: Optional[str],
        sensitive_columns: list[str],
    ):
        self.session_id = session_id
        self.project_path = project_path
        self.dataset_path = dataset_path
        self.target_column = target_column or ""
        self.sensitive_columns = sensitive_columns

        self.status: SessionStatus = SessionStatus.PENDING
        self.steps: list[AgentStep] = []
        self.current_step: int = 0
        self.model_run_id: Optional[str] = None
        self.failure_reason: Optional[str] = None

        self.see: Optional[SandboxExecutionEnvironment] = None

        # Async queue for WebSocket streaming
        self._event_queue: asyncio.Queue = asyncio.Queue()
        self._started_at: float = time.time()

    # ── Step management ────────────────────────────────────────────────────────

    def begin_step(self, thought: str, tool: str, args: dict) -> AgentStep:
        self.current_step += 1
        step = AgentStep(
            step_num=self.current_step,
            thought=thought,
            tool=tool,
            args=args,
        )
        self.steps.append(step)
        self._emit(step.to_event())
        return step

    def complete_step(self, step: AgentStep, result: Any, success: bool = True):
        step.result = result
        step.status = "ok" if success else "error"
        step.duration_ms = (time.time() - step.timestamp) * 1000
        self._emit(step.to_output_event())

    def emit_warning(self, message: str):
        self._emit({"type": "warning", "message": message})

    def emit_info(self, message: str):
        self._emit({"type": "info", "message": message})

    # ── Terminal states ────────────────────────────────────────────────────────

    def mark_complete(self, model_run_id: str):
        self.status = SessionStatus.COMPLETE
        self.model_run_id = model_run_id
        self._emit({
            "type": "complete",
            "model_run_id": model_run_id,
            "session_id": self.session_id,
            "total_steps": self.current_step,
        })

    def mark_failed(self, reason: str):
        self.status = SessionStatus.FAILED
        self.failure_reason = reason
        self._emit({
            "type": "failed",
            "reason": reason,
            "session_id": self.session_id,
            "step": self.current_step,
        })

    def mark_cancelled(self):
        self.status = SessionStatus.CANCELLED
        self._emit({"type": "cancelled", "session_id": self.session_id})

    # ── Limit checks ──────────────────────────────────────────────────────────

    def is_over_limit(self) -> bool:
        return self.current_step >= self.MAX_STEPS

    # ── Event streaming ───────────────────────────────────────────────────────

    def _emit(self, event: dict):
        """Put an event on the async queue for WebSocket consumers."""
        try:
            self._event_queue.put_nowait(event)
        except asyncio.QueueFull:
            pass  # Drop if nobody is consuming (e.g. no WS connected)

    async def get_next_event(self, timeout: float = 30.0) -> Optional[dict]:
        """Wait for the next event (used by WebSocket handler)."""
        try:
            return await asyncio.wait_for(self._event_queue.get(), timeout=timeout)
        except asyncio.TimeoutError:
            return None

    # ── Summary ───────────────────────────────────────────────────────────────

    def to_status_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "status": self.status,
            "current_step": self.current_step,
            "max_steps": self.MAX_STEPS,
            "model_run_id": self.model_run_id,
            "failure_reason": self.failure_reason,
            "elapsed_seconds": round(time.time() - self._started_at, 1),
            "steps_log": [
                {
                    "step_num": s.step_num,
                    "thought": s.thought,
                    "tool": s.tool,
                    "status": s.status,
                    "duration_ms": s.duration_ms,
                }
                for s in self.steps
            ],
        }
