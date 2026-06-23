"""
Environment & Dependency Intelligence Tools — 5 tools for understanding the
user's project environment before touching any code.
"""
import os
import re
import json
import struct
from pathlib import Path
from typing import Optional
from agent.sandbox.see import SandboxExecutionEnvironment


def detect_python_version(
    see: SandboxExecutionEnvironment,
    project_path: str,
) -> dict:
    """
    Detect the target Python version by reading common config files:
    .python-version, pyproject.toml, setup.cfg, setup.py, Pipfile.
    Returns best guess at required Python version string.
    """
    see.assert_read_allowed(project_path)
    root = Path(project_path)
    findings = []

    # .python-version (pyenv)
    f = root / ".python-version"
    if f.is_file():
        ver = f.read_text().strip()
        findings.append({"source": ".python-version", "version": ver})

    # pyproject.toml
    f = root / "pyproject.toml"
    if f.is_file():
        content = f.read_text()
        m = re.search(r'python_requires\s*=\s*["\']([^"\']+)["\']', content)
        if m:
            findings.append({"source": "pyproject.toml", "version": m.group(1)})

    # setup.cfg
    f = root / "setup.cfg"
    if f.is_file():
        content = f.read_text()
        m = re.search(r"python_requires\s*=\s*(.+)", content)
        if m:
            findings.append({"source": "setup.cfg", "version": m.group(1).strip()})

    # Pipfile
    f = root / "Pipfile"
    if f.is_file():
        content = f.read_text()
        m = re.search(r'python_version\s*=\s*["\']([^"\']+)["\']', content)
        if m:
            findings.append({"source": "Pipfile", "version": m.group(1)})

    import sys
    return {
        "findings": findings,
        "detected": findings[0]["version"] if findings else None,
        "runtime_python": sys.version,
    }


def read_requirements(
    see: SandboxExecutionEnvironment,
    project_path: str,
) -> dict:
    """
    Parse all dependency files: requirements.txt, requirements-dev.txt,
    pyproject.toml [dependencies], setup.py install_requires, Pipfile.
    Returns a unified list of package specs.
    """
    see.assert_read_allowed(project_path)
    root = Path(project_path)
    packages = []
    sources = []

    def _parse_req_file(path: Path):
        pkgs = []
        for line in path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and not line.startswith("-"):
                pkgs.append(line)
        return pkgs

    # requirements*.txt
    for req_file in root.glob("requirements*.txt"):
        pkgs = _parse_req_file(req_file)
        packages.extend(pkgs)
        sources.append({"file": str(req_file), "packages": pkgs})

    # pyproject.toml (basic)
    f = root / "pyproject.toml"
    if f.is_file():
        content = f.read_text()
        # PEP 621 dependencies
        m = re.search(r'dependencies\s*=\s*\[([^\]]+)\]', content, re.DOTALL)
        if m:
            pkgs = [p.strip().strip('"').strip("'") for p in m.group(1).split(",") if p.strip()]
            packages.extend(pkgs)
            sources.append({"file": "pyproject.toml", "packages": pkgs})

    # Pipfile (packages section)
    f = root / "Pipfile"
    if f.is_file():
        content = f.read_text()
        in_packages = False
        pkgs = []
        for line in content.splitlines():
            if line.strip() == "[packages]":
                in_packages = True
            elif line.strip().startswith("[") and in_packages:
                break
            elif in_packages and "=" in line:
                name = line.split("=")[0].strip()
                if name:
                    pkgs.append(name)
        packages.extend(pkgs)
        if pkgs:
            sources.append({"file": "Pipfile", "packages": pkgs})

    # Detect ML-relevant packages
    ML_KEYWORDS = {
        "sklearn", "scikit-learn", "xgboost", "lightgbm", "catboost",
        "torch", "tensorflow", "keras", "onnx", "onnxruntime",
        "pandas", "numpy", "scipy", "joblib", "shap",
    }
    ml_packages = [p for p in packages if any(k in p.lower() for k in ML_KEYWORDS)]

    return {
        "all_packages": list(set(packages)),
        "ml_packages": ml_packages,
        "sources": sources,
    }


