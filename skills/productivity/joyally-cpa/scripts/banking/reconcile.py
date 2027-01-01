"""
Match bank transactions to GL cash detail and build a four-column bank
reconciliation workpaper.

Require a unique mutual best candidate before considering unambiguous splits.
Never resolve a tie by file order.

What this script does NOT do: classify unmatched items. Deposit-in-transit vs.
book error vs. unidentified withdrawal is judgment. Pass your classifications
back in with --classifications to get a complete workpaper.

Usage:
    python3 scripts/cpa.py bank-rec-to-gl --bank bank.csv --book book.csv \
        --opening-bank 42150.22 --closing-bank 38904.71 \
        --opening-book 41980.22 --closing-book 39310.71 \
        --out "Acme - Cash x4471 - 2026-01 Bank Rec.xlsx"

Input CSVs (both sides, same shape):
    date        YYYY-MM-DD                    required
    description free text                     required
    amount      signed: + increases cash, - decreases cash   required
    check_no    optional
    reference   optional
    doc_id      optional, your own row key
    counterparty optional, stable counterparty identifier

--classifications CSV (produced after you review unmatched.csv):
    side, key, classification, expected_resolution, je_required, notes
      side           = bank | book
      key            = the Key value from the unmatched listing
      classification = deposit_in_transit | outstanding_check | book_error |
                       unrecorded_bank_debit | unrecorded_bank_credit |
                       bank_error | unidentified

--prior-outstanding CSV (optional, for aging):
    date, description, amount, check_no

Money is Decimal throughout. Nothing is rounded.
"""

from __future__ import annotations
from banking.timing import RULES, adjusted_balances
from shared.values import dec
from shared.sheets import HDR_FILL, HDR_FONT, hdr28 as hdr, widths

import argparse
import csv
import itertools
import unicodedata
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("openpyxl is required.  pip install openpyxl")

ZERO = Decimal("0.00")
MONEY = '#,##0.00;[Red](#,##0.00)'
DATEF = "yyyy-mm-dd"

SUB_FILL = PatternFill("solid", fgColor="D9E2F3")
OK_FONT = Font(bold=True, color="006100")
BAD_FONT = Font(bold=True, color="9C0006")
BAD_FILL = PatternFill("solid", fgColor="FFC7CE")
WARN_FILL = PatternFill("solid", fgColor="FFEB9C")
TOP = Border(top=Side(style="thin"))
DBL = Border(top=Side(style="thin"), bottom=Side(style="double"))

STOPWORDS = {
    "the", "and", "for", "inc", "llc", "ltd", "co", "corp", "company", "payment",
    "pmt", "ach", "deposit", "withdrawal", "transfer", "debit", "credit", "check",
    "chk", "ref", "no", "id", "to", "from", "of", "on", "trn", "des", "ppd", "ccd",
}

CLASSIFICATIONS = {
    "deposit_in_transit":     ("bank_add",  "Deposits in transit"),
    "outstanding_check":      ("bank_less", "Outstanding checks"),
    "bank_error":             ("bank_adj",  "Bank errors"),
    "unrecorded_bank_credit": ("book_add",  "Unrecorded credits (interest, bank credits)"),
    "unrecorded_bank_debit":  ("book_less", "Unrecorded debits (service charges, NSF, fees)"),
    "book_error":             ("book_adj",  "Book errors"),
    "unidentified":           ("unexplained", "UNIDENTIFIED - not explained"),
}


# ------------------------------------------------------------------ parsing


def pdate(raw) -> date:
    s = str(raw or "").strip()
    if not s:
        raise ValueError("Every transaction needs a date.")
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d-%b-%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Unrecognized date {raw!r}. Prefer ISO YYYY-MM-DD.")


def tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", (text or "").lower())
    result = {w for w in words if len(w) > 2 and w not in STOPWORDS and not w.isdigit()}
    for part in re.findall(r"[一-鿿]+", text or ""):
        part = re.sub("股份有限公司|有限公司|公司|货款|转账|付款|收款", "", part)
        if part:
            result.update(part[i:i+2] for i in range(max(1, len(part)-1)))
    return result


