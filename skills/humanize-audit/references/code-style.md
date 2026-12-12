# Code style

Precedence: A2, A3, A4 > `style-profile.md` (A1) > general habits of the language.

## A1. style-profile.md

Learn from files the user names, or from the user's commits in `git log`.
Template:

```markdown
# style-profile
- source: <files or commits read>
- indentation: 4 spaces | tabs | ...
- line length: ~<n> chars
- braces: K&R | Allman | ...
- comment density: ~1 comment per <n> lines of code
- comment language: Vietnamese | English | mixed (say which)
- space after comment marker: yes | no
- variable names: snake_case | camelCase | ...; typical length
- error handling: return codes | exceptions | ...; logging or not
- import order: stdlib, third-party, local | ...
- acronyms in function names: Http | HTTP (if seen)
```

## A2. Function names: PascalCase

- Functions and methods only. Variables, constants, classes keep their style.
- `load_user_settings` → `LoadUserSettings`, `getId` → `GetId`, `parse_HTTP_url` → `ParseHttpUrl`
  (when `acronym_style` is not set by the codebase).
- pytest/unittest tests keep the lowercase `test` prefix: `test_load_user_settings` → `testLoadUserSettings`.

### Before renaming

1. Run `scripts/check_names.py <repo> --refs` to get the list and every line mentioning each name.
2. Besides call sites, check: tests, fixtures, config (yaml/json/toml/ini), `__all__`, exports,
   entry points (`pyproject.toml`, `setup.cfg`, `package.json`), string references, docs.
3. Rename with LSP rename (pyright, clangd, gopls, rust-analyzer...) or an AST/token tool
   (rope, libcst). Never blind `sed` or find-and-replace.
4. String references (route names, `getattr`, registries) are never renamed automatically: list them as RISK.

### Never rename, report only

- Names fixed by the language/framework: `__init__` and every dunder, `main`, constructors,
  destructors, operators, method overrides, test runner hooks (`setUp`, `tearDown`, `setup_module`, `pytest_*`...).
- APIs called from outside the repo: published libraries, endpoints, FFI (`extern "C"`, ctypes, JNI),
  exported symbols, functions reached through strings/reflection/`getattr`, functions registered by
  name through a decorator.

### Ask the user first

- Go: a capital first letter means exported; renaming changes visibility.
- Rust: needs `#![allow(non_snake_case)]`.
- A linter flags naming (pep8-naming N802, pylint C0103, clang-tidy readability-identifier-naming,
  eslint camelcase...): disable only that rule, never the whole linter.
- Python functions with a leading `_` (private). `check_names.py` reports them as RISK.

## A3. Comments

- All lowercase: `#Open This` → `#open this`.
- 1 line; at most `comment_max_lines` (3) where truly needed. Say only *why*.
- Forbidden: long block comments, banners (`# =====`), `# Step 1:`, emoji, long docstrings on
  short functions, comments that repeat what the code says (`# loop through items`).
- Deliberate shortcuts: `# shortcut: <limit>, <when to upgrade>`.
- Keep uppercase in: identifiers, paths, URLs, string literals, error codes.
- Never touch: shebang, encoding line, `#include`/`#define`/`#pragma`, tool directives
  (`# noqa`, `# type: ignore`, `// eslint-disable`, `// NOLINT`...), license headers.
- Space after `#`/`//`: follow the codebase (`comment_space_after_marker`).
- `apply_to_docstrings: true`: docstrings are lowercase and short too.

Examples:

```python
# Initialize The Item Attributes        ->  (delete, the code says it)
# Step 1: Parse The JSON Data 🚀         ->  (delete)
# Split The URL At "://", see https://example.com/Docs
                                         ->  # split at "://", see https://example.com/Docs
```

## A4. Minimal code (after ponytail, DietrichGebert/ponytail, MIT)

Decision ladder, stop at the first step that solves it:

1. does it need to exist at all;
2. does the codebase already have it;
3. can the stdlib do it;
4. a built-in platform feature;
5. a dependency already installed;
6. can it be one line;
7. only then write the minimal code that works.

Rules:

- Read the related code and trace the real flow before climbing the ladder. Be lazy in the
  solution, not in the reading.
- No abstractions, scaffolding or config for constants unless asked.
- Prefer deleting to adding, simple to clever, fewer files, the shortest diff.
- No new dependency just to replace a few lines.
- Bug fixes: grep every caller, fix the root once at the shared place.
- Never cut: trust-boundary validation, error handling that prevents data loss, security,
  accessibility, anything the user asked for explicitly.
- Logic with branches, loops, parsers, money or security: leave 1 small test or a self-checking
  assert. Without that check the work is not done.

## A5. AI traces

