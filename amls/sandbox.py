"""Run trainer-written tools safely.

A tool is a small Python function `run(...)` that ships in the bundle.
It is checked statically before it is accepted, and it always executes
in a separate interpreter with no network, no file access, a short CPU
limit and a small set of builtins. Document text is passed in as data.
"""
from __future__ import annotations

import ast
import json
import subprocess
import sys

ALLOWED_IMPORTS = {"re", "datetime", "math", "decimal", "json", "calendar", "string", "collections", "itertools"}
BANNED_NAMES = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "getattr", "setattr",
                "delattr", "input", "breakpoint", "exit", "quit", "help", "object", "type", "super", "memoryview",
                "classmethod", "staticmethod", "property", "__builtins__"}
MAX_CODE_CHARS = 4000
# Modules the allowed ones load on first use (datetime.strptime imports _strptime). A tool's own source
# still may not import them: the static check below reads the source, this list only serves the runtime guard.
LAZY_INTERNALS = {"_strptime", "time", "locale", "_locale"}


def check_code(code: str) -> list[str]:
    """Static check. Returns a list of problems; empty means acceptable."""
    problems = []
    if len(code) > MAX_CODE_CHARS:
        problems.append(f"tool code is {len(code)} characters; the limit is {MAX_CODE_CHARS}")
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"syntax error: {e.msg} (line {e.lineno})"]
    if not any(isinstance(n, ast.FunctionDef) and n.name == "run" for n in tree.body):
        problems.append("the tool must define a top-level function named run")
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] not in ALLOWED_IMPORTS:
                    problems.append(f"import of {a.name!r} is not allowed")
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] not in ALLOWED_IMPORTS:
                problems.append(f"import from {node.module!r} is not allowed")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            problems.append(f"access to private attribute {node.attr!r} is not allowed")
        elif isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            problems.append(f"use of {node.id!r} is not allowed")
        elif isinstance(node, (ast.ClassDef, ast.Global, ast.Nonlocal, ast.With, ast.AsyncFunctionDef, ast.AsyncWith, ast.Await)):
            problems.append(f"{type(node).__name__} is not allowed in a tool")
    return sorted(set(problems))


_WORKER = r'''
import json, sys
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
except Exception:
    pass
ALLOWED = set(%r)
_real_import = __import__
def _imp(name, globals=None, locals=None, fromlist=(), level=0):
    if name.split(".")[0] not in ALLOWED:
        raise ImportError("import of %%s is not allowed" %% name)
    return _real_import(name, globals, locals, fromlist, level)
SAFE = {k: __builtins__.__dict__[k] for k in (
    "abs all any bool dict enumerate filter float int len list map max min range repr reversed round "
    "set sorted str sum tuple zip isinstance ValueError Exception TypeError KeyError IndexError "
    "AttributeError ZeroDivisionError StopIteration True False None chr ord divmod pow frozenset").split()}
SAFE["__import__"] = _imp
SAFE["print"] = lambda *a, **k: None
job = json.loads(sys.stdin.read())
fns = {}
for name, code in job["tools"].items():
    g = {"__builtins__": SAFE, "__name__": "tool"}
    try:
        exec(compile(code, "<tool %%s>" %% name, "exec"), g)
        fns[name] = g["run"]
    except BaseException as e:
        fns[name] = e
out = []
for call in job["calls"]:
    fn = fns.get(call["tool"])
    try:
        if isinstance(fn, BaseException):
            raise fn
        out.append({"ok": True, "value": fn(*call["args"])})
    except BaseException as e:
        out.append({"ok": False, "error": "%%s: %%s" %% (type(e).__name__, str(e)[:200])})
sys.stdout.write(json.dumps(out, default=str))
''' % (sorted(ALLOWED_IMPORTS | LAZY_INTERNALS),)


def run_tools(tools: dict[str, str], calls: list[dict], timeout: float = 15.0) -> list[dict]:
    """Run calls [{tool, args}] against tool sources in an isolated interpreter."""
    if not calls:
        return []
    job = json.dumps({"tools": tools, "calls": calls})
    try:
        proc = subprocess.run([sys.executable, "-I", "-c", _WORKER], input=job, capture_output=True,
                              text=True, timeout=timeout, env={"PATH": "/usr/bin:/bin"}, cwd="/")
        return json.loads(proc.stdout)
    except subprocess.TimeoutExpired:
        return [{"ok": False, "error": "timeout"} for _ in calls]
    except (json.JSONDecodeError, OSError) as e:
        detail = (proc.stderr[-200:] if "proc" in locals() else str(e))
        return [{"ok": False, "error": f"sandbox failure: {detail}"} for _ in calls]