def find_entry_points(
    see: SandboxExecutionEnvironment,
    project_path: str,
) -> dict:
    """
    Identify likely entry point Python files in the project.
    Looks for: train.py, predict.py, infer.py, inference.py, model.py,
    main.py, run.py, evaluate.py — and ranks them by likelihood.
    """
    see.assert_read_allowed(project_path)
    PRIORITY_NAMES = [
        "predict.py", "infer.py", "inference.py",
        "train.py", "model.py", "main.py", "run.py", "evaluate.py",
        "app.py", "pipeline.py",
    ]
    root = Path(project_path)
    found = []

    for name in PRIORITY_NAMES:
        matches = list(root.rglob(name))
        for m in matches:
            if any(part in ("__pycache__", ".git", "venv", ".venv", "env", "node_modules")
                   for part in m.parts):
                continue
            found.append({
                "path": str(m),
                "name": m.name,
                "priority": PRIORITY_NAMES.index(name),
                "size_bytes": m.stat().st_size,
            })

    found.sort(key=lambda x: x["priority"])
    return {"entry_points": found, "count": len(found)}


def inspect_pickle_object(
    see: SandboxExecutionEnvironment,
    pickle_path: str,
    venv_path: Optional[str] = None,
) -> dict:
    """
    Safely inspect a pickle/joblib file to get the object type and key attributes.
    Runs in a subprocess to isolate any deserialization risk.
    Uses pickletools.dis() first (no object construction) to peek at the class name.
    """
    see.assert_read_allowed(pickle_path)
    if not os.path.isfile(pickle_path):
        return {"error": f"File not found: {pickle_path}"}

    # Use pickletools to read the class name WITHOUT full deserialization
    inspect_code = f"""
import pickletools, io, sys

path = {repr(pickle_path)}
try:
    with open(path, "rb") as f:
        data = f.read()
    out = io.StringIO()
    try:
        pickletools.dis(data, out)
        dis_text = out.getvalue()
        # Extract GLOBAL opcodes to find the class name
        import re
        globals_found = re.findall(r"GLOBAL\s+'([^']+)'", dis_text)
        _finai_result = {{"class_candidates": globals_found, "size_bytes": len(data), "method": "pickletools"}}
    except Exception:
        # Fallback: try joblib load and get type only
        import joblib
        obj = joblib.load(path)
        attrs = []
        for attr in ["feature_names_in_", "n_features_in_", "classes_", "n_estimators", "max_depth"]:
            if hasattr(obj, attr):
                val = getattr(obj, attr)
                try:
                    import json
                    json.dumps(val.tolist() if hasattr(val, "tolist") else val)
                    attrs.append({{"attr": attr, "value": val.tolist() if hasattr(val, "tolist") else val}})
                except Exception:
                    attrs.append({{"attr": attr, "value": str(val)[:100]}})
        _finai_result = {{
            "class_name": type(obj).__name__,
            "module": type(obj).__module__,
            "attributes": attrs,
            "method": "joblib_load"
        }}
except Exception as e:
    _finai_result = {{"error": str(e)}}
"""
    from agent.sandbox.process_runner import run_python_snippet
    return run_python_snippet(
        code=inspect_code,
        workspace=see.workspace,
        venv_path=venv_path or see.get_paths().get("venv"),
        timeout=30,
    )


def inspect_onnx_model(
    see: SandboxExecutionEnvironment,
    onnx_path: str,
) -> dict:
    """
    Read ONNX model metadata: input/output tensor names, shapes, opset version.
    Uses onnx library (must be installed).
    """
    see.assert_read_allowed(onnx_path)
    code = f"""
try:
    import onnx
    model = onnx.load({repr(onnx_path)})
    inputs = [{{
        "name": inp.name,
        "shape": [d.dim_value for d in inp.type.tensor_type.shape.dim],
        "dtype": inp.type.tensor_type.elem_type,
    }} for inp in model.graph.input]
    outputs = [{{
        "name": out.name,
        "shape": [d.dim_value for d in out.type.tensor_type.shape.dim],
        "dtype": out.type.tensor_type.elem_type,
    }} for out in model.graph.output]
    _finai_result = {{
        "opset_version": model.opset_import[0].version,
        "inputs": inputs,
        "outputs": outputs,
        "producer": model.producer_name,
    }}
except ImportError:
    _finai_result = {{"error": "onnx package not installed. Run pip_install(['onnx', 'onnxruntime'])."}}
except Exception as e:
    _finai_result = {{"error": str(e)}}
"""
    from agent.sandbox.process_runner import run_python_snippet
    return run_python_snippet(
        code=code,
        workspace=see.workspace,
        venv_path=see.get_paths().get("venv"),
        timeout=30,
    )
