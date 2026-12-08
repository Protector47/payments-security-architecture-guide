#!/usr/bin/env python3
"""Validate controls/controls.yaml: required fields, ID format, uniqueness, allowed values."""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "controls" / "controls.yaml"
REQUIRED = ("id", "title", "severity", "scope", "rationale", "implement", "verify")
SEVERITIES = {"critical", "high", "medium", "low"}
SCOPES = {"card", "wallet", "any"}
FAMILIES = {"ARC", "DATA", "KEY", "API", "TXN", "HOOK", "FRD", "REC", "MON"}
ID_RE = re.compile(r"^([A-Z]+)-(\d{2})$")
WEAK_VERIFY = re.compile(r"^\s*(ensure|make sure|confirm that it is configured)\b", re.I)


def main() -> int:
    data = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))
    errors = []
    seen = set()
    controls = data.get("controls") or []
    for i, c in enumerate(controls):
        where = c.get("id", f"index {i}")
        for f in REQUIRED:
            if not str(c.get(f, "")).strip():
                errors.append(f"{where}: missing {f}")
        m = ID_RE.match(str(c.get("id", "")))
        if not m or m.group(1) not in FAMILIES:
            errors.append(f"{where}: bad id format or unknown family")
        if c.get("id") in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(c.get("id"))
        if c.get("severity") not in SEVERITIES:
            errors.append(f"{where}: severity must be one of {sorted(SEVERITIES)}")
        if c.get("scope") not in SCOPES:
            errors.append(f"{where}: scope must be one of {sorted(SCOPES)}")
        if WEAK_VERIFY.match(str(c.get("verify", ""))):
            errors.append(f"{where}: verify step must say how to check, not 'ensure'")
        for f in REQUIRED:
            if "\u2014" in str(c.get(f, "")) or "\u2013" in str(c.get(f, "")):
                errors.append(f"{where}: {f} contains an em or en dash")
    if errors:
        print("\n".join(errors))
        print(f"FAIL: {len(errors)} problem(s)")
        return 1
    by_sev = {s: sum(1 for c in controls if c["severity"] == s) for s in SEVERITIES}
    print(f"OK: {len(controls)} controls "
          f"(critical {by_sev['critical']}, high {by_sev['high']}, "
          f"medium {by_sev['medium']}, low {by_sev['low']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