def identity(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", value or "")).casefold()


def party(row, description):
    name = identity(row.get("counterparty"))
    if name:
        return name
    match = re.fullmatch(r"(?:支付|收到|付|收)?([一-鿿]+?公司)(?:货款|转账)?", identity(description))
    return match[1] if match else ""


def load_side(path: Path, side: str) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        names = reader.fieldnames or []
        if len(names) != len(set(names)) or not {"date", "amount"} <= set(names):
            raise ValueError("Missing or duplicate transaction columns")
        raw = list(reader)
    if not raw:
        sys.exit(f"No rows in {path}")
    prefix = "BNK" if side == "bank" else "GL"
    out = []
    for i, r in enumerate(raw, start=1):
        if None in r or None in r.values():
            raise ValueError(f"{side} row {i}: inconsistent column count")
        amt = dec(r.get("amount"))
        if amt is None:
            raise ValueError(f"{side} row {i}: amount is required and must be signed "
                             f"(+ increases cash, - decreases cash).")
        if amt == ZERO:
            raise ValueError(f"{side} row {i}: zero-amount row. Remove it or explain it "
                             f"as an exception; it is not a cash transaction.")
        desc = " ".join((r.get("description") or "").split())
        out.append({
            "side": side,
            "key": f"{prefix}{i:04d}",
            "doc_id": (r.get("doc_id") or "").strip(),
            "date": pdate(r.get("date")),
            "description": desc,
            "check_no": identity(r.get("check_no")),
            "party": party(r, desc),
            "scope": tuple(r.get(k, "").strip() for k in ("entity", "account", "currency")),
            "reference": (r.get("reference") or "").strip(),
            "amount": amt,
            "tokens": tokens(identity(desc) if re.search("[一-鿿]", desc) else desc),
            "matched": False,
            "match_rule": "",
            "match_keys": [],
            "day_var": None,
        })
    return out


# ------------------------------------------------------------------ matching

def _link(a: dict, b: dict, rule: str) -> None:
    a["matched"] = b["matched"] = True
    a["match_rule"] = b["match_rule"] = rule
    a["match_keys"].append(b["key"])
    b["match_keys"].append(a["key"])
    var = (a["date"] - b["date"]).days
    a["day_var"] = -var
    b["day_var"] = var


def match_all(bank: list[dict], book: list[dict], tol: int,
              token_thresh: float, subset_cap: int) -> list[dict]:
    pairs: list[dict] = []

    def open_side(rows):
        return [r for r in rows if not r["matched"]]

    def record(a, b, rule):
        _link(a, b, rule)
        pairs.append({"rule": rule, "bank": a, "book": b})

    if tol < 0 or not 0 <= token_thresh <= 1 or not 0 <= subset_cap <= 20:
        raise ValueError("Invalid tolerance, threshold or subset cap (0..20)")

    def compatible(a, b):
        return a["scope"] == b["scope"] and all(
            not a[k] or not b[k] or a[k] == b[k]
            for k in ("party", "check_no", "reference"))

    # Rank each side independently. Never break a tie by input order.
    best = {}
    def offer(row, other, score, rule):
        key = row["key"]
        if key not in best or score > best[key][0]:
            best[key] = (score, other, rule)
        elif score == best[key][0]:
            best[key] = (score, None, "ambiguous")

    index = defaultdict(list)
    for b in book:
        index[b["scope"], b["amount"]].append(b)
    for a in bank:
        for b in index[a["scope"], a["amount"]]:
            days = abs((a["date"] - b["date"]).days)
            if days > tol:
                continue
            a["review"] = b["review"] = "同额候选冲突或不唯一，核对对手方与交易编号"
            if not compatible(a, b):
                continue
            proof = [k for k in ("check_no", "reference", "party") if a[k] and b[k]]
            exact = bool(a["description"]) and identity(a["description"]) == identity(b["description"])
            overlap = len(a["tokens"] & b["tokens"]) / max(1, len(a["tokens"] | b["tokens"]))
            if not proof and not exact and (not overlap or overlap < token_thresh):
                continue
            similarity = overlap if overlap >= token_thresh else 0
            score = ("check_no" in proof, "reference" in proof, "party" in proof,
                     exact, similarity, -days)
            rule = "amount + " + " + ".join(proof + [
                "description" if exact else f"overlap {similarity:.0%}", f"{days}d"])
            offer(a, b, score, rule)
            offer(b, a, score, rule)
    for a in bank:
        if a["key"] in best:
            _, b, rule = best[a["key"]]
            if b and best[b["key"]][1] is a:
                record(a, b, rule)

    # Consider both split directions together. A row used by two possible
    # groups cannot safely settle either. Never truncate and claim uniqueness.
    groups = []
    used = defaultdict(int)
    blocked = set()
    def splits(parents, children):
        for a in parents:
            if "review" in a:
                continue
            pool = [b for b in children if "review" not in b and compatible(a, b)
                    and (a["amount"] > ZERO) == (b["amount"] > ZERO)
                    and abs(b["amount"]) < abs(a["amount"])
                    and abs((a["date"] - b["date"]).days) <= tol]
            if len(pool) > subset_cap:
                blocked.update(b["key"] for b in [a] + pool)
                continue
            for size in range(2, min(len(pool), 6) + 1):
                for combo in itertools.combinations(pool, size):
                    if sum(b["amount"] for b in combo) == a["amount"]:
                        groups.append((a, combo))
                        for row in (a,) + combo:
                            used[row["key"]] += 1

    left, right = open_side(bank), open_side(book)
    splits(left, right)
    splits(right, left)
    for a, combo in groups:
        if all(used[r["key"]] == 1 and r["key"] not in blocked for r in (a,) + combo):
            for b in combo:
                if a["side"] == "bank":
                    record(a, b, f"5 many-to-one ({len(combo)} GL items batched)")
                else:
                    record(b, a, f"6 one-to-many ({len(combo)} bank items)")
    for row in left + right:
        if not row["matched"] and (row["key"] in blocked or row["key"] in used):
            row["review"] = "拆分组合冲突或超出候选上限"

    return pairs


# ------------------------------------------------------------------ workpaper

def load_classifications(path: Path | None) -> dict[str, dict]:
    if not path or not path.exists():
        return {}
    out = {}
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            k = (r.get("key") or "").strip()
            if not k:
                continue
            cl = (r.get("classification") or "").strip().lower()
            if cl and cl not in CLASSIFICATIONS:
                raise ValueError(
                    f"Unknown classification {cl!r} for {k}. Valid values: "
                    + ", ".join(CLASSIFICATIONS)
                )
            if k in out:
                raise ValueError(f"Duplicate classification key: {k}")
            out[k] = {
                "classification": cl,
                "expected_resolution": (r.get("expected_resolution") or "").strip(),
                "je_required": (r.get("je_required") or "").strip(),
                "notes": (r.get("notes") or "").strip(),
            }
    return out


def build_rec(unmatched: list[dict], cls: dict, closing_bank: Decimal,
              closing_book: Decimal) -> dict:
    buckets = defaultdict(lambda: {"total": ZERO, "items": []})
    unclassified = []
    for r in unmatched:
        c = cls.get(r["key"], {}).get("classification", "")
        if not c:
            unclassified.append(r)
            continue
        if c in RULES:
            rule = RULES[c]
            if rule.source != r["side"] or rule.sign * r["amount"] <= 0:
                raise ValueError(f"{r['key']} has the wrong side or sign for {c}")
        buckets[c]["total"] += r["amount"]
        buckets[c]["items"].append(r)

    def tot(name):
        return buckets[name]["total"] if name in buckets else ZERO

    dit = tot("deposit_in_transit")
    osc = tot("outstanding_check")           # negative amounts
    bnk_err = tot("bank_error")
    unrec_cr = tot("unrecorded_bank_credit")
    unrec_dr = tot("unrecorded_bank_debit")  # negative amounts
    bk_err = tot("book_error")
    unident = tot("unidentified")
    unclass_total = sum((r["amount"] for r in unclassified), ZERO)

    timing = {rule.label: abs(tot(code)) for code, rule in RULES.items()}
    adj_book, adj_bank = adjusted_balances(closing_book + bk_err, closing_bank + bnk_err, timing)
    diff = adj_bank - adj_book

    return {
        "buckets": buckets, "unclassified": unclassified,
        "dit": dit, "osc": osc, "bnk_err": bnk_err,
        "unrec_cr": unrec_cr, "unrec_dr": unrec_dr, "bk_err": bk_err,
        "unidentified": unident, "unclassified_total": unclass_total,
        "adj_bank": adj_bank, "adj_book": adj_book, "difference": diff,
        "reconciled": diff == ZERO and not buckets["unidentified"]["items"] and not unclassified,
    }


def sheet_reconciliation(wb, rec, meta, closing_bank, closing_book):
    ws = wb.active
    ws.title = "Reconciliation"
    widths(ws, {1: 4, 2: 52, 3: 16, 4: 16, 5: 40})
    r = 1

    def line(label, val=None, *, bold=False, indent=0, border=None, note=""):
        nonlocal r
        c = ws.cell(row=r, column=2, value=("    " * indent) + label)
        c.font = Font(bold=bold)
        if val is not None:
            m = ws.cell(row=r, column=4 if bold else 3, value=float(val))
            m.number_format = MONEY
            m.font = Font(bold=bold)
            if border:
                m.border = border
        if note:
            ws.cell(row=r, column=5, value=note).font = Font(italic=True, size=9)
        r += 1

    ws.cell(row=r, column=2, value="BANK RECONCILIATION").font = Font(bold=True, size=14)
    r += 1
    for k, v in meta.items():
        ws.cell(row=r, column=2, value=k).font = Font(bold=True)
        ws.cell(row=r, column=3, value=v)
        r += 1
    r += 1

    v = ws.cell(row=r, column=2,
                value="RECONCILED - adjusted bank equals adjusted book"
                if rec["reconciled"] else
                "NOT RECONCILED - review differences and memo exceptions")
    v.font = OK_FONT if rec["reconciled"] else BAD_FONT
    if not rec["reconciled"]:
        v.fill = BAD_FILL
    r += 2

    # --- bank column
    c = ws.cell(row=r, column=2, value="BANK SIDE")
    c.font, c.fill = Font(bold=True, size=12), SUB_FILL
    r += 1
    line("Balance per bank statement", closing_bank)
    line("Add: Deposits in transit", rec["dit"], indent=1,
         note="receipts recorded before period end, cleared after")
    line("Less: Outstanding checks", rec["osc"], indent=1,
         note="issued and recorded, not yet presented")
    line("Add/(less): Bank errors", rec["bnk_err"], indent=1,
         note="notify the bank - agreements carry notification deadlines" if rec["bnk_err"] else "")
    line("ADJUSTED BANK BALANCE", rec["adj_bank"], bold=True, border=TOP)
    r += 1

    # --- book column
    c = ws.cell(row=r, column=2, value="BOOK SIDE")
    c.font, c.fill = Font(bold=True, size=12), SUB_FILL
    r += 1
    line("Balance per general ledger", closing_book)
    line("Add: Unrecorded credits (interest, bank credits)", rec["unrec_cr"], indent=1,
         note="requires a journal entry - see Proposed Journal Entries")
    line("Less: Unrecorded debits (service charges, NSF, fees)", rec["unrec_dr"], indent=1,
         note="requires a journal entry - see Proposed Journal Entries")
    line("Add/(less): Book errors", rec["bk_err"], indent=1,
         note="requires a correcting journal entry")
    line("ADJUSTED BOOK BALANCE", rec["adj_book"], bold=True, border=TOP)
    r += 1

    line("UNEXPLAINED DIFFERENCE", rec["difference"], bold=True, border=DBL)
    dc = ws.cell(row=r - 1, column=4)
    dc.font = OK_FONT if rec["difference"] == ZERO else BAD_FONT
    if rec["difference"] != ZERO:
        dc.fill = BAD_FILL
    r += 1

    if rec["buckets"]["unidentified"]["items"]:
        c = ws.cell(row=r, column=2,
                    value=f"UNIDENTIFIED ITEMS INCLUDED ABOVE: "
                          f"{rec['unidentified']:,.2f} - ESCALATE. An unidentified "
                          f"withdrawal is escalated regardless of amount.")
        c.font, c.fill = BAD_FONT, BAD_FILL
        r += 1
    if rec["unclassified"]:
        c = ws.cell(row=r, column=2,
                    value=f"{len(rec['unclassified'])} unmatched item(s) not yet "
                          f"classified ({rec['unclassified_total']:,.2f}). The "
                          f"reconciliation is incomplete until each is classified. "
                          f"Do not plug.")
        c.font, c.fill = BAD_FONT, WARN_FILL
        r += 1
    r += 2

    ws.cell(row=r, column=2, value="Prepared by / date:").font = Font(bold=True)
    ws.cell(row=r, column=3, value="__________________  ____________")
    r += 1
    ws.cell(row=r, column=2, value="Reviewed by / date:").font = Font(bold=True)
    ws.cell(row=r, column=3, value="__________________  ____________")


def sheet_items(wb, unmatched, cls, asof: date):
    ws = wb.create_sheet("Reconciling Items")
    heads = ["Key", "Side", "Date", "Age (d)", "Description", "Check No",
             "Amount", "Classification", "Expected resolution", "JE req'd", "Notes"]
    ws.append(heads)
    hdr(ws, len(heads))
    for r in sorted(unmatched, key=lambda x: (x["side"], x["date"])):
        info = cls.get(r["key"], {})
        c = info.get("classification", "")
        ws.append([
            r["key"], r["side"], r["date"], (asof - r["date"]).days,
            r["description"], r["check_no"], float(r["amount"]),
            c or "*** UNCLASSIFIED ***",
            info.get("expected_resolution", ""), info.get("je_required", ""),
            info.get("notes", ""),
        ])
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        row[2].number_format = DATEF
        row[6].number_format = MONEY
        if row[7].value in ("*** UNCLASSIFIED ***", "unidentified"):
            row[7].font, row[7].fill = BAD_FONT, BAD_FILL
        if isinstance(row[3].value, int) and row[3].value > 180:
            row[3].fill = WARN_FILL
    if ws.max_row == 1:
        ws.cell(row=2, column=5, value="None - every transaction matched.")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:K{max(ws.max_row, 2)}"
    widths(ws, {1: 8, 2: 7, 3: 12, 4: 9, 5: 50, 6: 10, 7: 14, 8: 24, 9: 22, 10: 10, 11: 40})


def sheet_jes(wb, unmatched, cls):
    ws = wb.create_sheet("Proposed Journal Entries")
    heads = ["#", "Date", "Account (fill in)", "Debit", "Credit",
             "Memo", "Source key", "Basis"]
    ws.append(heads)
    hdr(ws, len(heads))

    je_kinds = {"unrecorded_bank_debit", "unrecorded_bank_credit", "book_error", "bank_error"}
    n = 0
    for r in sorted(unmatched, key=lambda x: x["date"]):
        c = cls.get(r["key"], {}).get("classification", "")
        if c not in je_kinds:
            continue
        n += 1
        amt, memo = r["amount"], r["description"][:70]
        basis = {
            "unrecorded_bank_debit": "Bank charge/debit not on the books",
            "unrecorded_bank_credit": "Bank credit/interest not on the books",
            "book_error": "Correcting entry - GL posted incorrectly",
            "bank_error": "Bank error - notify bank; book only if agreed",
        }[c]
        if amt < ZERO:
            ws.append([n, r["date"], "<expense / clearing account>", float(-amt), None,
                       memo, r["key"], basis])
            ws.append(["", "", "  Cash", None, float(-amt), "", "", ""])
        else:
            ws.append([n, r["date"], "Cash", float(amt), None, memo, r["key"], basis])
            ws.append(["", "", "  <income / clearing account>", None, float(amt), "", "", ""])

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        row[1].number_format = DATEF
        row[3].number_format = MONEY
        row[4].number_format = MONEY
    if n == 0:
        ws.cell(row=2, column=3,
                value="No journal entries required - no unrecorded bank items or "
                      "book errors identified.")
    else:
        r = ws.max_row + 2
        ws.cell(row=r, column=3, value="TOTALS (must be equal)").font = Font(bold=True)
        for col, letter in ((4, "D"), (5, "E")):
            c = ws.cell(row=r, column=col,
                        value=f"=SUM({letter}2:{letter}{ws.max_row - 1})")
            c.number_format, c.font = MONEY, Font(bold=True)
            c.border = TOP
    widths(ws, {1: 5, 2: 12, 3: 36, 4: 14, 5: 14, 6: 50, 7: 10, 8: 40})


def sheet_matched(wb, pairs):
    ws = wb.create_sheet("Matched Detail")
    heads = ["Rule", "Bank key", "Bank date", "Bank description", "Bank amount",
             "Book key", "Book date", "Book description", "Book amount", "Day var",
             "Bank party", "Book party", "Bank doc", "Book doc", "Bank reference", "Book reference"]
    ws.append(heads)
    hdr(ws, len(heads))
    for p in sorted(pairs, key=lambda x: x["rule"]):
        bn, bk = p["bank"], p["book"]
        ws.append([p["rule"], bn["key"], bn["date"], bn["description"], float(bn["amount"]),
                   bk["key"], bk["date"], bk["description"], float(bk["amount"]),
                   (bn["date"] - bk["date"]).days, bn["party"], bk["party"],
                   bn["doc_id"], bk["doc_id"], bn["reference"], bk["reference"]])
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        row[2].number_format = DATEF
        row[6].number_format = DATEF
        row[4].number_format = MONEY
        row[8].number_format = MONEY
        if isinstance(row[9].value, int) and abs(row[9].value) > 5:
            row[9].fill = WARN_FILL
    if ws.max_row == 1:
        ws.cell(row=2, column=1, value="No matches.")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:P{max(ws.max_row, 2)}"
    widths(ws, {i: 20 for i in range(11, 17)})
    widths(ws, {1: 30, 2: 9, 3: 12, 4: 42, 5: 14, 6: 9, 7: 12, 8: 42, 9: 14, 10: 9})


def sheet_aging(wb, unmatched, cls, prior: list[dict], asof: date):
    ws = wb.create_sheet("Aging")
    heads = ["Key", "Date", "Age (days)", "Bucket", "Description", "Check No",
             "Amount", "Classification", "Flag"]
    ws.append(heads)
    hdr(ws, len(heads))

    def bucket(d):
        for lim, name in ((30, "0-30"), (60, "31-60"), (90, "61-90"), (180, "91-180")):
            if d <= lim:
                return name
        return "180+"

    aged = [(r, cls.get(r["key"], {}).get("classification", "")) for r in unmatched]
    aged = [(r, c) for r, c in aged if c in ("outstanding_check", "deposit_in_transit")]
    for r in prior:
        aged.append((r, "outstanding_check (prior period)"))

    for r, c in sorted(aged, key=lambda x: (asof - x[0]["date"]).days, reverse=True):
        age = (asof - r["date"]).days
        flags = []
        if c.startswith("outstanding_check"):
            if age > 180:
                flags.append("STALE (>6 months) - consider void/reissue")
                flags.append("unclaimed-property candidate - confirm state rules")
            elif age > 90:
                flags.append("investigate - delivered? lost?")
        if c == "deposit_in_transit" and age > 10:
            flags.append("DIT outstanding >10 days - not timing; investigate")
        ws.append([r.get("key", ""), r["date"], age, bucket(age), r["description"],
                   r.get("check_no", ""), float(r["amount"]), c, "; ".join(flags)])

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        row[1].number_format = DATEF
        row[6].number_format = MONEY
        if row[8].value:
            row[8].fill = WARN_FILL
    if ws.max_row == 1:
        ws.cell(row=2, column=5,
                value="No outstanding checks or deposits in transit to age.")
    ws.freeze_panes = "A2"
    widths(ws, {1: 8, 2: 12, 3: 11, 4: 10, 5: 44, 6: 10, 7: 14, 8: 30, 9: 56})


def sheet_memo(wb, rec, unmatched, cls, pairs, meta, flags: list[str]):
    ws = wb.create_sheet("Exceptions & Memo")
    widths(ws, {1: 4, 2: 100})
    r = 1

    def para(text, bold=False, size=11):
        nonlocal r
        c = ws.cell(row=r, column=2, value=text)
        c.font = Font(bold=bold, size=size)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        r += 1

    para("RECONCILIATION MEMO", bold=True, size=14)
    r += 1
    para(f"Account: {meta.get('Account', '')}    Period: {meta.get('Period', '')}", bold=True)
    para(f"Transactions matched: {len(pairs)}   Reconciling items: {len(unmatched)}")
    para("Status: " + ("RECONCILED" if rec["reconciled"]
                       else "NOT RECONCILED - see below"), bold=True)
    r += 1

    if flags:
        para("EXCEPTIONS AND ESCALATIONS", bold=True, size=12)
        for f in flags:
            para("- " + f)
        r += 1

    para("CONTROL OBSERVATIONS TO CONSIDER", bold=True, size=12)
    for line in [
        "Checks clearing out of sequence, or gaps in the check sequence",
        "Round-dollar disbursements to unfamiliar payees",
        "Inter-company transfers appearing on only one side (kiting pattern)",
        "Bank debits with no corresponding AP record - payments outside the AP process",
        "The reconciliation preparer also holding disbursement authority",
        "Reconciliations prepared >30 days after period end, or unsigned by a reviewer",
    ]:
        para("- " + line)
    r += 1
    para("Frame these to management as control observations, not audit conclusions.",
         bold=False)
    r += 1
    para("Reminder: never plug. A reconciling item with a vague label (Timing, Bank "
         "adj, Misc) that does not resolve in the following period is an open finding, "
         "not an accepted balance.", bold=True)


# ------------------------------------------------------------------ main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bank", required=True)
    ap.add_argument("--book", required=True)
    ap.add_argument("--closing-bank", required=True)
    ap.add_argument("--closing-book", required=True)
    ap.add_argument("--opening-bank")
    ap.add_argument("--opening-book")
    ap.add_argument("--classifications")
    ap.add_argument("--prior-outstanding")
    ap.add_argument("--as-of", help="period end YYYY-MM-DD, for aging (default: latest txn)")
    ap.add_argument("--date-tolerance", type=int, default=5)
    ap.add_argument("--token-threshold", type=float, default=0.6)
    ap.add_argument("--subset-cap", type=int, default=14,
                    help="max candidates considered in many-to-one matching")
    ap.add_argument("--account-label", default="")
    ap.add_argument("--period", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--unmatched-out", default="unmatched.csv")
    args = ap.parse_args(argv)

    bank = load_side(Path(args.bank), "bank")
    book = load_side(Path(args.book), "book")
    if len({r["scope"] for r in bank + book}) != 1:
        raise ValueError("对账单限同一主体、账户、币种，跨户请用 cash-analysis batch")
    closing_bank, closing_book = dec(args.closing_bank), dec(args.closing_book)

    # integrity: does each side's activity roll to its stated closing balance?
    flags: list[str] = []
    for label, rows, opening, closing in (
        ("Bank", bank, dec(args.opening_bank), closing_bank),
        ("Book", book, dec(args.opening_book), closing_book),
    ):
        if opening is None:
            continue
        computed = opening + sum((r["amount"] for r in rows), ZERO)
        if computed != closing:
            flags.append(
                f"{label} side does not roll forward: opening {opening:,.2f} + activity "
                f"= {computed:,.2f}, but stated closing is {closing:,.2f} "
                f"(difference {computed - closing:,.2f}). The {label.lower()} data is "
                f"incomplete. Fix this before relying on the reconciliation."
            )

    pairs = match_all(bank, book, args.date_tolerance,
                      args.token_threshold, args.subset_cap)
    unmatched = [r for r in bank + book if not r["matched"]]

    asof = pdate(args.as_of) if args.as_of else max(r["date"] for r in bank + book)

    prior = []
    if args.prior_outstanding and Path(args.prior_outstanding).exists():
        with Path(args.prior_outstanding).open(newline="", encoding="utf-8-sig") as fh:
            for i, r in enumerate(csv.DictReader(fh), start=1):
                prior.append({
                    "key": f"P{i:04d}", "date": pdate(r.get("date")),
                    "description": " ".join((r.get("description") or "").split()),
                    "check_no": (r.get("check_no") or "").strip(),
                    "amount": dec(r.get("amount")) or ZERO,
                })

    cls = load_classifications(Path(args.classifications) if args.classifications else None)

    # A classification key that matches nothing is almost always a typo, and it
    # would otherwise silently leave a real item unclassified.
    live_keys = {r["key"] for r in unmatched}
    orphans = sorted(set(cls) - live_keys)
    if orphans:
        flags.append(
            "Classification keys that match no unmatched item (typo, or the item "
            "matched on a later run): " + ", ".join(orphans) +
            ". Valid keys are BNKnnnn (bank side) and GLnnnn (book side)."
        )

    rec = build_rec(unmatched, cls, closing_bank, closing_book)
    if flags:  # Opening balance mismatch or classification keys outside this batch.
        rec["reconciled"] = False

    # write unmatched worklist so the preparer can classify
    if unmatched:
        with Path(args.unmatched_out).open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["side", "key", "date", "description", "check_no", "amount",
                        "classification", "expected_resolution", "je_required", "notes"])
            for r in sorted(unmatched, key=lambda x: (x["side"], x["date"])):
                info = cls.get(r["key"], {})
                amount = r["amount"]
                amount_text = format(amount, ".2f" if amount.as_tuple().exponent >= -2 else "f")
                w.writerow([r["side"], r["key"], r["date"].isoformat(), r["description"],
                            r["check_no"], amount_text,
                            info.get("classification", ""),
                            info.get("expected_resolution", ""),
                            info.get("je_required", ""), info.get("notes") or r.get("review", "")])

    if rec["buckets"]["unidentified"]["items"]:
        flags.append(
            f"Unidentified items totalling {rec['unidentified']:,.2f}. An unidentified "
            f"withdrawal is escalated regardless of amount - absence of an explanation "
            f"is the test, not materiality."
        )
    for r in unmatched:
        c = cls.get(r["key"], {}).get("classification", "")
        age = (asof - r["date"]).days
        if c == "outstanding_check" and age > 180:
            flags.append(f"{r['key']} check {r['check_no'] or '(no #)'} outstanding "
                         f"{age} days ({r['amount']:,.2f}) - stale; consider "
                         f"void/reissue and assess unclaimed-property reporting.")
        if c == "deposit_in_transit" and age > 10:
            flags.append(f"{r['key']} deposit in transit {age} days "
                         f"({r['amount']:,.2f}) - a DIT that has not cleared is not "
                         f"timing. Investigate.")

    meta = {
        "Account": args.account_label or "(not supplied)",
        "Period": args.period or "(not supplied)",
        "As-of date for aging": asof.isoformat(),
        "Bank transactions": len(bank),
        "GL transactions": len(book),
        "Matched pairs": len(pairs),
        "Date tolerance (days)": args.date_tolerance,
        "Prepared": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    wb = Workbook()
    sheet_reconciliation(wb, rec, meta, closing_bank, closing_book)
    sheet_items(wb, unmatched, cls, asof)
    sheet_jes(wb, unmatched, cls)
    sheet_matched(wb, pairs)
    sheet_aging(wb, unmatched, cls, prior, asof)
    sheet_memo(wb, rec, unmatched, cls, pairs, meta, flags)
    wb.active = 0

    out = Path(args.out)
    if not rec["reconciled"]:
        out = out.with_name(out.stem + " [NOT RECONCILED]" + out.suffix)
    out.parent.mkdir(parents=True, exist_ok=True)
    for sheet in wb:
        for row in sheet:
            for cell in row:
                if cell.data_type == "f" and not (
                        sheet.title == "Proposed Journal Entries" and cell.column in (4, 5)):
                    cell.data_type = "s"
    wb.save(str(out))

    # ---- console
    print("=" * 70)
    print("BANK RECONCILIATION")
    print("=" * 70)
    print(f"Bank txns {len(bank)}   GL txns {len(book)}   matched pairs {len(pairs)}")
    print(f"Unmatched (reconciling items): {len(unmatched)}")
    print()
    print(f"  Balance per bank                {closing_bank:>14,.2f}")
    print(f"  Add: deposits in transit        {rec['dit']:>14,.2f}")
    print(f"  Less: outstanding checks        {rec['osc']:>14,.2f}")
    print(f"  Add/(less): bank errors         {rec['bnk_err']:>14,.2f}")
    print(f"  = ADJUSTED BANK                 {rec['adj_bank']:>14,.2f}")
    print()
    print(f"  Balance per GL                  {closing_book:>14,.2f}")
    print(f"  Add: unrecorded credits         {rec['unrec_cr']:>14,.2f}")
    print(f"  Less: unrecorded debits         {rec['unrec_dr']:>14,.2f}")
    print(f"  Add/(less): book errors         {rec['bk_err']:>14,.2f}")
    print(f"  = ADJUSTED BOOK                 {rec['adj_book']:>14,.2f}")
    print()
    print(f"  UNEXPLAINED DIFFERENCE          {rec['difference']:>14,.2f}   "
          f"{'OK' if rec['difference'] == ZERO else '*** MUST BE ZERO ***'}")
    if rec["unclassified"]:
        print(f"\n{len(rec['unclassified'])} unmatched item(s) are NOT YET CLASSIFIED.")
        print(f"Classify them in {args.unmatched_out}, then re-run with")
        print(f"  --classifications {args.unmatched_out}")
        print("The reconciliation is incomplete until then. Do not plug.")
    if flags:
        print("\nEXCEPTIONS / ESCALATIONS:")
        for f in flags:
            print(f"  ! {f}")
    print(f"\nWorkpaper: {out}")
    if unmatched:
        print(f"Unmatched worklist: {args.unmatched_out}")
    return 0 if rec["reconciled"] else 1