Fix right away (any mode that writes files):

- obvious comments, banners, emoji, long docstrings;
- comment language mixed against `style-profile.md`.

Only in `/humanize-audit`, only when the behavior lock covers them, and in a separate commit (b).
If not covered, report only:

- try/except wrapped around everything;
- redundant null checks;
- redundant logging;
- wrappers that only call another function;
- generic variable names (`result`, `data`, `temp`).

Scripts cannot detect these; read the code. During an audit, list them in `HUMANIZE_AUDIT.md`
as `file:line`.

## A6. Commit messages

Learn the format from the user's own commits first (A1: add `commit style` to the profile). If the
repo has no convention, use Conventional Commits:

- Subject `<type>(<scope>): <imperative summary>`: `add`, `fix`, `remove`, not `added`/`adds`.
  ≤ 50 chars when possible, 72 max, no trailing period.
- Body only when the *why* is not obvious, or for breaking changes, security fixes, migrations
  and reverts (always give these a body). Wrap at 72, `-` bullets, issue refs at the end.
- Never: "This commit…", "I", "we", "now", "currently", restating the file name, emoji,
  AI mentions anywhere in the message.
- No `Co-Authored-By` or any other AI attribution trailer.

## A7. Reviewing code (audit lens)

Order: correct, safe, holds under the expected load, tested, fast, lean.

- Read the diff or module, then its callers, callees, tests and README. Grep every caller when a
  signature, return value or behavior changes. State the load you assumed (one user or many).
- Lean findings name their kind: **delete** (dead code, unused options), **reuse** (helper already
  at `path`), **stdlib** (the standard library or platform does it), **yagni** (one implementation,
  config nobody sets), **merge** (near-copies that change together), **split** (one function doing
  unrelated jobs; split by job, never by line count).
- Every finding needs a concrete case: "this input leads to this wrong result". No case, no finding.
- A `# shortcut:` comment that names its limit is a decision, not a finding, unless the expected
  load already crosses it.
- Smallest fix that works; prefer fixes that delete code. No taste notes, no "consider".
- Number findings across groups (must fix, should fix, nice to have) so the user can say
  "fix 2 and 5". End with `Lean: -<N> lines possible.` when lean findings exist.

Sources for A6 and A7: caveman-commit (juliusbrussee/caveman, Apache-2.0) and ponytail-review
(DietrichGebert/ponytail, MIT), distilled.

## A8. Anti-slop for code (comments, patches, verification)

Distilled from antislop-code and core rules R-33, R-35 (miqdadbadjuber/anti-slop, MIT). A3 still
decides case and length: lowercase, `comment_max_lines`.

Remove (they add nothing the code does not show):

- **Banners**: repeated `=`/`-`/`*`, ALL CAPS section labels, box-drawn headers.
- **Restating**: `# validate user` above `def ValidateUser`, `count = 0  # count is 0`.
- **Narration**: `# step 1:`, `# first…`, `# next…`, `# finally…`, or one comment per trivial line.
  One comment per logical block at most; none if the block is clear.
- **Empty labels**: `# main logic`, `# core logic`, `# helper function`, `# entry point`,
  `# error handling`, `# note: this is important`.
- **Vague TODOs**: `# todo: improve this`, `# future improvements`, `# add more validation`.
  Keep a TODO only when it names the task and enough context to act on it.
- **Signature echo**: `@param price The price.`, `price: the price`, `@returns Total price.`
- **Decorative emoji**: `# ✅ validation`, `# 🚀 performance`.
- **End markers**: `} // end if`, `# end of function`.
- **Over-explained notes**: a paragraph around a one-line fact (issue numbers, version history,
  "because X, so Y, therefore Z"). Cut to the constraint.
- **Stiff or loud wording**: "this function is responsible for…", `# MAIN LOGIC`. Write a short
  note in a developer's voice.

Never remove a comment that explains business intent, an architectural decision, security,
a performance trade-off, concurrency, a protocol detail, an API contract, a workaround, an edge
case or assumption, or a license notice. Keep it, but cut it to the fact: value is not length.

```python
# stripe retries webhooks for up to 3 days; drop duplicates by event id
```

Code rules from the same source:

- Never add or change a feature through a script that rewrites source or CSS with string
  replacement (R-33). Edit the source where the feature lives. A comment-only pass changes
  comments only: no identifiers, imports, formatting or logic.
- Run or build before calling it done, and check the console or test output (R-35). If it cannot
  run, say so and say what was checked by reading instead.

`scripts/check_comments.py` flags banners, step labels, narration openers, empty labels, vague
TODOs, signature echo, emoji, end markers and comments whose words only repeat the next line's
identifiers. Over-explained and stiff comments still need reading.
