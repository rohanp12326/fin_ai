"""
Agent Controller — the ReAct loop.
Connects the LLM brain to the tool surface and manages the Thought → Action → Observation cycle.
"""
import os
import json
import logging
from typing import Optional, Any
from sqlalchemy.orm import Session

from agent.agent_session import AgentSession, SessionStatus
from agent.sandbox.see import SandboxExecutionEnvironment
from agent.tool_registry import TOOL_SCHEMAS
from agent.prompts.system_prompt import build_system_prompt

# Tool implementations
from agent.tools import filesystem_tools as fs
from agent.tools import shell_tools as sh
from agent.tools import environment_tools as env
from agent.tools import analysis_tools as ana
from agent.tools import governance_tools as gov

logger = logging.getLogger("finai_guard.agent")


class AgentController:
    """
    Orchestrates the full ReAct loop for one audit session.
    Runs fully autonomously — no fixed pipeline.
    The LLM decides every step based on what it observes.
    """

    def __init__(self, db: Session, llm_client):
        self.db = db
        self.llm = llm_client  # LLM client with function-calling support

    # ── Main entry ─────────────────────────────────────────────────────────────

    async def run(self, session: AgentSession) -> None:
        """
        Run the full ReAct loop for the given session.
        Emits events to session.event_queue throughout.
        This method is run in a background asyncio task.
        """
        session.status = SessionStatus.RUNNING
        session.emit_info(f"🚀 Agent starting. Session: {session.session_id}")

        # ── Phase 0: Set up sandbox ────────────────────────────────────────────
        see = SandboxExecutionEnvironment()
        try:
            paths = see.setup(session.project_path, session.dataset_path)
            session.see = see
            session.emit_info(f"📦 Sandbox ready. Workspace: {paths['workspace']}")
        except FileNotFoundError as e:
            session.mark_failed(str(e))
            return

        # ── Phase 1: Build LLM conversation ───────────────────────────────────
        system_prompt = build_system_prompt(
            project_path=session.project_path,
            dataset_path=session.dataset_path,
            target_column=session.target_column,
            sensitive_columns=session.sensitive_columns,
            workspace=see.workspace,
            max_steps=AgentSession.MAX_STEPS,
        )

        messages = [{"role": "user", "content": "Start the audit. Explore the project and produce governance predictions."}]

        # ── Phase 2: ReAct loop ────────────────────────────────────────────────
        model_run_id: Optional[str] = None

        while not session.is_over_limit():
            try:
                # Ask the LLM what to do next
                response = await self._llm_call(system_prompt, messages)

                if response is None:
                    session.mark_failed("LLM returned no response.")
                    break

                # Check if LLM wants to call a tool
                tool_call = response.get("tool_call")
                text = response.get("text", "")

                if not tool_call:
                    # LLM produced text without a tool call — it may be reasoning aloud or done
                    session.emit_info(f"💬 Agent: {text[:200]}")
                    messages.append({"role": "assistant", "content": text})

                    # Check if it declared completion
                    if model_run_id and any(phrase in text.lower() for phrase in [
                        "audit complete", "governance audit done", "report generated",
                        "task complete", "finished", "all done"
                    ]):
                        session.mark_complete(model_run_id)
                        break
                    continue

                # Extract tool name, args, and thought
                tool_name: str = tool_call["name"]
                tool_args: dict = tool_call.get("args", {})
                thought: str = tool_call.get("thought", f"Calling {tool_name}")

                # Log the step
                step = session.begin_step(thought=thought, tool=tool_name, args=tool_args)

                # Execute the tool
                result = await self._dispatch_tool(tool_name, tool_args, see, session)
                success = not (isinstance(result, dict) and result.get("error"))

                session.complete_step(step, result, success=success)

                # Add to conversation history
                messages.append({"role": "assistant", "tool_call": tool_call, "content": thought})
                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": json.dumps(result, default=str)[:3000],  # cap context
                })

                # Check for governance completion
                if tool_name == "register_agent_model_run" and isinstance(result, dict):
                    if result.get("success"):
                        model_run_id = result["model_run_id"]
                        session.emit_info(f"✅ Model registered. model_run_id: {model_run_id}")

                if tool_name == "generate_report" and isinstance(result, dict):
                    if result.get("success") and model_run_id:
                        session.mark_complete(model_run_id)
                        break

                # Safety: if a safety scan returned violations, warn loudly
                if tool_name in ("safety_scan_file", "safety_scan_snippet"):
                    if isinstance(result, dict) and not result.get("is_safe", True):
                        session.emit_warning(
                            f"🚫 Safety violations found in code. "
                            f"Agent must use an alternative approach.\n{result.get('summary', '')}"
                        )

            except Exception as e:
                logger.error("Agent loop error: %s", e, exc_info=True)
                session.emit_warning(f"⚠️  Step error: {e}. Continuing...")
                messages.append({"role": "tool", "tool_name": "error", "content": str(e)})

        else:
            # Max steps reached
            if model_run_id:
                session.mark_complete(model_run_id)
            else:
                session.mark_failed(f"Max steps ({AgentSession.MAX_STEPS}) reached without completing audit.")

        # ── Cleanup ────────────────────────────────────────────────────────────
        # Note: We do NOT teardown the SEE immediately — the audit engines may
        # still need the workspace files (X_test.json, y_pred.json, etc).
        # SEE cleanup is scheduled after the report is generated.

    # ── LLM call ──────────────────────────────────────────────────────────────

    async def _llm_call(self, system_prompt: str, messages: list) -> Optional[dict]:
        """
        Call the LLM with the current conversation and return either:
          {"text": str}                                   — if no tool was called
          {"tool_call": {"name": str, "args": dict, "thought": str}, "text": str}
        """
        try:
            return await self.llm.chat(
                system=system_prompt,
                messages=messages,
                tools=TOOL_SCHEMAS,
            )
        except Exception as e:
            logger.error("LLM call failed: %s", e)
            return None

    # ── Tool dispatcher ───────────────────────────────────────────────────────

    async def _dispatch_tool(
        self,
        tool_name: str,
        args: dict,
        see: SandboxExecutionEnvironment,
        session: AgentSession,
    ) -> Any:
        """
        Route a tool call to the correct implementation function.
        All tool functions are synchronous. We run filesystem and shell tools
        in an executor, but run governance/report tools directly in the main thread
        to prevent thread-safety crashes in native C libraries (like shap, matplotlib, cairo).
        """
        if tool_name in ("register_agent_model_run", "run_governance_audit", "generate_report"):
            return self._call_tool_sync(tool_name, args, see, session)

        import asyncio
        loop = asyncio.get_event_loop()

        def _run():
            return self._call_tool_sync(tool_name, args, see, session)

        return await loop.run_in_executor(None, _run)

    def _call_tool_sync(
        self,
        tool_name: str,
        args: dict,
        see: SandboxExecutionEnvironment,
        session: AgentSession,
    ) -> Any:
        """Synchronous tool dispatch."""

        # ── Filesystem tools ──────────────────────────────────────────────────
        if tool_name == "list_dir":
            return fs.list_dir(see, **args)
        if tool_name == "read_file":
            return fs.read_file(see, **args)
        if tool_name == "write_file":
            return fs.write_file(see, **args)
        if tool_name == "find_files":
            return fs.find_files(see, **args)
        if tool_name == "grep_in_files":
            return fs.grep_in_files(see, **args)
        if tool_name == "get_file_info":
            return fs.get_file_info(see, **args)
        if tool_name == "copy_to_workspace":
            return fs.copy_to_workspace(see, **args)
        if tool_name == "read_binary_file_meta":
            return fs.read_binary_file_meta(see, **args)

        # ── Shell tools ───────────────────────────────────────────────────────
        if tool_name == "run_shell":
            return sh.run_shell(see, **args)
        if tool_name == "run_python_snippet":
            return sh.run_python_snippet(see, **args)
        if tool_name == "run_python_file":
            return sh.run_python_file(see, **args)
        if tool_name == "pip_install":
            return sh.pip_install(see, **args)
        if tool_name == "pip_list":
            return sh.pip_list(see)
        if tool_name == "create_virtualenv":
            return sh.create_virtualenv(see, **args)
        if tool_name == "kill_running_process":
            return sh.kill_running_process(see, **args)

        # ── Environment tools ─────────────────────────────────────────────────
        if tool_name == "detect_python_version":
            return env.detect_python_version(see, **args)
        if tool_name == "read_requirements":
            return env.read_requirements(see, **args)
        if tool_name == "find_entry_points":
            return env.find_entry_points(see, **args)
        if tool_name == "inspect_pickle_object":
            return env.inspect_pickle_object(see, **args)
        if tool_name == "inspect_onnx_model":
            return env.inspect_onnx_model(see, **args)

        # ── Analysis tools ────────────────────────────────────────────────────
        if tool_name == "parse_imports":
            return ana.parse_imports(see, **args)
        if tool_name == "find_class_definitions":
            return ana.find_class_definitions(see, **args)
        if tool_name == "find_function_definitions":
            return ana.find_function_definitions(see, **args)
        if tool_name == "grep_for_ml_patterns":
            return ana.grep_for_ml_patterns(see, **args)
        if tool_name == "safety_scan_file":
            return ana.safety_scan_file(see, **args)
        if tool_name == "safety_scan_snippet":
            return ana.safety_scan_snippet(see, **args)

        # ── Governance tools ──────────────────────────────────────────────────
        if tool_name == "register_agent_model_run":
            return gov.register_agent_model_run(
                db=self.db,
                see=see,
                dataset_path=session.dataset_path,
                **args,
            )
        if tool_name == "run_governance_audit":
            return gov.run_governance_audit(db=self.db, **args)
        if tool_name == "generate_report":
            return gov.generate_report(db=self.db, **args)

        return {"error": f"Unknown tool: '{tool_name}'"}
