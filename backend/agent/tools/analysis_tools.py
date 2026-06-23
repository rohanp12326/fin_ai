"""
Static Code Analysis Tools — 5 tools for understanding code WITHOUT executing it.
These tools use AST parsing and pattern matching, never subprocess calls.
"""
import ast
import re
from pathlib import Path
from typing import Optional
from agent.sandbox.see import SandboxExecutionEnvironment
from agent.sandbox.safety_scanner import SafetyScanner


def parse_imports(
    see: SandboxExecutionEnvironment,
    file_path: str,
) -> dict:
    """
    Extract all import statements from a Python file without executing it.
    Returns: {imports: [{module, names, is_from_import, line}]}
    """
    see.assert_read_allowed(file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
        tree = ast.parse(source, filename=file_path)
    except (OSError, SyntaxError) as e:
        return {"error": str(e), "imports": []}

    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    "module": alias.name,
                    "alias": alias.asname,
                    "is_from_import": False,
                    "line": node.lineno,
                })
        elif isinstance(node, ast.ImportFrom):
            names = [a.name for a in node.names]
            imports.append({
                "module": node.module or "",
                "names": names,
                "is_from_import": True,
                "line": node.lineno,
            })

    # Detect ML frameworks based on imports
    all_modules = " ".join(i["module"] for i in imports).lower()
    frameworks = []
    if "sklearn" in all_modules or "scikit" in all_modules:
        frameworks.append("scikit-learn")
    if "xgboost" in all_modules or "xgb" in all_modules:
        frameworks.append("xgboost")
    if "lightgbm" in all_modules or "lgbm" in all_modules:
        frameworks.append("lightgbm")
    if "torch" in all_modules:
        frameworks.append("pytorch")
    if "tensorflow" in all_modules or "keras" in all_modules:
        frameworks.append("tensorflow/keras")
    if "onnx" in all_modules:
        frameworks.append("onnx")
    if "catboost" in all_modules:
        frameworks.append("catboost")

    return {"file": file_path, "imports": imports, "detected_frameworks": frameworks}


def find_class_definitions(
    see: SandboxExecutionEnvironment,
    file_path: str,
) -> dict:
    """
    Find all class definitions in a Python file with their base classes and methods.
    """
    see.assert_read_allowed(file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
        tree = ast.parse(source, filename=file_path)
    except (OSError, SyntaxError) as e:
        return {"error": str(e), "classes": []}

    classes = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bases = []
            for base in node.bases:
                if isinstance(base, ast.Name):
                    bases.append(base.id)
                elif isinstance(base, ast.Attribute):
                    bases.append(f"{_attr_to_str(base.value)}.{base.attr}")

            methods = [
                {"name": n.name, "line": n.lineno}
                for n in ast.walk(node)
                if isinstance(n, ast.FunctionDef) and n.col_offset > node.col_offset
            ]

            classes.append({
                "name": node.name,
                "line": node.lineno,
                "bases": bases,
                "methods": methods,
            })

    return {"file": file_path, "classes": classes}


def find_function_definitions(
    see: SandboxExecutionEnvironment,
    file_path: str,
) -> dict:
    """
    Find all top-level function definitions in a Python file.
    Returns name, line, arg names.
    """
    see.assert_read_allowed(file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
        tree = ast.parse(source, filename=file_path)
    except (OSError, SyntaxError) as e:
        return {"error": str(e), "functions": []}

    functions = []
    for node in tree.body:  # Only top-level
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = [arg.arg for arg in node.args.args]
            functions.append({
                "name": node.name,
                "line": node.lineno,
                "args": args,
                "is_async": isinstance(node, ast.AsyncFunctionDef),
                "docstring": ast.get_docstring(node),
            })

    return {"file": file_path, "functions": functions}


def grep_for_ml_patterns(
    see: SandboxExecutionEnvironment,
    file_path: str,
) -> dict:
    """
    Scan a file for ML-specific code patterns without executing it.
    Looks for: model loading, training calls (.fit), inference calls (.predict),
    model saving, dataset reading patterns.
    """
    see.assert_read_allowed(file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except OSError as e:
        return {"error": str(e)}

    PATTERNS = {
        "model_load": [
            r"joblib\.load\s*\(",
            r"pickle\.load\s*\(",
            r"torch\.load\s*\(",
            r"load_model\s*\(",
            r"xgb\.Booster\s*\(",
            r"onnxruntime\.InferenceSession\s*\(",
            r"tf\.keras\.models\.load_model\s*\(",
            r"lgb\.Booster\s*\(",
            r"\.load_weights\s*\(",
        ],
        "model_train": [
            r"\.fit\s*\(",
            r"\.train\s*\(",
            r"model\.fit\s*\(",
        ],
        "model_predict": [
            r"\.predict\s*\(",
            r"\.predict_proba\s*\(",
            r"\.predict_classes\s*\(",
            r"\.run\s*\(",  # ONNX
        ],
        "model_save": [
            r"joblib\.dump\s*\(",
            r"pickle\.dump\s*\(",
            r"\.save\s*\(",
            r"\.save_model\s*\(",
            r"torch\.save\s*\(",
        ],
        "data_load": [
            r"pd\.read_csv\s*\(",
            r"pd\.read_parquet\s*\(",
            r"pd\.read_excel\s*\(",
            r"np\.load\s*\(",
        ],
    }

    matches = {k: [] for k in PATTERNS}
    for line_no, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        for category, patterns in PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, line):
                    matches[category].append({
                        "line": line_no,
                        "content": stripped,
                        "pattern": pattern,
                    })

    summary = {k: len(v) for k, v in matches.items()}
    return {"file": file_path, "matches": matches, "summary": summary}


def safety_scan_file(
    see: SandboxExecutionEnvironment,
    file_path: str,
) -> dict:
    """
    Perform a full safety scan (regex + AST) on a Python source file.
    MUST be called before executing any user code.
    Returns: {is_safe, violations, warnings, summary}
    """
    see.assert_read_allowed(file_path)
    scanner = SafetyScanner()
    report = scanner.scan_file(file_path)
    return {
        "file": file_path,
        "is_safe": report.is_safe,
        "violations": report.violations,
        "warnings": report.warnings,
        "summary": report.summary(),
        "error": report.error,
    }


def safety_scan_snippet(
    see: SandboxExecutionEnvironment,
    code: str,
) -> dict:
    """
    Perform a safety scan on an inline code snippet.
    Use before run_python_snippet() calls.
    """
    scanner = SafetyScanner()
    report = scanner.scan_source(code, filename="<agent_snippet>")
    return {
        "is_safe": report.is_safe,
        "violations": report.violations,
        "warnings": report.warnings,
        "summary": report.summary(),
    }


# ── Internal helper ────────────────────────────────────────────────────────────
def _attr_to_str(node) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_attr_to_str(node.value)}.{node.attr}"
    return "?"
