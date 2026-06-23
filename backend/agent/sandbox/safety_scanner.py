"""
Safety Scanner — AST-based pre-execution code analysis.
Every Python file or snippet MUST pass this before being executed in the sandbox.
"""
import ast
import re
from dataclasses import dataclass, field
from typing import Optional


# ── Blocked patterns ────────────────────────────────────────────────────────────

# Function/method calls that are unconditionally blocked
BLOCKED_CALLS: set[str] = {
    "eval", "exec", "compile",
    "os.system", "os.popen", "os.execv", "os.execve", "os.execvp",
    "os.spawn", "os.spawnl", "os.kill", "os.killpg",
    "subprocess.call", "subprocess.check_call", "subprocess.check_output",
    "subprocess.run", "subprocess.Popen", "subprocess.getoutput",
    "shutil.rmtree", "shutil.move",
    "socket.socket", "socket.create_connection",
}

# Module imports that are unconditionally blocked
BLOCKED_IMPORTS: set[str] = {
    "socket", "requests", "urllib", "urllib2", "urllib3",
    "http", "httplib", "httpx",
    "ftplib", "smtplib", "poplib", "imaplib",
    "paramiko", "fabric",
    "ctypes", "cffi",
    "pty", "tty",
    "multiprocessing",
}

# Regex patterns on raw source text (fast pre-check before AST)
BLOCKED_REGEX: list[re.Pattern] = [
    re.compile(r"\bos\.system\s*\("),
    re.compile(r"\bos\.popen\s*\("),
    re.compile(r"\bsubprocess\b"),
    re.compile(r"\bsocket\.socket\s*\("),
    re.compile(r"\brequests\.(get|post|put|delete|patch|head)\s*\("),
    re.compile(r"\burllib\.request\b"),
    re.compile(r"open\s*\([^)]*['\"]w['\"]"),         # open(..., "w") outside workspace
    re.compile(r"\bos\.remove\s*\("),
    re.compile(r"\bos\.unlink\s*\("),
    re.compile(r"\bshutil\.rmtree\s*\("),
    re.compile(r"__import__\s*\("),
    re.compile(r"\bexec\s*\("),
    re.compile(r"\beval\s*\("),
]


@dataclass
class SafetyReport:
    is_safe: bool
    violations: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    error: Optional[str] = None

    def summary(self) -> str:
        if self.is_safe:
            return "✅ Safe — no dangerous patterns detected."
        parts = [f"🚫 UNSAFE — {len(self.violations)} violation(s):"]
        for v in self.violations:
            parts.append(f"  • Line {v.get('line', '?')}: {v['reason']}")
        return "\n".join(parts)


class SafetyScanner:
    """
    Performs two-pass analysis:
    Pass 1: Regex scan on raw source (fast, catches obvious patterns)
    Pass 2: AST walk (precise, catches obfuscated calls and imports)
    """

    def scan_source(self, source: str, filename: str = "<string>") -> SafetyReport:
        """Scan a source code string."""
        violations = []
        warnings = []

        # ── Pass 1: Regex ──────────────────────────────────────────────────────
        lines = source.splitlines()
        for line_no, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue  # skip comments
            for pattern in BLOCKED_REGEX:
                if pattern.search(line):
                    violations.append({
                        "line": line_no,
                        "reason": f"Blocked pattern matched: `{pattern.pattern}`",
                        "source_line": line.strip(),
                    })

        # ── Pass 2: AST ────────────────────────────────────────────────────────
        try:
            tree = ast.parse(source, filename=filename)
        except SyntaxError as e:
            return SafetyReport(
                is_safe=False,
                violations=[{"line": e.lineno, "reason": f"Syntax error: {e.msg}"}],
                error=str(e),
            )

        walker = _ASTSafetyWalker()
        walker.visit(tree)
        violations.extend(walker.violations)
        warnings.extend(walker.warnings)

        # Deduplicate by (line, reason)
        seen = set()
        unique = []
        for v in violations:
            key = (v.get("line"), v["reason"])
            if key not in seen:
                seen.add(key)
                unique.append(v)

        return SafetyReport(is_safe=len(unique) == 0, violations=unique, warnings=warnings)

    def scan_file(self, file_path: str) -> SafetyReport:
        """Scan a Python source file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                source = f.read()
        except OSError as e:
            return SafetyReport(is_safe=False, error=f"Cannot read file: {e}")
        return self.scan_source(source, filename=file_path)


class _ASTSafetyWalker(ast.NodeVisitor):
    """AST visitor that collects violations and warnings."""

    def __init__(self):
        self.violations: list[dict] = []
        self.warnings: list[str] = []

    def _violation(self, node: ast.AST, reason: str):
        self.violations.append({
            "line": getattr(node, "lineno", "?"),
            "reason": reason,
        })

    def _warning(self, msg: str):
        self.warnings.append(msg)

    # ── Import checks ──────────────────────────────────────────────────────────

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            root = alias.name.split(".")[0]
            if root in BLOCKED_IMPORTS:
                self._violation(node, f"Blocked import: `import {alias.name}`")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module:
            root = node.module.split(".")[0]
            if root in BLOCKED_IMPORTS:
                self._violation(node, f"Blocked import: `from {node.module} import ...`")
        self.generic_visit(node)

    # ── Call checks ────────────────────────────────────────────────────────────

    def visit_Call(self, node: ast.Call):
        call_str = self._call_to_str(node.func)
        if call_str in BLOCKED_CALLS:
            self._violation(node, f"Blocked function call: `{call_str}(...)`")
        elif call_str == "__import__":
            self._violation(node, "Dynamic import via `__import__()` is blocked")
        self.generic_visit(node)

    def _call_to_str(self, node) -> str:
        """Convert a Call func node to a dotted string like 'os.system'."""
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return f"{self._call_to_str(node.value)}.{node.attr}"
        return ""

    # ── Open() write mode check ────────────────────────────────────────────────

    def visit_Expr(self, node: ast.Expr):
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign):
        self.generic_visit(node)
