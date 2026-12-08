#!/usr/bin/env python3
"""Check that relative links in Markdown files and file paths named in controls exist."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
PATH_IN_TEXT = re.compile(r"\b((?:paysec|examples|templates|guides|tests)/[\w./-]+\.(?:py|md|yaml|sql|csv))")


def main() -> int:
    errors = []
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (md.parent / target).resolve().exists():
                errors.append(f"{md.relative_to(ROOT)}: broken link {target}")
    data = yaml.safe_load((ROOT / "controls" / "controls.yaml").read_text(encoding="utf-8"))
    for c in data["controls"]:
        for field in ("implement", "verify"):
            for path in PATH_IN_TEXT.findall(str(c.get(field, ""))):
                if not (ROOT / path).exists():
                    errors.append(f"{c['id']}: {field} names missing file {path}")
    print("\n".join(errors) or "OK: links and referenced files exist")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
