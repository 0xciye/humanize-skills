#!/usr/bin/env python3
"""report comments that break the humanize-ai rules: case, length, banners, step labels, emoji, spacing."""
import argparse
import ast
import builtins
import io
import re
import sys
import tokenize
from pathlib import Path

PY_EXT = {".py"}
C_EXT = {".c", ".h", ".cc", ".cpp", ".cxx", ".hh", ".hpp", ".hxx", ".js", ".jsx", ".ts", ".tsx",
         ".java", ".go", ".rs", ".cs", ".kt", ".swift"}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist"}
DIRECTIVE = re.compile(r"noqa|type:\s*ignore|pylint:|pyright:|mypy:|fmt:\s*(off|on|skip)|isort:|"
                       r"eslint|prettier-ignore|NOLINT|clang-format|@ts-|nolint|#region|#endregion|"
                       r"pragma|istanbul|c8 ignore|codespell|cspell", re.I)
LICENSE = re.compile(r"licen[cs]e|copyright|spdx", re.I)
ENCODING = re.compile(r"coding[:=]")
BANNER = re.compile(r"[=\-*#~/+_]{4,}")
STEP = re.compile(r"^\W*step\s*\d+", re.I)
EMOJI = re.compile(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]")
EXEMPT = re.compile(r"`[^`]*`|\"[^\"]*\"|'[^']*'|\w+://\S+|\S*[/\\]\S*")
WORD = re.compile(r"[A-Za-z_][\w.]*")
BUILTINS = set(dir(builtins))
# anti-slop comment patterns (code-style a8)
NARRATION = re.compile(r"^\W*(first|next|then|finally)\s*(,|:|\.\.\.|\u2026|we\b|let's\b)", re.I)
EMPTY_LABEL = re.compile(r"^\W*((main|core|business) logic|helpers?( functions?)?|entry point|error handling|"
                         r"(note|important)\s*:\s*(this is important|please read))\W*$", re.I)
VAGUE_TODO = re.compile(r"^\W*(todo|fixme)\b\W*(improve( this)?|optimi[sz]e( this)?|refactor( this)?|clean ?up|"
                        r"fix (this|later)|add more \w+|handle errors?)?\W*$|"
                        r"^\W*(future improvements?|(additional|more) \w+ can be added here)\W*$", re.I)
END_MARKER = re.compile(r"^\W*end( of)?\s+(if|for|while|loop|function|method|class|switch|try|block|\w+)\W*$", re.I)
ECHO = re.compile(r"@(param|arg)\s+(\{[^}]*\}\s+)?(\w+)\s+(the\s+)?(\w+)\.?\s*$", re.I)
PY_ECHO = re.compile(r"^\s*(\w+)\s*(\([^)]*\))?\s*:\s*(the\s+)?(\w+)\.?\s*$", re.I)
STOP = {"the", "a", "an", "is", "are", "to", "of", "for", "this", "that", "it", "be", "and", "in", "on",
        "by", "as", "new", "here"}


def ListFiles(paths):
    for p in map(Path, paths):
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not SKIP_DIRS & set(f.parts):
                    yield f


def PyComments(src):
    # (line, marker, text, full_line)
    out, code = [], []
    lines = src.splitlines()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT:
                row = tok.start[0]
                out.append((row, "#", tok.string[1:], lines[row - 1].lstrip().startswith("#")))
            elif tok.type == tokenize.NAME:
                code.append(tok.string)
    except (tokenize.TokenError, SyntaxError):
        pass
    return out, set(code)


def CComments(src):
    out, code, i, n, line = [], [], 0, len(src), 1
    line_start = True
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append((line, "//", src[i + 2:j], line_start))
            i = j
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            j = n if j < 0 else j
            body = src[i + 2:j]
            for k, part in enumerate(body.split("\n")):
                out.append((line + k, "/*", re.sub(r"^\s*\*(?!/)", "", part) if k else part, line_start))
            line += body.count("\n")
            i = j + 2
        elif c in "\"'`":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                elif src[j] == "\n":
                    line += 1
                j += 1
            i = j + 1
        else:
            if c == "\n":
                line += 1
                line_start = True
            elif not c.isspace():
                line_start = False
                m = re.match(r"[A-Za-z_]\w*", src[i:i + 200])
                if m:
                    code.append(m.group())
                    i += len(m.group())
                    continue
            i += 1
    return out, set(code)


def BadCaps(text, idents):
    rest = EXEMPT.sub(" ", text)
    bad = []
    for w in WORD.findall(rest):
        if not any(ch.isupper() for ch in w):
            continue
        # identifiers (incl. CamelCase like KeyError), codes like E1001 or foo.Bar, all-caps stay
        w = w.rstrip(".")
        if w in idents or w in BUILTINS or re.search(r"[\d_.]", w) or w.isupper() \
                or any(ch.isupper() for ch in w[1:]):
            continue
        bad.append(w)
    return bad


