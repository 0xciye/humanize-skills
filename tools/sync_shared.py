#!/usr/bin/env python3
"""copy files shared by several skills from their source skill, so every skill installs on its own."""
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "skills"
# source file (in humanize) -> skills that ship a copy at the same relative path
SHARED = {
    "scripts/check_names.py": ["humanize-audit"],
    "scripts/check_comments.py": ["humanize-audit"],
    "scripts/check_docx.py": ["humanize-audit"],
    "references/code-style.md": ["humanize-audit"],
    "references/report-style.md": ["humanize-audit"],
    "NOTICE.md": ["humanize-audit"],
}


def Main():
    check = "--check" in sys.argv
    stale = []
    for rel, targets in SHARED.items():
        src = ROOT / "humanize" / rel
        for skill in targets:
            dst = ROOT / skill / rel
            if dst.exists() and filecmp.cmp(src, dst, shallow=False):
                continue
            stale.append(dst)
            if not check:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dst)
    for f in stale:
        print(("stale: " if check else "updated: ") + str(f.relative_to(ROOT.parent)))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(Main())
