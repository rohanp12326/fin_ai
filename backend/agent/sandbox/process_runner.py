"""
Process Runner — executes shell commands and Python scripts in the sandbox
with CPU time limits, memory limits, and stdout/stderr capture.
"""
import os
import sys
import subprocess
import resource
import tempfile
import json
import shlex
from typing import Optional


# ── Sandbox limits ─────────────────────────────────────────────────────────────
DEFAULT_CPU_SECONDS = 120       # Max CPU time per subprocess
DEFAULT_MEMORY_MB = 1024        # Max RSS memory (1 GB)
DEFAULT_TIMEOUT_WALL = 150      # Wall-clock timeout (seconds)


def _apply_resource_limits(cpu_seconds: int, memory_mb: int):
    """
    Called inside the child process (preexec_fn) to set OS-level resource limits.
    Only effective on POSIX systems.
    """
    try:
        # CPU time
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
        # Virtual memory (address space)
        mem_bytes = memory_mb * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    except Exception:
        pass  # Non-fatal — limits may not be available in all environments


def run_shell_command(
    command: str,
    cwd: str,
    timeout: int = DEFAULT_TIMEOUT_WALL,
    cpu_seconds: int = DEFAULT_CPU_SECONDS,
    memory_mb: int = DEFAULT_MEMORY_MB,
    env_extra: Optional[dict] = None,
    venv_path: Optional[str] = None,
) -> dict:
    """
    Run an arbitrary shell command in a subprocess with resource limits.

    Returns:
        {
            "stdout": str,
            "stderr": str,
            "exit_code": int,
            "timed_out": bool,
            "success": bool,
        }
    """
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"  # no .pyc pollution

    # If a venv is active for this session, prepend its bin to PATH
    if venv_path:
        venv_bin = os.path.join(venv_path, "bin")
        env["PATH"] = f"{venv_bin}:{env.get('PATH', '')}"
        env["VIRTUAL_ENV"] = venv_path

    if env_extra:
        env.update(env_extra)

    timed_out = False
    try:
        proc = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
            env=env,
            preexec_fn=lambda: _apply_resource_limits(cpu_seconds, memory_mb),
        )
        stdout_bytes, stderr_bytes = proc.communicate(timeout=timeout)
        exit_code = proc.returncode
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout_bytes, stderr_bytes = proc.communicate()
        exit_code = -1
        timed_out = True

    stdout = stdout_bytes.decode("utf-8", errors="replace").strip()
    stderr = stderr_bytes.decode("utf-8", errors="replace").strip()

    return {
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
        "timed_out": timed_out,
        "success": (exit_code == 0 and not timed_out),
    }


def run_python_snippet(
    code: str,
    workspace: str,
    venv_path: Optional[str] = None,
    timeout: int = 60,
    cpu_seconds: int = 60,
    memory_mb: int = DEFAULT_MEMORY_MB,
) -> dict:
    """
    Execute a Python code string in the sandbox.
    The snippet is written to a temp file in workspace and executed.
    The last expression value is captured via a JSON sentinel pattern.

    Returns same shape as run_shell_command plus "result" key.
    """
    # Wrap code: capture the last expression as a JSON output
    wrapped = f"""
import sys, json as _json_mod
_finai_result = None
try:
{chr(10).join('    ' + line for line in code.splitlines())}
    pass
except Exception as _e:
    print(f"SNIPPET_ERROR: {{_e}}", file=sys.stderr)
finally:
    try:
        print("__FINAI_RESULT__:" + _json_mod.dumps(_finai_result))
    except Exception:
        print("__FINAI_RESULT__:null")
"""
    # Write to a temp file in workspace
    script_path = os.path.join(workspace, "_agent_snippet.py")
    with open(script_path, "w") as f:
        f.write(wrapped)

    python_bin = shlex.quote(_get_python_bin(venv_path))
    script_path_quoted = shlex.quote(script_path)
    result = run_shell_command(
        f"{python_bin} {script_path_quoted}",
        cwd=workspace,
        timeout=timeout,
        cpu_seconds=cpu_seconds,
        memory_mb=memory_mb,
        venv_path=venv_path,
    )

    # Parse the sentinel result
    result_value = None
    lines = result["stdout"].splitlines()
    cleaned_lines = []
    for line in lines:
        if line.startswith("__FINAI_RESULT__:"):
            try:
                result_value = json.loads(line[len("__FINAI_RESULT__:"):])
            except Exception:
                result_value = None
        else:
            cleaned_lines.append(line)

    result["stdout"] = "\n".join(cleaned_lines)
    result["result"] = result_value

    # Cleanup temp file
    try:
        os.remove(script_path)
    except Exception:
        pass

    return result