def Tokens(code):
    out = set()
    for ident in re.findall(r"[A-Za-z_]\w*|\d+", code):
        out |= {w.lower() for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", ident)}
    return out


def Restates(text, code):
    # every content word of the comment already sits in the code it describes
    words = {w for w in re.findall(r"[a-z]+|\d+", text.lower()) if w not in STOP}
    return len(words) >= 2 and words <= Tokens(code)


def Echoes(text):
    m = ECHO.search(text)
    if m and m.group(3).lower() == m.group(5).lower():
        return True
    m = PY_ECHO.match(text)
    return bool(m and m.group(1).lower() == m.group(4).lower())


def Blocks(comments):
    # consecutive full-line comments form one block
    blocks = []
    for c in comments:
        prev = blocks[-1][-1] if blocks else None
        if prev and c[3] and prev[3] and c[1] == prev[1] and c[0] == prev[0] + 1:
            blocks[-1].append(c)
        else:
            blocks.append([c])
    return blocks


def Docstrings(src):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = ast.get_docstring(node, clean=True)
            if doc and node.body:
                out.append((node.body[0].lineno, doc))
    return out


def CheckFile(path, args, spacing):
    src = path.read_text(encoding="utf-8", errors="replace")
    is_py = path.suffix in PY_EXT
    comments, idents = (PyComments if is_py else CComments)(src)
    lines = src.splitlines()
    found = []
    first_code = next((i for i, t in enumerate(src.splitlines(), 1)
                       if t.strip() and not t.strip().startswith(("#", "//", "/*", "*"))), 10**9)

    for block in Blocks(comments):
        row = block[0][0]
        joined = " ".join(c[2] for c in block)
        if row < first_code and LICENSE.search(joined):
            continue
        kept = []
        for line, marker, text, _ in block:
            if (line == 1 and text.startswith("!")) or (is_py and line <= 2 and ENCODING.search(text)):
                continue
            if DIRECTIVE.search(text):
                continue
            kept.append((line, marker, text))
            if BANNER.search(text):
                found.append((line, "banner", text.strip()[:60]))
            if STEP.search(text):
                found.append((line, "step label", text.strip()[:60]))
            elif NARRATION.search(text):
                found.append((line, "narration", text.strip()[:60]))
            for pat, rule in ((EMPTY_LABEL, "empty label"), (VAGUE_TODO, "vague todo"), (END_MARKER, "end marker")):
                if pat.search(text) and len(text.split()) <= 6:
                    found.append((line, rule, text.strip()[:60]))
            if Echoes(text):
                found.append((line, "signature echo", text.strip()[:60]))
            if EMOJI.search(text):
                found.append((line, "emoji", text.strip()[:60]))
            caps = BadCaps(text, idents)
            if caps:
                found.append((line, "uppercase", ", ".join(caps[:6])))
            if marker in ("#", "//") and text and spacing.get(marker) is not None:
                has_space = text[0] == " "
                if text.strip() and has_space != spacing[marker]:
                    want = "a space" if spacing[marker] else "no space"
                    found.append((line, "spacing", f"codebase uses {want} after {marker}"))
        body = [k for k in kept if k[2].strip() and not BANNER.fullmatch(k[2].strip())]
        # the last line of a block sits right above the code it may only repeat
        if body and not ECHO.search(body[-1][2]):
            line, marker, text = body[-1]
            if block[0][3]:
                code = next((t for t in lines[line:] if t.strip() and not t.strip().startswith(("#", "//", "/*", "*"))), "")
            else:
                code = lines[line - 1].split(marker)[0]
            if Restates(text, code):
                found.append((line, "restates the code", text.strip()[:60]))
        if len(body) > args.max_lines:
            found.append((body[0][0], "too long", f"{len(body)} lines > {args.max_lines}"))

    if is_py and args.docstrings:
        for line, doc in Docstrings(src):
            n = len([t for t in doc.splitlines() if t.strip()])
            if n > args.max_lines:
                found.append((line, "docstring too long", f"{n} lines > {args.max_lines}"))
            caps = BadCaps(doc, idents)
            if caps:
                found.append((line, "docstring uppercase", ", ".join(caps[:6])))
            if EMOJI.search(doc):
                found.append((line, "docstring emoji", doc.splitlines()[0][:60]))
            for t in doc.splitlines():
                if Echoes(t):
                    found.append((line, "docstring signature echo", t.strip()[:60]))
    return found, comments


def Spacing(files, mode):
    if mode != "auto":
        v = mode == "yes"
        return {"#": v, "//": v}
    votes = {"#": [0, 0], "//": [0, 0]}
    for f in files:
        src = f.read_text(encoding="utf-8", errors="replace")
        comments, _ = (PyComments if f.suffix in PY_EXT else CComments)(src)
        for line, marker, text, _ in comments:
            if marker in votes and text.strip() and not text.startswith("!"):
                votes[marker][text[0] == " "] += 1
    # majority wins; a tie means no rule
    return {m: (None if v[0] == v[1] else v[1] > v[0]) for m, v in votes.items()}


def Main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--max-lines", type=int, default=3)
    ap.add_argument("--space", choices=["auto", "yes", "no"], default="auto")
    ap.add_argument("--no-docstrings", dest="docstrings", action="store_false")
    args = ap.parse_args()

    files = [f for f in ListFiles(args.paths) if f.suffix in PY_EXT | C_EXT]
    spacing = Spacing(files, args.space)
    total = 0
    for f in files:
        found, _ = CheckFile(f, args, spacing)
        for line, rule, detail in sorted(found):
            print(f"{f}:{line}: {rule}: {detail}")
        total += len(found)
    print(f"\n{len(files)} files, {total} problems")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(Main())
