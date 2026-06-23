"""
Filesystem Tools — 8 tools for navigating and reading the user's project.
All reads are validated against the SEE's allowed paths.
"""
import os
import json
import struct
from pathlib import Path
from typing import Optional
from agent.sandbox.see import SandboxExecutionEnvironment


def list_dir(
    see: SandboxExecutionEnvironment,
    path: str,
    recursive: bool = False,
    max_depth: int = 3,
) -> dict:
    """
    List directory contents. Returns a tree structure.
    If recursive=True, walks up to max_depth levels.
    """
    see.assert_read_allowed(path)
    resolved = Path(path).resolve()
    if not resolved.exists():
        return {"error": f"Path not found: {path}"}
    if not resolved.is_dir():
        return {"error": f"Not a directory: {path}"}

    def _walk(p: Path, depth: int) -> dict:
        node: dict = {"name": p.name, "type": "dir", "children": []}
        if depth >= max_depth:
            node["truncated"] = True
            return node
        try:
            entries = sorted(p.iterdir(), key=lambda x: (x.is_file(), x.name))
        except PermissionError:
            node["error"] = "Permission denied"
            return node
        for entry in entries:
            # Skip hidden dirs and common noise
            if entry.name.startswith(".") or entry.name in (
                "__pycache__", "node_modules", ".git", "venv", ".venv", "env",
                ".mypy_cache", ".pytest_cache", "dist", "build",
            ):
                continue
            if entry.is_dir() and recursive:
                node["children"].append(_walk(entry, depth + 1))
            elif entry.is_dir():
                node["children"].append({"name": entry.name, "type": "dir"})
            else:
                node["children"].append({
                    "name": entry.name,
                    "type": "file",
                    "size_bytes": entry.stat().st_size,
                    "extension": entry.suffix,
                })
        return node

    return _walk(resolved, 0)


def read_file(
    see: SandboxExecutionEnvironment,
    path: str,
    start_line: Optional[int] = None,
    end_line: Optional[int] = None,
) -> dict:
    """
    Read a text file. Optionally read a line range [start_line, end_line] (1-indexed).
    Returns at most 500 lines to prevent context flooding.
    """
    see.assert_read_allowed(path)
    if not os.path.isfile(path):
        return {"error": f"File not found: {path}"}

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError as e:
        return {"error": str(e)}

    total = len(lines)
    s = (start_line or 1) - 1
    e = end_line or total
    chunk = lines[s:e]

    # Cap at 500 lines
    truncated = False
    if len(chunk) > 500:
        chunk = chunk[:500]
        truncated = True

    return {
        "path": path,
        "total_lines": total,
        "shown_lines": f"{s + 1}–{s + len(chunk)}",
        "truncated": truncated,
        "content": "".join(chunk),
    }


def write_file(
    see: SandboxExecutionEnvironment,
    path: str,
    content: str,
) -> dict:
    """
    Write content to a file. Path MUST be inside the sandbox workspace.
    """
    see.assert_write_allowed(path)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"success": True, "path": path, "bytes_written": len(content.encode())}
    except OSError as e:
        return {"success": False, "error": str(e)}


def find_files(
    see: SandboxExecutionEnvironment,
    pattern: str,
    root_path: str,
) -> dict:
    """
    Find files matching a glob pattern under root_path.
    Returns sorted list of matching absolute paths (max 100 results).
    """
    see.assert_read_allowed(root_path)
    root = Path(root_path)
    if not root.exists():
        return {"error": f"Path not found: {root_path}", "matches": []}

    matches = []
    for p in root.rglob(pattern):
        if any(part.startswith(".") or part in (
            "__pycache__", "node_modules", ".git", "venv", ".venv", "env"
        ) for part in p.parts):
            continue
        matches.append(str(p))
        if len(matches) >= 100:
            break

    return {"pattern": pattern, "root": root_path, "matches": sorted(matches), "count": len(matches)}


def grep_in_files(
    see: SandboxExecutionEnvironment,
    query: str,
    path: str,
    file_glob: Optional[str] = "*.py",
    is_regex: bool = False,
    max_results: int = 50,
) -> dict:
    """
    Search for a text pattern across files in a directory.
    Returns matching lines with file path and line number.
    """
    import subprocess as sp
    see.assert_read_allowed(path)

    flags = ["-rn", "--include", file_glob or "*"]
    if not is_regex:
        flags.append("-F")  # fixed string, not regex

    cmd = ["grep"] + flags + [query, path]
    try:
        result = sp.run(cmd, capture_output=True, text=True, timeout=15)
        lines = result.stdout.strip().splitlines()[:max_results]
    except Exception as e:
        return {"error": str(e), "matches": []}

    matches = []
    for line in lines:
        parts = line.split(":", 2)
        if len(parts) >= 3:
            matches.append({"file": parts[0], "line_no": parts[1], "content": parts[2].strip()})

    return {"query": query, "matches": matches, "count": len(matches)}


def get_file_info(
    see: SandboxExecutionEnvironment,
    path: str,
) -> dict:
    """Return file metadata: size, extension, MIME type guess, last modified."""
    import mimetypes
    see.assert_read_allowed(path)
    p = Path(path)
    if not p.exists():
        return {"error": f"Path not found: {path}"}
    stat = p.stat()
    mime, _ = mimetypes.guess_type(str(p))
    return {
        "path": str(p),
        "name": p.name,
        "extension": p.suffix,
        "size_bytes": stat.st_size,
        "is_dir": p.is_dir(),
        "mime_type": mime or "application/octet-stream",
        "last_modified": stat.st_mtime,
    }


def copy_to_workspace(
    see: SandboxExecutionEnvironment,
    source_path: str,
    dest_name: str,
) -> dict:
    """
    Copy a read-allowed file into the sandbox workspace under a given name.
    Useful for copying a model artifact so the agent can inspect it.
    """
    import shutil
    see.assert_read_allowed(source_path)
    dest = see.workspace_path(dest_name)
    see.assert_write_allowed(dest)
    try:
        shutil.copy2(source_path, dest)
        return {"success": True, "destination": dest}
    except OSError as e:
        return {"success": False, "error": str(e)}


def read_binary_file_meta(
    see: SandboxExecutionEnvironment,
    path: str,
) -> dict:
    """
    Read the first bytes of a binary file to identify its format.
    Detects: pickle, joblib, ONNX, HDF5 (Keras/PyTorch), PyTorch (.pt).
    Does NOT load the file — purely inspects magic bytes.
    """
    see.assert_read_allowed(path)
    if not os.path.isfile(path):
        return {"error": f"File not found: {path}"}

    MAGIC = {
        b"\x80\x05\x95": "pickle_v5",
        b"\x80\x04\x95": "pickle_v4",
        b"\x80\x03": "pickle_v3",
        b"\x80\x02": "pickle_v2",
        b"PK\x03\x04": "zip_archive (joblib/sklearn compressed or PyTorch .pt)",
        b"\x89HDF": "HDF5 (Keras h5 model)",
        b"ONNX": "onnx_model",
        b"\x50\x4b": "zip_archive",
    }

    try:
        with open(path, "rb") as f:
            header = f.read(16)
    except OSError as e:
        return {"error": str(e)}

    detected = "unknown"
    for magic, fmt in MAGIC.items():
        if header.startswith(magic):
            detected = fmt
            break

    size = os.path.getsize(path)
    ext = Path(path).suffix
    return {
        "path": path,
        "extension": ext,
        "size_bytes": size,
        "detected_format": detected,
        "header_hex": header.hex(),
    }
