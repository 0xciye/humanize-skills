#!/usr/bin/env python3
"""report functions and methods that are not pascalcase (python via ast, c/c++ via clang)."""
import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PY_EXT = {".py"}
C_EXT = {".c", ".h"}
CPP_EXT = {".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx"}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist"}
PASCAL = re.compile(r"^[A-Z][A-Za-z0-9]*$")
TEST_NAME = re.compile(r"^test([A-Z0-9][A-Za-z0-9]*)?$")
TEST_PREFIX = re.compile(r"^test(_|[A-Z0-9]|$)")
FRAMEWORK = {
    "main", "setUp", "tearDown", "setUpClass", "tearDownClass", "setUpModule", "tearDownModule",
    "asyncSetUp", "asyncTearDown", "setup_module", "teardown_module", "setup_function",
    "teardown_function", "setup_method", "teardown_method", "setup_class", "teardown_class",
}
PLAIN_DECORATORS = {"staticmethod", "classmethod", "property", "abstractmethod", "wraps",
                    "cache", "lru_cache", "cached_property", "overload", "override"}


def ToPascal(name):
    prefix = ""
    if TEST_PREFIX.match(name):
        prefix, name = "test", name[4:]
    words = re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+", name)
    return prefix + "".join(w.capitalize() for w in words)


def IsOk(name):
    if TEST_PREFIX.match(name):
        return bool(TEST_NAME.match(name))
    return bool(PASCAL.match(name))


def ListFiles(paths):
    for p in map(Path, paths):
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not SKIP_DIRS & set(f.parts):
                    yield f


def DecoratorName(node):
    while isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Attribute):
        return node.attr
    return getattr(node, "id", "")


def CheckPython(path, strings):
    src = path.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [(path, e.lineno or 0, "ERROR", "-", "", f"syntax error: {e.msg}")]
    exported = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "__all__" for t in node.targets):
            exported |= {c.value for c in ast.walk(node.value) if isinstance(c, ast.Constant)}
    classes = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    out = []

    def Methods(cls):
        return {f.name for f in cls.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))}

    def Visit(node, cls):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                Visit(child, child)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.append(Judge(child, cls))
                Visit(child, None)
            else:
                Visit(child, cls)

    def Judge(fn, cls):
        name, line = fn.name, fn.lineno
        if name.startswith("__") and name.endswith("__"):
            return (path, line, "SKIP", name, "", "dunder")
        if name in FRAMEWORK or name.startswith("pytest_"):
            return (path, line, "SKIP", name, "", "framework/test runner")
        if IsOk(name):
            return None
        new = ToPascal(name.lstrip("_"))
        if cls is not None:
            bases = [getattr(b, "id", getattr(b, "attr", "")) for b in cls.bases]
            for b in bases:
                if b in classes and name in Methods(classes[b]):
                    return (path, line, "SKIP", name, new, f"override of {b}.{name}")
            if [b for b in bases if b not in ("object", "")]:
                return (path, line, "RISK", name, new, f"may override a method of {', '.join(bases)}")
        deco = [DecoratorName(d) for d in fn.decorator_list]
        deco = [d for d in deco if d not in PLAIN_DECORATORS]
        if name in exported:
            return (path, line, "RISK", name, new, "listed in __all__")
        if name in strings:
            return (path, line, "RISK", name, new, "referenced in a string literal")
        if deco:
            return (path, line, "RISK", name, new, f"decorator may register by name: @{deco[0]}")
        if name.startswith("_"):
            return (path, line, "RISK", name, new, "private underscore prefix")
        return (path, line, "VIOLATION", name, new, "")

    Visit(tree, None)
    return [r for r in out if r]


def PyStrings(files):
    found = set()
    for f in files:
        try:
            tree = ast.parse(f.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant) and isinstance(n.value, str):
                found |= set(re.findall(r"[A-Za-z_]\w*", n.value))
    return found


