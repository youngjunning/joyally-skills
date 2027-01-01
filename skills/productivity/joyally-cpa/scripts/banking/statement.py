"""Parse a single-account statement in posting order. Fail closed on unknown layouts."""
import argparse
import csv
import re
import shutil
import unicodedata
from datetime import datetime
from pathlib import Path

import pdfplumber
from banking.analysis import number
from shared.pdf import ocr_pdf

FIELDS = {
    "date": "交易日期 记账日期 入账日期 交易时间 日期 date",
    "description": "摘要 用途 交易摘要 业务摘要 交易说明 description",
    "counterparty": "对方户名 对手方 对方账户名称 对方名称 交易对手 counterparty",
    "amount": "交易金额 金额 发生额 amount",
    "direction": "借贷标志 借贷方向 收支方向 收支 方向 借贷",
    "debit": "借方金额 借方发生额 支出金额 支出 付出 借方 debit",
    "credit": "贷方金额 贷方发生额 收入金额 收入 存入 贷方 credit",
    "balance": "账户余额 交易后余额 余额 账面余额 balance",
    "reference": "交易流水号 流水号 凭证号 reference",
}
ALIASES = {label: field for field, labels in FIELDS.items() for label in labels.split()}


def clean(value):
    return unicodedata.normalize("NFKC", value or "").strip()


def header(values):
    names = [ALIASES.get(re.sub(r"\s+", "", clean(v)).lower()) for v in values]
    known = [k for k in names if k]
    if "date" in names and ("amount" in names or {"credit", "debit"} <= set(known)):
        if len(set(known)) != len(known) or ("amount" in names and {"credit","debit"} & set(known)):
            raise ValueError("表头歧义")
        return names


def lines(page):
    # Use ruled cells when available. Otherwise infer columns from header positions.
    tables = [t for t in page.extract_tables() if any(header(row) for row in t)]
    if tables:
        for table in tables:
            yield from table
        return
    columns = None
    for line in page.extract_text_lines(return_chars=False):
        words = page.crop((0, max(0, line["top"]-0.1), page.width,
                           min(page.height, line["bottom"]+0.1))).extract_words()
        values = [w["text"] for w in words]
        if header(values):
            columns = [(w["x0"]+w["x1"])/2 for w in words]
            yield values
        elif columns:
            row = [""] * len(columns)
            for w in words:
                x = (w["x0"]+w["x1"])/2
                i = min(range(len(columns)), key=lambda j: abs(x-columns[j]))
                row[i] = (row[i]+" "+w["text"]).strip()
            yield row


def money(raw):
    text = clean(raw).replace("¥", "").replace("−", "-")
    if not re.fullmatch(r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)(?:\.\d+)?", text):
        raise ValueError("金额格式待核")
    return number(text)


def signed(row):
    if "amount" not in row:
        dr, cr = [money(row[k]) if row[k] not in ("", "-", "--") else 0
                  for k in ("debit", "credit")]
        if min(dr, cr) < 0 or (dr and cr):
            raise ValueError("借贷列冲突")
        return cr - dr
    n = money(row["amount"])
    if "direction" in row:
        flag = row["direction"]
        if flag not in ("借", "贷", "支出", "收入", "付", "收", "转入", "转出"):
            raise ValueError("未知收支方向")
        if flag in ("借", "支出", "付", "转出"):
            return -abs(n)
        if n < 0:
            raise ValueError("收入符号冲突")
    return n


def parse(page, page_no):
    names = None
    count = 0
    for i, cells in enumerate(lines(page), 1):
        labels = header(cells)
        if labels:
            names = labels
            continue
        text = "".join(map(clean, cells))
        if not names or not text or re.match(r"^(?:本页合计|合计|小计|第\d+页|期末余额|期初余额)", text):
            continue
        try:
            if len(names) != len(cells):
                raise ValueError("列数不符")
            row = {k: clean(v) for k, v in zip(names, cells) if k}
            raw = row["date"].split()[0]
            if not re.fullmatch(r"\d{8}|\d{4}[-./年]\d{1,2}[-./月]\d{1,2}日?", raw):
                raise ValueError("日期格式待核")
            if raw.isdigit():
                stamp = datetime.strptime(raw, "%Y%m%d").date()
            else:
                stamp = datetime.strptime(re.sub(r"[-./年月]", "-", raw.rstrip("日")), "%Y-%m-%d").date()
            n = signed(row)
            if not n:
                raise ValueError("空金额或零金额")
            balance = money(row["balance"]) if "balance" in row else None
        except (ValueError, IndexError) as exc:
            raise ValueError(f"第 {page_no} 页记录 {i} 无法确认，请人工复核") from exc
        count += 1
        yield dict(date=stamp, txn_date=stamp, description=row.get("description",""),
                   counterparty=row.get("counterparty",""), reference=row.get("reference",""),
                   amount=n, debit=-n if n < 0 else "", credit=n if n > 0 else "",
                   balance=balance, source_page=page_no, doc_id=f"P{page_no}-{i}")
    if not count:
        raise ValueError(f"第 {page_no} 页无可识别流水，检查表头、文本层或 OCR")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--opening", type=money, required=True)
    ap.add_argument("--closing", type=money, required=True)
    ap.add_argument("--count", type=int, required=True)
    ap.add_argument("--ocr", action="store_true")
    args = ap.parse_args(argv)
    source = ocr_pdf(args.input) if args.ocr else args.input
    try:
        with pdfplumber.open(source) as pdf:
            rows = [r for i, page in enumerate(pdf.pages, 1) for r in parse(page, i)]
    finally:
        if args.ocr:
            shutil.rmtree(source.parent)
    balance = args.opening
    for i, row in enumerate(rows, 1):
        row.update(row_id=i, source_file=args.input.name)
        balance += row["amount"]
        if row["balance"] is not None and row["balance"] != balance:
            raise ValueError(f"{row['doc_id']} 余额不连续")
        for k, v in row.items():
            if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
                row[k] = "'" + v
    if not rows or len(rows) != args.count or balance != args.closing:
        raise ValueError("笔数或余额不符，停止导出")
    with args.out.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return 0
