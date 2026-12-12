# humanize skills

Three agent skills that make AI-written work read as written by you.

| Skill | Use it to |
|---|---|
| `/humanize` | write new code or a new .docx/.pdf report in your style from the first line |
| `/humanize-audit` | audit an existing codebase or report, then fix it module by module with behavior checks |
| `/humanize-ui` | build or audit app and web UI without generated-looking defaults |

Code: PascalCase function names, short lowercase comments, minimal code, terse commits.
Reports: A4, Times New Roman, black text only, Vietnamese administrative layout, plain writing.
UI: rules R-01…R-40 distilled from anti-slop, plus craft, forms and motion standards.

## Install

Copy the three folders side by side into a skills directory (`/humanize-audit` reads the
scripts and references of `humanize`):

```bash
cp -r humanize humanize-audit humanize-ui ~/.claude/skills/      # every project
cp -r humanize humanize-audit humanize-ui .claude/skills/        # one project
```

## Checkers

Python 3, stdlib only (C/C++ name checks need `clang` on PATH).

```bash
python humanize/scripts/check_names.py <path...> [--refs]
python humanize/scripts/check_comments.py <path...>
python humanize/scripts/check_docx.py <file.docx...> [--all] [--text]
python humanize-ui/scripts/check_ui.py <path...> [--min LOW|MEDIUM|HIGH]
```

`tests/fixtures/` holds files that break the rules and clean counterparts;
`python tests/make_fixtures.py` rebuilds the .docx fixtures (needs `python-docx`).

## Sources

Distilled from open-source skills; see `humanize/NOTICE.md` and `humanize-ui/NOTICE.md`.
`humanize-ui/LICENSE-anti-slop` carries the anti-slop MIT license.