def CheckClang(path, clang_args):
    clang = shutil.which("clang")
    if not clang:
        return [(path, 0, "ERROR", "-", "", "clang not found in PATH")]
    lang = "c" if path.suffix in C_EXT else "c++"
    std = [] if lang == "c" else ["-std=c++17"]
    cmd = [clang, "-x", lang, *std, "-fsyntax-only", "-Xclang", "-ast-dump=json", *clang_args, str(path)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        root = json.loads(r.stdout)
    except json.JSONDecodeError:
        return [(path, 0, "ERROR", "-", "", "clang produced no ast: " + r.stderr.strip()[:200])]
    target = path.resolve()
    state = {"file": None, "line": 0}
    out, seen = [], set()

    # clang json omits file/line when unchanged, so track them in dump order
    def Track(loc):
        if not loc:
            return
        for sub in ("spellingLoc", "expansionLoc"):
            Track(loc.get(sub))
        if "file" in loc:
            state["file"] = loc["file"]
        if "line" in loc:
            state["line"] = loc["line"]

    def Here():
        return state["file"] and Path(state["file"]).resolve() == target

    def Walk(node, extern_c):
        Track(node.get("loc"))
        line, here = state["line"], Here()
        rng = node.get("range", {})
        Track(rng.get("begin"))
        Track(rng.get("end"))
        kind = node.get("kind")
        if kind == "LinkageSpecDecl" and node.get("language") == "C":
            extern_c = True
        if kind in ("FunctionDecl", "CXXMethodDecl") and here and not node.get("isImplicit") \
                and "previousDecl" not in node:
            Add(node, line, extern_c)
        for child in node.get("inner", []):
            Walk(child, extern_c)

    def Add(node, line, extern_c):
        name = node.get("name", "")
        if not name or name.startswith("operator") or (name, line) in seen:
            return
        seen.add((name, line))
        inner = {c.get("kind") for c in node.get("inner", [])}
        new = ToPascal(name)
        if name == "main":
            out.append((path, line, "SKIP", name, "", "entry point"))
        elif IsOk(name):
            return
        elif extern_c:
            out.append((path, line, "SKIP", name, new, 'extern "C" (ffi)'))
        elif "OverrideAttr" in inner or "FinalAttr" in inner:
            out.append((path, line, "SKIP", name, new, "override"))
        elif node.get("virtual"):
            out.append((path, line, "RISK", name, new, "virtual: subclasses must be renamed too"))
        elif {"DLLExportAttr", "VisibilityAttr"} & inner:
            out.append((path, line, "RISK", name, new, "exported symbol"))
        else:
            out.append((path, line, "VIOLATION", name, new, ""))

    Walk(root, False)
    return out


def FindRefs(name, files):
    pat = re.compile(rf"\b{re.escape(name)}\b")
    for f in files:
        for i, text in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if pat.search(text):
                yield f"      {f}:{i}: {text.strip()[:100]}"


def Main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--refs", action="store_true", help="list every line that mentions each name")
    ap.add_argument("--clang-arg", action="append", default=[], help="extra clang flag, repeatable")
    args = ap.parse_args()

    files = list(ListFiles(args.paths))
    py = [f for f in files if f.suffix in PY_EXT]
    cc = [f for f in files if f.suffix in C_EXT | CPP_EXT]
    strings = PyStrings(py)
    rows = [r for f in py for r in CheckPython(f, strings)]
    rows += [r for f in cc for r in CheckClang(f, args.clang_arg)]
    text_files = [f for f in files if f.suffix in PY_EXT | C_EXT | CPP_EXT | {".json", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".txt", ".md"}]

    order = {"ERROR": 0, "VIOLATION": 1, "RISK": 2, "SKIP": 3}
    for path, line, kind, name, new, why in sorted(rows, key=lambda r: (order[r[2]], str(r[0]), r[1])):
        arrow = f" -> {new}" if new else ""
        note = f" ({why})" if why else ""
        print(f"{path}:{line}: {kind} {name}{arrow}{note}")
        if args.refs and kind in ("VIOLATION", "RISK"):
            for ref in FindRefs(name, text_files):
                print(ref)
    counts = {k: sum(r[2] == k for r in rows) for k in order}
    print(f"\n{len(py) + len(cc)} files: " + ", ".join(f"{v} {k.lower()}" for k, v in counts.items()))
    if counts["ERROR"]:
        return 2
    return 1 if counts["VIOLATION"] or counts["RISK"] else 0


if __name__ == "__main__":
    sys.exit(Main())
