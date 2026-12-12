# humanize skills

Three agent skills that make AI-written code, reports and UI read as written by you. They follow
the open [Agent Skills](https://agentskills.io) format (`skills/<name>/SKILL.md`), so they work in
Claude Code, Codex, Antigravity, OpenCode, Cursor, Gemini CLI, GitHub Copilot, Windsurf and the
other agents supported by the [`skills` CLI](https://github.com/vercel-labs/skills).

| Skill | Invoke | Does |
|---|---|---|
| `humanize` | `/humanize [what to write]` | writes new code or a new .docx/.pdf report in your style from the first line |
| `humanize-audit` | `/humanize-audit [path] [audit-only]` | audits an existing codebase or report, stops for your approval, then fixes it module by module with behavior checks |
| `humanize-ui` | `/humanize-ui [audit] [what or path]` | builds or audits app and web UI without generated-looking defaults |

In agents without skill slash commands, name the skill ("use the humanize-audit skill on src/"),
or just ask; the agent loads a skill when the request matches its description.

## Install

### One command

Needs Node.js 22.20 or later. From your project (add `-g` to install for every project):

```bash
npx skills add 0xciye/humanize-skills
```

The CLI detects your agents and asks which skills and agents to install. Non-interactive, all
three skills to the agents you name:

```bash
npx skills add 0xciye/humanize-skills --skill '*' -a claude-code -a codex -a antigravity -a opencode -g -y
```

One skill only: `--skill humanize-ui`. Agent ids for `-a` are listed in the
[CLI's agent table](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

Tested on Windows with Node.js 26 and `skills` CLI: `--list` finds all three skills, and the
command above installs them into `.agents/skills/` (shared by Codex, OpenCode, Antigravity,
Gemini CLI, GitHub Copilot) with symlinks in `.claude/skills/` for Claude Code. The installed
scripts give the results in [Fixture results](#fixture-results). On Windows, git may check
the files out with CRLF line endings; the skills and scripts work either way.

### Let your agent install it

Paste this into your coding agent:

```text
Install the humanize skills for yourself from https://github.com/0xciye/humanize-skills.
If Node.js 22.20+ is available, run:
  npx skills add 0xciye/humanize-skills --skill '*' -a <your agent id> -g -y
Otherwise clone the repo and copy every folder under skills/ into your global skills directory.
Then list the skills you can now use.
```

### Manual

```bash
git clone https://github.com/0xciye/humanize-skills
cp -r humanize-skills/skills/* <skills directory>/
```

| Agent | Global directory | Project directory |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.agents/skills/` |
| Windsurf | `~/.codeium/windsurf/skills/` | `.windsurf/skills/` |

Paths from the `skills` CLI documentation; check your agent's docs if it is not listed.

Each skill is self-contained, so any one of them can be installed alone.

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

## Checkers

Bundled in each skill's `scripts/` folder. Python 3, standard library only (`python3`, or
`python` on Windows). Exit code 0 when clean, 1 on findings, 2 on usage errors. Every finding
is a candidate to confirm by reading.

| Script | Reads | Flags |
|---|---|---|
| `check_names.py <path...> [--refs]` | Python (`ast`), C/C++ (clang JSON AST, needs `clang` on PATH) | functions and methods not in PascalCase, split into VIOLATION, RISK (strings, exports, overrides, private) and SKIP (dunder, `main`, test hooks, FFI) |
| `check_comments.py <path...>` | Python, and `//` `/* */` comments in C-style languages | uppercase, length, banners, step labels, narration, empty labels, vague TODOs, end markers, signature echo, comments that repeat the next line, emoji, spacing after the marker |
| `check_docx.py <file.docx...> [--all] [--text]` | .docx | text color, highlight, shading, borders, fonts (theme included), A4 size and margins; `--text` adds em dash, straight quotes, Title Case headings, markdown marks and AI phrases |
| `check_ui.py <path...> [--min LOW\|MEDIUM\|HIGH]` (humanize-ui) | .html .htm .css .scss .jsx .tsx .vue .svelte | numbered findings with priority and rule id: fake stats and claims, filler data, dead links and controls, missing alt/lang/labels, zoom blocking, contrast, default gradients, glass and glow overuse, motion problems, generic copy |

`check_names.py` supports only Python and C/C++. The PDF steps in the report rules
(LibreOffice conversion, `pdffonts`) are instructions for the agent; no script runs them.

## Repository layout

```text
skills/
  humanize/          SKILL.md, references/, scripts/, NOTICE.md
  humanize-audit/    SKILL.md, references/, scripts/ (shared files copied from humanize)
  humanize-ui/       SKILL.md, references/, scripts/, NOTICE.md, LICENSE-anti-slop
tests/
  fixtures/          files that break the rules, plus clean counterparts
  make_fixtures.py   rebuilds the .docx fixtures (needs python-docx)
tools/
  sync_shared.py     copies shared files from humanize into humanize-audit; --check fails on drift
```

Edit shared files in `skills/humanize/`, then run `python3 tools/sync_shared.py`.

## Fixture results

On Python 3.15, from the repository root:

| Command | Result |
|---|---|
| `skills/humanize/scripts/check_names.py tests/fixtures/inventory.py tests/fixtures/shapes.cpp` | 10 violation, 2 risk, 6 skip |
| `skills/humanize/scripts/check_comments.py tests/fixtures/inventory.py tests/fixtures/shapes.cpp tests/fixtures/comment_slop.ts` | 34 problems |
| `skills/humanize/scripts/check_docx.py tests/fixtures/bad.docx --text` | 2595 problems (2568 in unused template styles) |
| `skills/humanize/scripts/check_docx.py tests/fixtures/clean.docx --text` | 0 |
| `skills/humanize-ui/scripts/check_ui.py tests/fixtures/ui/slop.html tests/fixtures/ui/Dashboard.tsx` | 33 high, 22 medium, 16 low |
| `skills/humanize-ui/scripts/check_ui.py tests/fixtures/ui/clean.html` | 0 |

The scripts also pass their own checks.

## Sources and license

The rules are distilled rewrites of open-source skills: ponytail, caveman-commit, unslop and
anti-slop for `humanize` and `humanize-audit`; anti-slop, frontend-design, impeccable, Web
Interface Guidelines and review-animations for `humanize-ui`. Details and licenses are in each
skill's `NOTICE.md` and in `skills/humanize-ui/LICENSE-anti-slop`.

This repository has no license file of its own yet.