def run_python_file(
    file_path: str,
    args: list[str] = None,
    workspace: str = "",
    venv_path: Optional[str] = None,
    timeout: int = 120,
    cpu_seconds: int = DEFAULT_CPU_SECONDS,
    memory_mb: int = DEFAULT_MEMORY_MB,
) -> dict:
    """
    Execute a Python file (must be inside workspace or project path).
    """
    python_bin = shlex.quote(_get_python_bin(venv_path))
    file_path_quoted = shlex.quote(file_path)
    args_str = " ".join(shlex.quote(str(a)) for a in (args or []))
    command = f"{python_bin} {file_path_quoted} {args_str}".strip()

    return run_shell_command(
        command,
        cwd=workspace or os.path.dirname(file_path),
        timeout=timeout,
        cpu_seconds=cpu_seconds,
        memory_mb=memory_mb,
        venv_path=venv_path,
    )


def pip_install(
    packages: list[str],
    workspace: str,
    venv_path: Optional[str] = None,
    timeout: int = 120,
) -> dict:
    """
    Install packages into the session venv.
    """
    python_bin = shlex.quote(_get_python_bin(venv_path))
    pkgs = " ".join(shlex.quote(p) for p in packages)
    command = f"{python_bin} -m pip install --quiet {pkgs}"

    return run_shell_command(
        command,
        cwd=workspace,
        timeout=timeout,
        cpu_seconds=timeout,
        venv_path=venv_path,
    )


def pip_list(
    workspace: str,
    venv_path: Optional[str] = None,
) -> dict:
    """List installed packages."""
    python_bin = shlex.quote(_get_python_bin(venv_path))
    result = run_shell_command(
        f"{python_bin} -m pip list --format=json",
        cwd=workspace,
        timeout=30,
        cpu_seconds=30,
        venv_path=venv_path,
    )
    if result["success"]:
        try:
            result["packages"] = json.loads(result["stdout"])
        except Exception:
            result["packages"] = []
    return result


def create_virtualenv(
    workspace: str,
    requirements_path: Optional[str] = None,
    timeout: int = 180,
) -> dict:
    """
    Create a fresh virtualenv in workspace/venv and optionally install requirements.
    Returns the path to the venv.
    """
    venv_dir = os.path.join(workspace, "venv")
    # Create venv using the system Python with system-site-packages to avoid compiling heavy libraries like pandas/numpy
    result = run_shell_command(
        f"{sys.executable} -m venv --system-site-packages {venv_dir}",
        cwd=workspace,
        timeout=60,
        cpu_seconds=60,
    )
    if not result["success"]:
        return result

    result["venv_path"] = venv_dir

    if requirements_path and os.path.isfile(requirements_path):
        python_bin = shlex.quote(_get_python_bin(venv_dir))
        req_path_quoted = shlex.quote(requirements_path)
        install_result = run_shell_command(
            f"{python_bin} -m pip install --quiet -r {req_path_quoted}",
            cwd=workspace,
            timeout=timeout,
            cpu_seconds=timeout,
            venv_path=venv_dir,
        )
        result["install_stdout"] = install_result.get("stdout", "")
        result["install_stderr"] = install_result.get("stderr", "")
        result["install_success"] = install_result.get("success", False)

    return result


# ── Internal helpers ───────────────────────────────────────────────────────────

def _get_python_bin(venv_path: Optional[str]) -> str:
    """Return the Python binary path for the given venv, or system Python."""
    if venv_path:
        candidate = os.path.join(venv_path, "bin", "python")
        if os.path.isfile(candidate):
            return candidate
    return sys.executable
