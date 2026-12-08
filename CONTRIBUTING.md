# Contributing

Fixes, new controls and better test cases are welcome. Keep changes small and reviewable.

## Adding or changing a control

1. Edit `controls/controls.yaml`. Use the next free ID in the right family (`ARC`, `DATA`, `KEY`, `API`, `TXN`, `HOOK`, `FRD`, `REC`, `MON`).
2. Every control needs `title`, `severity`, `scope`, `rationale`, `implement` and `verify`.
3. `verify` must be something a reviewer can run or click through in their own environment. "Ensure X is configured" is not a verify step.
4. If you cite a PCI DSS requirement, use the v4.0.1 number and put it in `refs`.

## Changing reference code

- Every behaviour change needs a test in `tests/`.
- Standard library only inside `paysec/`. The point is readability.
- Keep each module mapped to the control IDs in its docstring.

## Before opening a PR

```bash
pip install -r requirements.txt
python scripts/validate_catalog.py
python scripts/check_links.py
python -m pytest -q
```

## Scope

This repo is for people who build and run payment systems. Material that explains how to commit payment fraud or attack someone else's payment system will not be merged.

## Style

Short sentences. Concrete steps. No marketing language. Do not use em or en dashes.
