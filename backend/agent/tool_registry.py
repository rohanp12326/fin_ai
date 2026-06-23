"""
Tool Registry — defines all 28 tools as LLM-compatible JSON Schema function definitions.
The LLM uses these schemas to decide which tool to call and with what arguments.
"""
from typing import Any

# Each entry is a dict with "name", "description", and "parameters" following
# the OpenAI / Gemini function-calling schema.

TOOL_SCHEMAS: list[dict[str, Any]] = [

    # ── Category 1: Filesystem (8 tools) ─────────────────────────────────────

    {
        "name": "list_dir",
        "description": (
            "List the contents of a directory as a tree. Use this to explore the project structure. "
            "Set recursive=True and max_depth=3 for a full project overview. "
            "Hidden dirs (.git, venv, __pycache__) are automatically excluded."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute path to the directory to list."},
                "recursive": {"type": "boolean", "description": "Whether to walk subdirectories.", "default": False},
                "max_depth": {"type": "integer", "description": "Max depth for recursive listing.", "default": 3},
            },
            "required": ["path"],
        },
    },
    {
        "name": "read_file",
        "description": (
            "Read the content of any text file (Python, YAML, TOML, CSV header, etc). "
            "Use start_line and end_line to read specific sections. Returns max 500 lines. "
            "Use this to read model training code, configuration files, and project README."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute path to the file."},
                "start_line": {"type": "integer", "description": "First line to read (1-indexed, inclusive)."},
                "end_line": {"type": "integer", "description": "Last line to read (1-indexed, inclusive)."},
            },
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": (
            "Write content to a file inside the sandbox workspace. "
            "Use this to write your inference script before running it. "
            "Path MUST be inside the sandbox workspace directory."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute path inside workspace to write to."},
                "content": {"type": "string", "description": "Full content to write to the file."},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "find_files",
        "description": (
            "Find files matching a glob pattern (e.g. '*.pkl', '*.py', 'model*'). "
            "Use this to locate model artifact files (.pkl, .joblib, .onnx, .pt, .h5) "
            "or specific Python files in the project."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Glob pattern, e.g. '*.pkl' or 'model*.py'."},
                "root_path": {"type": "string", "description": "Absolute path to the root directory to search."},
            },
            "required": ["pattern", "root_path"],
        },
    },
    {
        "name": "grep_in_files",
        "description": (
            "Search for a text string or pattern across files in a directory. "
            "Use this to find where a model is saved/loaded, where .predict() is called, "
            "or to search for variable names and class definitions across the project."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Text string or regex pattern to search for."},
                "path": {"type": "string", "description": "Root directory to search in."},
                "file_glob": {"type": "string", "description": "Glob to filter file types, e.g. '*.py'.", "default": "*.py"},
                "is_regex": {"type": "boolean", "description": "Whether the query is a regex.", "default": False},
            },
            "required": ["query", "path"],
        },
    },
    {
        "name": "get_file_info",
        "description": "Get metadata about a file: size, extension, MIME type. Use before reading large files.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute path to the file."},
            },
            "required": ["path"],
        },
    },
    {
        "name": "copy_to_workspace",
        "description": (
            "Copy a file from the user's project into the sandbox workspace. "
            "Use this to bring a model artifact (e.g. model.pkl) into the workspace "
            "before inspecting or loading it."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "source_path": {"type": "string", "description": "Absolute path to the source file in the project."},
                "dest_name": {"type": "string", "description": "Filename to use in the workspace (e.g. 'model.pkl')."},
            },
            "required": ["source_path", "dest_name"],
        },
    },
    {
        "name": "read_binary_file_meta",
        "description": (
            "Inspect the format of a binary file (pickle, ONNX, HDF5, PyTorch) without loading it. "
            "Returns magic bytes and detected format. Use before copying or loading model files."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute path to the binary file."},
            },
            "required": ["path"],
        },
    },

    # ── Category 2: Shell & Execution (7 tools) ───────────────────────────────

    {
        "name": "run_shell",
        "description": (
            "Run any shell command in the sandbox workspace. "
            "Use this for: checking Python version, running ls/cat/grep, "
            "checking if packages are installed, or any other shell operation. "
            "Runs in sandbox with CPU and memory limits. Returns stdout, stderr, exit_code."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to run."},
                "timeout": {"type": "integer", "description": "Max seconds to wait.", "default": 30},
            },
            "required": ["command"],
        },
    },
    {
        "name": "run_python_snippet",
        "description": (
            "Execute a Python code snippet in the sandbox. "
            "Assign your result to `_finai_result` to return a value. "
            "Use for: inspecting a loaded model object, checking DataFrame columns, "
            "testing a small piece of inference code. "
            "ALWAYS call safety_scan_snippet first if the code is non-trivial."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python code to execute. Assign result to `_finai_result`."},
                "timeout": {"type": "integer", "description": "Max seconds to wait.", "default": 60},
            },
            "required": ["code"],
        },
    },
    {
        "name": "run_python_file",
        "description": (
            "Execute a Python file in the sandbox. "
            "Use this to run an inference script you have written to the workspace. "
            "The file must be inside the sandbox workspace."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the Python file (must be in workspace)."},
                "args": {"type": "array", "items": {"type": "string"}, "description": "Command-line arguments."},
                "timeout": {"type": "integer", "description": "Max seconds to wait.", "default": 120},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "pip_install",
        "description": (
            "Install Python packages into the sandbox virtualenv. "
            "Use this when read_requirements shows that the project needs packages "
            "not yet installed in the sandbox. "
            "Only alphanumeric package names with version pins are accepted."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "packages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of package specs, e.g. ['scikit-learn==1.3.0', 'xgboost'].",
                },
            },
            "required": ["packages"],
        },
    },
    {
        "name": "pip_list",
        "description": "List all packages currently installed in the sandbox virtualenv.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "create_virtualenv",
        "description": (
            "Create a fresh Python virtualenv in the sandbox workspace. "
            "Optionally install from a requirements file path. "
            "Call this early in the session to isolate dependencies."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "requirements_path": {"type": "string", "description": "Optional path to requirements.txt to install from."},
            },
            "required": [],
        },
    },
    {
        "name": "kill_running_process",
        "description": "Emergency kill for a runaway process by PID.",
        "parameters": {
            "type": "object",
            "properties": {
                "pid": {"type": "integer", "description": "Process ID to kill."},
            },
            "required": ["pid"],
        },
    },

    # ── Category 3: Environment Intelligence (5 tools) ────────────────────────

    {
        "name": "detect_python_version",
        "description": "Detect the Python version required by the project from .python-version, pyproject.toml, etc.",
        "parameters": {
            "type": "object",
            "properties": {
                "project_path": {"type": "string", "description": "Absolute path to the project root."},
            },
            "required": ["project_path"],
        },
    },
    {
        "name": "read_requirements",
        "description": (
            "Parse all dependency files in the project (requirements.txt, pyproject.toml, Pipfile) "
            "and return a unified list of packages. Also highlights ML-relevant packages. "
            "Use this early to understand what ML framework the project uses."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_path": {"type": "string", "description": "Absolute path to the project root."},
            },
            "required": ["project_path"],
        },
    },
    {
        "name": "find_entry_points",
        "description": (
            "Find likely entry point Python files (predict.py, infer.py, train.py, etc). "
            "Use this to identify which files are most likely to contain model loading "
            "and inference code."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_path": {"type": "string", "description": "Absolute path to the project root."},
            },
            "required": ["project_path"],
        },
    },
    {
        "name": "inspect_pickle_object",
        "description": (
            "Safely inspect a .pkl or .joblib file to determine the class name and key attributes "
            "WITHOUT fully loading it (uses pickletools first). "
            "Use this after find_files returns a .pkl path to confirm it's a model."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "pickle_path": {"type": "string", "description": "Absolute path to the pickle/joblib file."},
            },
            "required": ["pickle_path"],
        },
    },
    {
        "name": "inspect_onnx_model",
        "description": "Read ONNX model metadata: input/output tensor names and shapes.",
        "parameters": {
            "type": "object",
            "properties": {
                "onnx_path": {"type": "string", "description": "Absolute path to the .onnx file."},
            },
            "required": ["onnx_path"],
        },
    },

    # ── Category 4: Static Analysis (5+1 tools) ───────────────────────────────

    {
        "name": "parse_imports",
        "description": (
            "Extract all import statements from a Python file WITHOUT executing it. "
            "Also detects which ML frameworks are used (sklearn, xgboost, torch, etc). "
            "Use this on training/inference files to understand dependencies."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the Python file."},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "find_class_definitions",
        "description": "Find all class names and their methods in a Python file (static analysis).",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the Python file."},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "find_function_definitions",
        "description": "Find all top-level function names and their argument signatures in a Python file.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the Python file."},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "grep_for_ml_patterns",
        "description": (
            "Scan a Python file for ML-specific patterns: model loading (.load, joblib.load), "
            "training (.fit), inference (.predict, .predict_proba), saving (.dump, .save), "
            "and data loading (pd.read_csv). Returns categorized matches with line numbers."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the Python file."},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "safety_scan_file",
        "description": (
            "MANDATORY SAFETY CHECK. Run this on any Python file BEFORE executing it. "
            "Detects: os.system, subprocess, socket, eval, exec, requests, and other dangerous patterns. "
            "If is_safe is False, do NOT execute the file. Try a different approach."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {"type": "string", "description": "Absolute path to the Python file to scan."},
            },
            "required": ["file_path"],
        },
    },
    {
        "name": "safety_scan_snippet",
        "description": (
            "Run a safety scan on an inline code snippet before calling run_python_snippet. "
            "Always do this for non-trivial code you intend to execute."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Python code snippet to scan."},
            },
            "required": ["code"],
        },
    },

    # ── Category 5: Governance Handoff (3 tools) ─────────────────────────────

    {
        "name": "register_agent_model_run",
        "description": (
            "FINAL STEP BEFORE AUDIT. Register the model predictions with the FinAI Guard system. "
            "Call this after you have successfully run inference and validated predictions. "
            "Returns a model_run_id which you then pass to run_governance_audit."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "target_column": {"type": "string", "description": "Name of the target/label column."},
                "sensitive_columns": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of sensitive attribute column names (e.g. ['age', 'gender']).",
                },
                "y_pred": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "Model predictions (binary: 0/1, or multiclass integers). Must match length of y_test.",
                },
                "y_test": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "True labels from the dataset.",
                },
                "X_test_json": {
                    "type": "string",
                    "description": "JSON string of the test features (list of dicts or 2D list).",
                },
                "feature_names": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of feature column names used by the model.",
                },
                "y_proba": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "Probability scores for positive class (optional, improves ROC-AUC).",
                },
                "model_object_path": {
                    "type": "string",
                    "description": "Path to the loaded model file in workspace (optional, enables SHAP).",
                },
            },
            "required": ["target_column", "sensitive_columns", "y_pred", "y_test", "X_test_json", "feature_names"],
        },
    },
    {
        "name": "run_governance_audit",
        "description": (
            "Run the full FinAI Guard Responsible AI evaluation (fairness, privacy, explainability, risk scoring). "
            "Call this after register_agent_model_run succeeds. "
            "Pass the model_run_id returned by register_agent_model_run."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "model_run_id": {"type": "string", "description": "model_run_id from register_agent_model_run."},
                "sensitive_attributes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Sensitive columns to check for bias.",
                },
            },
            "required": ["model_run_id", "sensitive_attributes"],
        },
    },
    {
        "name": "generate_report",
        "description": "Generate the final PDF governance report. Call after run_governance_audit completes.",
        "parameters": {
            "type": "object",
            "properties": {
                "model_run_id": {"type": "string", "description": "model_run_id to generate report for."},
            },
            "required": ["model_run_id"],
        },
    },
]


def get_tool_names() -> list[str]:
    """Return a list of all registered tool names."""
    return [t["name"] for t in TOOL_SCHEMAS]
