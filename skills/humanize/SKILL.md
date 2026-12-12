---
name: humanize
description: Write new code or a new company/project report (.docx/.pdf) from scratch so it reads as written by the user. Code - PascalCase function names, short lowercase comments, minimal ponytail-style code. Reports - Times New Roman, black text only, no colors, administrative-style layout. Use /humanize-audit instead to audit and fix an existing codebase or report. Triggers - /humanize, humanize, write like me, viết như người, báo cáo công ty, báo cáo project.
compatibility: Any agent that reads SKILL.md. Bundled checkers need Python 3; C/C++ name checks need clang.
metadata:
  argument-hint: "[what to write]"
---

# /humanize

Write new code or a new report that reads as written by the user, in the right style from the
first line. To audit and fix existing code or reports, use `/humanize-audit`;
for app or web UI (layout, color, components, UI copy), use `/humanize-ui` (separate skills; this
one works on its own).

Invoked as `/humanize` where the agent supports skill commands, otherwise by name ("use the humanize skill").
The request is the text the user gave with the command or message (what to write); agents that substitute
`$ARGUMENTS` pass it as: $ARGUMENTS

Priority: (1) code, (2) .docx/.pdf reports, (3) anything else: only remove AI traces.

## Config (the user may change it)

```yaml
function_case: PascalCase
comment_case: lowercase
comment_max_lines: 3          # default 1 line, up to 3 where truly needed
comment_space_after_marker: auto   # follow the existing codebase
apply_to_docstrings: true
acronym_style: auto           # follow the codebase; if none, capitalize only the first letter (ParseHttpUrl)
```

If the user overrides a value in the request, use it for the scripts too
(`--max-lines`, `--space`, `--no-docstrings`).

If it is unclear what to write (code, report, other), ask.

## Code

### First step: learn the user's style (A1)

- Samples: files the user names; otherwise the user's commits
  (`git log --author=<name> --name-only`, read their diffs, skip generated files).
- Write `style-profile.md`: indentation, line length, braces, comment density, comment language,
  variable naming, error handling, import order. Template: `references/code-style.md` §A1.
- Rules A2, A3, A4 always win over the style profile.
- No samples at all (new repo, no user commits): ask, do not guess.

### Hard rules

1. Function and method names are PascalCase, no underscores (`load_user_settings` → `LoadUserSettings`).
   Variables, constants, classes keep their style. Details and exceptions: `references/code-style.md` §A2.
2. Do not rename names fixed by the language/framework (`__init__`, `main`, constructors,
   overrides, test runner prefixes: pytest uses `testLoadUserSettings`) or names called from
   outside the repo (published APIs, endpoints, FFI, exported symbols, string/reflection lookups).
3. Ask first: Go (capital first letter means exported), Rust (needs `#![allow(non_snake_case)]`),
   a linter that flags the naming (disable only that rule).
4. Comments are lowercase, 1 line (3 at most), and say only *why*. No banners, `# Step 1:`, emoji,
   long block comments, long docstrings on short functions. Deliberate shortcuts:
   `# shortcut: <limit>, <when to upgrade>`. Remove comment slop (restating, narration, empty labels,
   vague TODOs, signature echo, end markers); keep comments on intent, security, workarounds,
   edge cases (`references/code-style.md` §A8).
5. Minimal code, following the 7-step ponytail ladder (`references/code-style.md` §A4). Read first,
   be lazy in the solution. Never cut trust-boundary validation, error handling that prevents
   data loss, security, accessibility, or anything the user asked for explicitly.
6. Logic with branches, loops, parsers, money or security: leave 1 small test or a self-checking
   assert. Without that check the work is not done.
7. Commit messages follow the user's own commits, else terse Conventional Commits: imperative,
   why over what, no "This commit…", no emoji, no `Co-Authored-By` or other AI trailer
   (`references/code-style.md` §A6).

### Before handing over

```bash
python3 <skill-dir>/scripts/check_names.py <new files>
python3 <skill-dir>/scripts/check_comments.py <new files>
```

Both must exit 0, or every remaining finding must be a `RISK`/`SKIP` you explain. Run the test
you left. Scripts cannot see obvious comments, needless wrappers, broad try/except or generic
names (`result`, `data`, `temp`): reread the code for those (`references/code-style.md` §A5).

## Reports (.docx, .pdf)

- A4 portrait. Margins: top/bottom 20–25 mm, left 30–35 mm, right 15–20 mm.
- Times New Roman everywhere: cover, headings, header, footer, notes, tables, page numbers.
- Body 13–14 pt, justified, first-line indent. Section headings black, bold, ranked by
  numbering and size.
- Page numbers: Arabic, 13–14 pt, centered in the top margin, hidden on the first page.
- All text black. No highlight, no shading, no theme colors. Override default styles that carry color.
- Administrative layout only: no national emblem line, motto, document number or recipients list.
- Company template exists: use it, but it must still pass `check_docx.py`.
- PDF: build the .docx first, convert with LibreOffice headless, embed fonts; `pdffonts` must
  list only Times New Roman.
- Writing style, numbering scheme, phrases to avoid: `references/report-style.md`.

Use the docx skill, if available, to build the file; this skill only sets the style.
Before handing over: `python3 <skill-dir>/scripts/check_docx.py <file.docx> --text` must exit 0.

## Anything else

Only remove AI traces: emoji, decorative characters, banners, stray markdown, the phrases in the
"Avoid" list and the "Plain writing" rules of `references/report-style.md` §C3. Do not change other
formatting or layout.

## Scripts

Scripts live in this skill's folder: run them as `python3 <skill-dir>/scripts/<name>.py` (`python` on
Windows), where `<skill-dir>` is the folder holding this SKILL.md.
Exit code 0 when clean, 1 on findings, 2 on usage errors.

```bash
python3 scripts/check_names.py <path...> [--refs] [--clang-arg=-I...]
python3 scripts/check_comments.py <path...> [--max-lines 3] [--space auto|yes|no] [--no-docstrings]
python3 scripts/check_docx.py <file.docx...> [--all] [--text]
```

- `check_names.py`: Python via `ast`; C/C++ via clang's JSON AST (needs `clang` on PATH).
  Findings are `VIOLATION` (safe to rename), `RISK` (ask or report only), `SKIP` (fixed by the
  language). `--refs` lists every line that mentions each name.
- `check_comments.py`: Python and C-style comments (`//`, `/* */`). Flags wrong uppercase, long
  comments, banners, `Step N`, emoji, spacing after the marker that differs from the majority.
- `check_docx.py`: color, highlight, shading, fonts (theme included), page size, margins.
  Problems inside unused styles are folded into one line (still counted); `--all` shows them.
  `--text` adds wording checks: em dash, straight quotes, emoji, markdown marks, Title Case
  headings, AI phrases.

## When done

Short summary: what was written, what was checked, what the user must decide. End with 1–2
lines: what was skipped, what was not checked, what the risks are.

## References

- `references/code-style.md`: naming, comments, minimal code, AI traces.
- `references/report-style.md`: report layout, no color, writing style, PDF.
