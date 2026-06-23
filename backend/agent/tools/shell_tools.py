"""
Shell & Execution Tools — 7 tools for running commands and Python in the sandbox.
All execution routes through the process_runner with resource limits.
"""
from typing import Optional
from agent.sandbox.see import SandboxExecutionEnvironment
from agent.sandbox import process_runner as runner


def run_shell(
    see: SandboxExecutionEnvironment,
    command: str,
    timeout: int = 30,
) -> dict:
    """
    Run any shell command in the sandbox workspace.
    Returns: {stdout, stderr, exit_code, timed_out, success}

    Examples:
        run_shell(see, "python --version")
        run_shell(see, "ls -la /path/to/project")
        run_shell(see, "cat requirements.txt", timeout=5)
    """
    return runner.run_shell_command(
        command=command,
        cwd=see.workspace,
        timeout=timeout,
        venv_path=see.get_paths().get("venv"),
    )


def run_python_snippet(
    see: SandboxExecutionEnvironment,
    code: str,
    timeout: int = 60,
) -> dict:
    """
    Execute a Python code string in the sandbox.
    The code runs in the session venv and workspace as CWD.
    The last assigned value of `_finai_result` is returned in result["result"].

    Use this for:
    - Quick model inspection: type(model), dir(model)
    - Data exploration: df.dtypes, df.columns.tolist()
    - Loading and inspecting a pickle: joblib.load(path)
    """
    return runner.run_python_snippet(
        code=code,
        workspace=see.workspace,
        venv_path=see.get_paths().get("venv"),
        timeout=timeout,
    )


def run_python_file(
    see: SandboxExecutionEnvironment,
    file_path: str,
    args: Optional[list] = None,
    timeout: int = 120,
) -> dict:
    """
    Execute a Python file that exists in the workspace.
    Returns: {stdout, stderr, exit_code, success}

    Typically used to run an inference script the agent has written.
    file_path must be inside the sandbox workspace.
    """
    see.assert_read_allowed(file_path)
    return runner.run_python_file(
        file_path=file_path,
        args=args or [],
        workspace=see.workspace,
        venv_path=see.get_paths().get("venv"),
        timeout=timeout,
    )


def pip_install(
    see: SandboxExecutionEnvironment,
    packages: list[str],
    timeout: int = 120,
) -> dict:
    """
    Install Python packages into the session sandbox venv.
    Only allowed packages (ML-related) should be installed.

    Examples:
        pip_install(see, ["scikit-learn", "xgboost"])
        pip_install(see, ["lightgbm==4.1.0"])
    """
    # Safety: basic package name validation
    safe_packages = []
    for pkg in packages:
        name = pkg.split("==")[0].split(">=")[0].split("<=")[0].strip()
        # Allow only alphanumeric, dash, underscore, dot
        import re
        if re.match(r"^[a-zA-Z0-9_\-\.]+$", name):
            safe_packages.append(pkg)
        else:
            return {"success": False, "error": f"Invalid package name rejected: '{pkg}'"}

    return runner.pip_install(
        packages=safe_packages,
        workspace=see.workspace,
        venv_path=see.get_paths().get("venv"),
        timeout=timeout,
    )


def pip_list(see: SandboxExecutionEnvironment) -> dict:
    """
    List all packages currently installed in the session sandbox venv.
    Returns: {packages: [{name, version}], success}
    """
    return runner.pip_list(
        workspace=see.workspace,
        venv_path=see.get_paths().get("venv"),
    )


def create_virtualenv(
    see: SandboxExecutionEnvironment,
    requirements_path: Optional[str] = None,
) -> dict:
    """
    Create a fresh Python virtualenv inside the sandbox workspace.
    Optionally installs packages from requirements_path.
    After creation, the SEE is updated with the new venv path.

    Returns: {success, venv_path, install_stdout, install_stderr}
    """
    result = runner.create_virtualenv(
        workspace=see.workspace,
        requirements_path=requirements_path,
    )
    if result.get("success") and result.get("venv_path"):
        see.set_venv_path(result["venv_path"])
    return result


def kill_running_process(
    see: SandboxExecutionEnvironment,
    pid: int,
) -> dict:
    """
    Emergency kill for a runaway process (by PID).
    Only kills processes owned by the current user.
    """
    import os
    import signal
    try:
        os.kill(pid, signal.SIGKILL)
        return {"success": True, "pid": pid, "message": f"Process {pid} killed."}
    except ProcessLookupError:
        return {"success": False, "error": f"Process {pid} not found."}
    except PermissionError:
        return {"success": False, "error": f"Permission denied to kill process {pid}."}
