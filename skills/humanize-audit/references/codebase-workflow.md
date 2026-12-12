# Rewrite workflow (codebase)

Used by `/humanize-audit` on code. Every step has a stop condition; never skip a step.
Paths below: `<skill-dir>` is this skill's folder; use `python` instead of `python3` on Windows.

## 1. Prepare

- `git status` must be clean. If not, stop and ask the user.
- `git switch -c humanize/<YYYY-MM-DD>`.
- Find the build, lint, type check and test commands from the README, Makefile,
  `pyproject.toml`, `package.json`, CI config. Not found: ask.
- Do A1 (`style-profile.md`) if it does not exist yet.

## 2. Audit (read only)

- Split into modules (package/folder/file) and draw the dependency graph from imports.
- Run the 3 scripts:
  ```bash
  python3 <skill-dir>/scripts/check_names.py <repo> --refs > audit-names.txt
  python3 <skill-dir>/scripts/check_comments.py <repo> > audit-comments.txt
  python3 <skill-dir>/scripts/check_docx.py <any .docx files> --text
  ```
- List risky names (RISK and SKIP from `check_names.py`, plus what reading shows: entry points,
  routes, registries, string references).
- Measure test coverage (`coverage run -m pytest`, `gcov`/`llvm-cov`...). If it cannot be
  measured, say so.
- Read the code for A5 items the scripts cannot see.
- Write `HUMANIZE_AUDIT.md`:

```markdown
# HUMANIZE_AUDIT
## commands
build: ... | lint: ... | test: ... | coverage: ...
## modules (fix order, leaf modules first)
1. <module> - depends on: - | coverage: x% | names to rename: n | comments to fix: n
## risky names (not renamed unless approved)
- file:line name - reason
## AI traces found by reading (A5)
- file:line - kind
## decisions for the user
- ...
```

**STOP. Wait for the user to approve `HUMANIZE_AUDIT.md`.** With `audit-only`, end here.

## 3. Lock behavior

- Run the existing tests on the original code. They must pass. If not, stop and tell the user.
- Where tests are missing, write characterization tests against the original code:
  - output of public functions for a few representative inputs, error inputs included;
  - CLI output (stdout, stderr, exit code);
  - files written (content, names).
- The tests record current behavior, including behavior that looks like a bug. Fix no bugs here.
- The baseline must pass on the original code. Separate commit: `humanize: add characterization tests`.

## 4. Fix each module

In the audit order. Two commits per module:

- (a) `humanize(<module>): rename functions, fix comments` – only renames (A2), comments and
  docstrings (A3), formatting. Rename call sites, tests and related config in the same commit.
- (b) `humanize(<module>): simplify` – simplification per A4, A5. Only where tests cover it.

## 5. Check after every commit

- build, lint, type check;
- the module's tests, the characterization tests, tests of modules that depend on this one;
- read `git diff HEAD~1`: commit (a) may only contain renames, comments, formatting;
- re-run `check_names.py` and `check_comments.py` on the module: no VIOLATION left;
- Python: compare the AST before/after commit (a); it must be identical:

```python
# ast_same.py: python3 ast_same.py <rev_before> <rev_after> <mapping.json>
# mapping.json: {"NewName": "old_name", ...}
import ast, json, subprocess, sys

def Show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else None

def Norm(src, back):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            node.body = body[1:] or [ast.Pass()]
        for field in ("name", "id", "attr"):
            v = getattr(node, field, None)
            if isinstance(v, str) and v in back:
                setattr(node, field, back[v])
    return ast.dump(tree, include_attributes=False)

before, after, back = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
files = subprocess.run(["git", "diff", "--name-only", before, after, "--", "*.py"],
                       capture_output=True, text=True).stdout.split()
bad = [f for f in files if Show(before, f) is None or Show(after, f) is None
       or Norm(Show(before, f), back) != Norm(Show(after, f), back)]
print("\n".join(f"AST differs: {f}" for f in bad) or f"AST identical: {len(files)} files")
sys.exit(1 if bad else 0)
```

Save this script in a temp folder; never commit it to the user's repo.
Comments are not in the AST; docstrings are dropped before comparing.

Commit (b) is expected to change the AST; rely on the tests there.

## 6. Result per module

- Pass: commit, then record it in `HUMANIZE_PROGRESS.md`:

```markdown
# HUMANIZE_PROGRESS
branch: humanize/<date> | baseline: <commit>
| module | commit (a) | commit (b) | status | notes |
|---|---|---|---|---|
| util | abc123 | def456 | done | |
| io | - | - | reverted | test X failed after 2 attempts: ... |
next: <module>
```

- Fail: at most 2 fix attempts. Still failing: `git revert` (or `git reset --hard` to the commit
  before the module if nothing was pushed), record the reason in `HUMANIZE_PROGRESS.md`, stop and
  tell the user.

## 7. Next module

Only after the current module passes and is committed. After an interruption, read
`HUMANIZE_PROGRESS.md` and continue from the module on the "next" line.

## 8. Finish

- Run the whole test suite.
- Report: functions renamed, comments fixed, skipped items with reasons, decisions for the user.
- End with 1–2 lines: what was skipped, what was not checked, what the risks are.
