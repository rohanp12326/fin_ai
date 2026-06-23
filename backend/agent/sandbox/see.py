"""
Sandbox Execution Environment (SEE)
Manages an isolated workspace per agent session.
"""
import os
import shutil
import uuid
import tempfile
from pathlib import Path
from typing import Optional


class SandboxExecutionEnvironment:
    """
    Creates and manages an isolated, per-session execution environment.

    Directory layout inside the sandbox:
        <base_dir>/
        └── <session_id>/
            ├── workspace/      ← Agent's only writable scratch area
            └── venv/           ← Session-isolated Python virtualenv (created on demand)

    User's project and dataset are accessed directly from their original
    filesystem paths in READ-ONLY mode — we never copy them into the sandbox
    (they may be large). The path enforcement is done at the process_runner level
    by validating that write syscalls target /workspace/ only.
    """

    # Paths the agent may READ from (in addition to workspace)
    ALLOWED_READ_PREFIXES: tuple[str, ...] = ("/proc/", "/usr/", "/lib/", "/etc/")

    def __init__(self, base_dir: Optional[str] = None):
        self.base_dir = Path(base_dir or tempfile.gettempdir()) / "finai_guard_sandboxes"
        self.base_dir.mkdir(parents=True, exist_ok=True)

        self.session_id: str = f"ses_{uuid.uuid4().hex[:12]}"
        self._session_root: Optional[Path] = None
        self._workspace: Optional[Path] = None
        self._venv_path: Optional[Path] = None

        # Registered paths
        self._project_path: Optional[str] = None
        self._dataset_path: Optional[str] = None

    # ── Lifecycle ──────────────────────────────────────────────────────────────

    def setup(self, project_path: str, dataset_path: str) -> dict:
        """
        Create the session directory tree and register user paths.
        Returns a dict of all relevant paths for this session.
        """
        self._project_path = str(Path(project_path).resolve())
        self._dataset_path = str(Path(dataset_path).resolve())

        # Validate that the user-supplied paths actually exist
        if not os.path.isdir(self._project_path):
            raise FileNotFoundError(f"Project path not found: {self._project_path}")
        if not os.path.isfile(self._dataset_path):
            raise FileNotFoundError(f"Dataset file not found: {self._dataset_path}")

        self._session_root = self.base_dir / self.session_id
        self._workspace = self._session_root / "workspace"
        self._workspace.mkdir(parents=True, exist_ok=True)

        return self.get_paths()

    def teardown(self):
        """Remove the entire session directory tree."""
        if self._session_root and self._session_root.exists():
            shutil.rmtree(self._session_root, ignore_errors=True)

    # ── Path Helpers ───────────────────────────────────────────────────────────

    def get_paths(self) -> dict:
        """Return all key paths for this session."""
        return {
            "session_id": self.session_id,
            "workspace": str(self._workspace),
            "project": self._project_path,
            "dataset": self._dataset_path,
            "venv": str(self._venv_path) if self._venv_path else None,
        }

    @property
    def workspace(self) -> str:
        if not self._workspace:
            raise RuntimeError("SEE not set up. Call setup() first.")
        return str(self._workspace)

    @property
    def project_path(self) -> str:
        if not self._project_path:
            raise RuntimeError("SEE not set up. Call setup() first.")
        return self._project_path

    @property
    def dataset_path(self) -> str:
        if not self._dataset_path:
            raise RuntimeError("SEE not set up. Call setup() first.")
        return self._dataset_path

    def set_venv_path(self, venv_path: str):
        self._venv_path = Path(venv_path)

    # ── Write Guard ────────────────────────────────────────────────────────────

    def assert_write_allowed(self, path: str) -> None:
        """
        Raise PermissionError if the agent tries to write outside workspace.
        Called by tools before any file write operation.
        """
        resolved = str(Path(path).resolve())
        if not resolved.startswith(str(self._workspace)):
            raise PermissionError(
                f"Write blocked: path '{resolved}' is outside the sandbox workspace "
                f"('{self._workspace}'). Agent may only write to the workspace directory."
            )

    def assert_read_allowed(self, path: str) -> None:
        """
        Raise PermissionError if the agent tries to read a completely unrelated path.
        Reading is allowed from: project dir, dataset file, workspace, and system libs.
        """
        resolved = str(Path(path).resolve())
        allowed = [
            str(self._workspace),
            self._project_path,
            self._dataset_path,
            *self.ALLOWED_READ_PREFIXES,
        ]
        # Also allow reading from the venv path if created
        if self._venv_path:
            allowed.append(str(self._venv_path))

        if not any(resolved.startswith(p) for p in allowed):
            raise PermissionError(
                f"Read blocked: path '{resolved}' is not within any allowed read location."
            )

    # ── Workspace Utilities ────────────────────────────────────────────────────

    def workspace_path(self, filename: str) -> str:
        """Return an absolute path inside the workspace for a given filename."""
        safe_name = Path(filename).name  # strip any directory traversal
        return str(self._workspace / safe_name)

    def list_workspace(self) -> list[dict]:
        """Return a list of files currently in the workspace."""
        result = []
        for f in sorted(self._workspace.iterdir()):
            result.append({
                "name": f.name,
                "size_bytes": f.stat().st_size if f.is_file() else None,
                "is_dir": f.is_dir(),
            })
        return result
