# humanize skills

Three agent skills (SKILL.md format, slash commands in Claude Code) that make AI-written code,
reports and UI read as written by you.

| Skill | Command | Does |
|---|---|---|
| `humanize/` | `/humanize [what to write]` | writes new code or a new .docx/.pdf report in your style from the first line |
| `humanize-audit/` | `/humanize-audit [path] [audit-only]` | audits an existing codebase or report, stops for your approval, then fixes it module by module with behavior checks |
| `humanize-ui/` | `/humanize-ui [audit] [what or path]` | builds or audits app and web UI without generated-looking defaults |

## Rules in short

- **Code:** function and method names in PascalCase (framework-fixed names are left alone);
  comments lowercase, one line, three at most, saying why; no comment slop (banners, step
  narration, restating the code, vague TODOs, signature echo); minimal code; terse commit
  messages with no AI attribution trailer.
- **Rewrite workflow:** clean branch, audit, stop for approval, characterization tests as a
  baseline, two commits per module (renames and comments, then simplification), AST comparison
  for Python, at most two fix attempts before revert.
- **Reports:** A4 portrait, set margins, Times New Roman everywhere, black text only, no
  highlight or shading, Vietnamese administrative layout without the national header, plain
  writing, sentence-case headings, curly quotes.
- **UI:** design direction first, rules R-01…R-40 (hard gate, purpose gate, quality locks),
  surface modes and a two-pass plan, forms, interaction and motion standards, a delivery gate
  with a recorded click-through.

## Install

Copy the three folders side by side into a skills directory. `humanize-audit` uses the scripts
and references inside `humanize`, so install both.

```bash
cp -r humanize humanize-audit humanize-ui ~/.claude/skills/      # every project
cp -r humanize humanize-audit humanize-ui .claude/skills/        # one project
```

## Checkers

Python 3, standard library only. Exit code 0 when clean, 1 on findings, 2 on usage errors.
Every finding is a candidate to confirm by reading.

| Script | Reads | Flags |
|---|---|---|
| `humanize/scripts/check_names.py <path...> [--refs]` | Python (`ast`), C/C++ (clang JSON AST, needs `clang` on PATH) | functions and methods not in PascalCase, split into VIOLATION, RISK (strings, exports, overrides, private) and SKIP (dunder, `main`, test hooks, FFI) |
| `humanize/scripts/check_comments.py <path...>` | Python, and `//` `/* */` comments in C-style languages | uppercase, length, banners, step labels, narration, empty labels, vague TODOs, end markers, signature echo, comments that repeat the next line, emoji, spacing after the marker |
| `humanize/scripts/check_docx.py <file.docx...> [--all] [--text]` | .docx | text color, highlight, shading, borders, fonts (theme included), A4 size and margins; `--text` adds em dash, straight quotes, Title Case headings, markdown marks and AI phrases |
| `humanize-ui/scripts/check_ui.py <path...> [--min LOW\|MEDIUM\|HIGH]` | .html .htm .css .scss .jsx .tsx .vue .svelte | numbered findings with priority and rule id: fake stats and claims, filler data, dead links and controls, missing alt/lang/labels, zoom blocking, contrast, default gradients, glass and glow overuse, motion problems, generic copy |

`check_names.py` supports only Python and C/C++. The PDF steps in the report rules
(LibreOffice conversion, `pdffonts`) are instructions for the agent; no script runs them.

## Fixtures

`tests/fixtures/` holds files that break the rules, plus clean counterparts. Results on
Python 3.15:

| Command | Result |
|---|---|
| `check_names.py tests/fixtures/inventory.py tests/fixtures/shapes.cpp` | 10 violation, 2 risk, 6 skip |
| `check_comments.py tests/fixtures/inventory.py tests/fixtures/shapes.cpp tests/fixtures/comment_slop.ts` | 34 problems |
| `check_docx.py tests/fixtures/bad.docx --text` | 2595 problems (2568 in unused template styles) |
| `check_docx.py tests/fixtures/clean.docx --text` | 0 |
| `check_ui.py tests/fixtures/ui/slop.html tests/fixtures/ui/Dashboard.tsx` | 33 high, 22 medium, 16 low |
| `check_ui.py tests/fixtures/ui/clean.html` | 0 |

The scripts also pass their own checks. `python tests/make_fixtures.py` rebuilds the two .docx
fixtures and needs `python-docx`.

## Sources and license

The rules are distilled rewrites of open-source skills: ponytail, caveman-commit, unslop and
anti-slop for `humanize`; anti-slop, frontend-design, impeccable, Web Interface Guidelines and
review-animations for `humanize-ui`. Details and licenses: `humanize/NOTICE.md`,
`humanize-ui/NOTICE.md`, `humanize-ui/LICENSE-anti-slop`.

This repository has no license file of its own yet.
