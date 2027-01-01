"""Shared values for Joyally CPA workflows."""

import csv
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path


def clean(s) -> str:
    return " ".join(str(s or "").split())


def dec(raw, *, trailing_minus=True, allow_percent=False):
    if raw is None:
        return None
    s = str(raw).strip()
    if s in ("", "-", "--", "n/a", "N/A", "None"):
        return None
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()").replace(",", "").replace("$", "").strip()
    if allow_percent:
        s = s.replace("%", "").strip()
    if trailing_minus and s.endswith("-"):
        neg, s = True, s[:-1]
    try:
        v = Decimal(s)
    except InvalidOperation:
        raise ValueError(f"Unparseable amount: {raw!r}")
    if not v.is_finite():
        raise ValueError(f"Non-finite amount: {raw!r}")
    return -v if neg else v


def pdate(raw):
    s = clean(raw)
    if not s:
        return None
    for f in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d-%b-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s.split(" ")[0], f).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date {raw!r}. Prefer ISO YYYY-MM-DD.")


def rows_of(path: Path, label: str):
    with path.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        sys.exit(f"No rows in {label} ({path})")
    return rows


def truthy(s) -> bool:
    return clean(s).lower() in ("yes", "y", "true", "1", "x")


def key(s) -> str:
    return "".join(ch for ch in str(s or "").lower() if ch.isalnum())


def basic_amount(raw):
    return dec(raw, trailing_minus=False)


def load_csv(path: Path, cols: list[str]) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for i, r in enumerate(rows, start=1):
        x = {k: clean(r.get(k)) for k in cols}
        x["row"] = i
        out.append(x)
    return out


def percent_amount(raw):
    return dec(raw, trailing_minus=False, allow_percent=True)
