---
name: humanize-audit
description: Audit an entire existing codebase (or an existing .docx/.pdf report) for AI-written traces and fix it so it reads as written by the user - PascalCase function names, short lowercase comments, minimal code, black Times New Roman reports - module by module with behavior checks and separate commits. Use /humanize instead to write something new. Triggers - /humanize-audit, audit codebase, humanize this repo, sửa code AI, audit báo cáo.
argument-hint: "[path or report file] [audit-only]"
---

# /humanize-audit

Audit an existing codebase or report, then fix it module by module without changing behavior.
To write something new, use `/humanize`.

Target: $ARGUMENTS (empty means the current repository). With `audit-only`, stop after step 2.

## Shared files

The style rules and checkers live in the sibling skill `humanize` (installed next to this one):

- `../humanize/references/code-style.md`: naming (A2), comments (A3), minimal code (A4), AI traces (A5).
- `../humanize/references/report-style.md`: report layout and writing style.
- `../humanize/scripts/check_names.py`, `check_comments.py`, `check_docx.py`.

If that folder is missing, say so and stop: this skill does not work without it.
Config (PascalCase, lowercase comments, `comment_max_lines: 3`...) is the one in `../humanize/SKILL.md`.

## Hard rules

- Clean git tree, branch `humanize/<YYYY-MM-DD>`.
- Learn the user's style first (A1): write `style-profile.md`; A2–A4 win over it.
- After the audit, STOP and wait for the user to approve `HUMANIZE_AUDIT.md`.
- Lock behavior before any edit: existing tests or characterization tests; the baseline must
  pass on the original code.
- Two commits per module, leaf modules first: (a) renames and comments only, (b) simplification.
  Commit messages follow `code-style.md` §A6 (the user's convention first).
- After every commit: build, lint, type check, tests; commit (a) may only contain renames,
  comments and formatting; for Python the AST before/after (a) must be identical.
- Rename with LSP rename or an AST/token tool, never blind sed. List every affected place first.
- Never rename, only report: framework-fixed names, overrides, names used from outside the repo
  or through strings/reflection/`getattr`.
- A5 items (broad try/except, redundant null checks, extra logging, pass-through wrappers,
  generic names) are changed only in commit (b) and only where the locked tests cover them;
  otherwise report them.
- A failing module gets at most 2 fix attempts; then revert it, record why, stop and tell the user.
- Record progress in `HUMANIZE_PROGRESS.md` so the work can resume after an interruption.

## Steps

1. Prepare: clean tree, branch, find build/lint/test commands.
2. Audit (read only): modules and dependency graph, run the 3 scripts, risky names, test
   coverage, A5 items found by reading, review findings per `code-style.md` §A7 (each with a
   concrete case, numbered); write `HUMANIZE_AUDIT.md`. **STOP for approval.**
3. Lock behavior: run existing tests, add characterization tests, commit the baseline.
4. Fix each module: commit (a), check, commit (b), check.
5. Finish: full test suite and final report.

Every step in detail, file templates and the `ast_same.py` checker:
`references/codebase-workflow.md`.

## Reports

1. Run `check_docx.py --text` and read the text against `report-style.md` §C3; write the findings.
   **STOP for approval.**
2. Fix styles and wording; keep every section and figure.
3. Re-run `check_docx.py` until it exits 0; compare page count and text before/after so nothing is lost.
4. PDF requested: follow `report-style.md` §C4.

## Final report

Functions renamed, comments fixed, items skipped with reasons, decisions left to the user.
End with 1–2 lines: what was skipped, what was not checked, what the risks are.
