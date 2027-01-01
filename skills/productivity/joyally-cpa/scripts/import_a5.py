"""Append reviewed reconciliation items to a new copy of the A0–A9 workbook."""
import argparse
import csv
import re
from datetime import date
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook

from cash import TEMPLATE, day, key, money

RULES = {
    "deposit_in_transit": ("book", 1, "企收银未收"),
    "outstanding_check": ("book", -1, "企付银未付"),
    "unrecorded_bank_credit": ("bank", 1, "银收企未收"),
    "unrecorded_bank_debit": ("bank", -1, "银付企未付"),
}


def read_items(path, cutoff):
    items = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        for row in reader:
            code = row["key"].strip()
            classification = row["classification"].strip()
            if classification not in RULES:
                raise ValueError(f"{code} 需单独复核，不能直接列为时间差")
            side, sign, label = RULES[classification]
            prefix = "BNK" if side == "bank" else "GL"
            amount = Decimal(row["amount"])
            issued = date.fromisoformat(row["date"])
            if not re.fullmatch(prefix + r"[0-9]+", code) or code in items:
                raise ValueError(f"第 {reader.line_num} 行来源编号错误或重复")
            if (side != row["side"] or not amount.is_finite() or amount * sign <= 0
                    or amount != amount.quantize(Decimal("0.01"))
                    or Decimal(str(float(amount))) != amount or issued > cutoff):
                raise ValueError(f"{code} 的方向、金额精度或期间不符")
            items[code] = (label, issued, abs(amount))
    if not items:
        raise ValueError("没有待导入的未达账项")
    return items


def transfer(source, csv_path, output, account, currency, cutoff, batch):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", batch):
        raise ValueError("批次号限字母、数字、下划线与短横线")
    items = read_items(csv_path, cutoff)
    book = load_workbook(source)
    template = load_workbook(TEMPLATE)
    if book.sheetnames != template.sheetnames or day(book["审定汇总"]["F5"].value) != cutoff:
        raise ValueError("请核实模板版本与报表日")
    for sheet in ("账户明细", "未达账项"):
        if [c.value for c in book[sheet][9]] != [c.value for c in template[sheet][9]]:
            raise ValueError(f"{sheet} 表头变化，请先核对映射")
    accounts = book["账户明细"]
    matches = [r for r in range(10, accounts.max_row + 1)
               if key(accounts[f"B{r}"].value) == key(account)]
    if len(matches) != 1 or matches[0] > 69 or not key(account):
        raise ValueError("账户编号缺失、重复或超出范围")
    r = matches[0]
    if accounts[f"B{r}"].data_type != "s" or not re.fullmatch(r"[A-Z0-9_-]+", key(account)):
        raise ValueError("请使用文本型账户代号，仅含英文字母、数字、下划线或短横线")
    if (key(accounts[f"F{r}"].value) != key(currency) or not key(currency)
            or accounts[f"C{r}"].value != "银行存款"
            or money(accounts[f"G{r}"].value) is None):
        raise ValueError("核对币种、银行存款科目及期末余额")
    ws = book["未达账项"]
    available = []
    for r in range(10, ws.max_row + 1):
        if key(ws[f"B{r}"].value) == key(account):
            raise ValueError("A5 已有该账户，请人工核对并合并，防止重复计入")
        if r <= 89 and all(ws[f"{col}{r}"].value is None for col in "BCDEFGHIJK"):
            available.append(r)
    if len(available) < len(items):
        raise ValueError("A5 剩余空行不足，未写入")
    for r, (code, (label, issued, amount)) in zip(available, items.items()):
        for col in "LM":
            pos = f"{col}{r}"
            if ws[pos].value != template[ws.title][pos].value:
                raise ValueError(f"{pos} 公式变化，请先复核")
        values = {"B": accounts[f"B{matches[0]}"].value, "C": label, "D": issued,
                  "E": f"{batch}/{code}", "G": amount, "I": "待追查"}
        for col, value in values.items():
            cell = ws[f"{col}{r}"]
            cell.value = value
            if isinstance(value, str):
                cell.data_type = "s"
    book.calculation.fullCalcOnLoad = True
    buffer = BytesIO()
    book.save(buffer)
    with output.open("xb") as target:
        target.write(buffer.getvalue())
    print(f"已写入 {len(items)} 笔，期后清算和证据待核实")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("source", "reviewed", "output"):
        parser.add_argument(field, type=Path)
    for field in ("account", "currency", "batch"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--as-of", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    transfer(args.source, args.reviewed, args.output, args.account,
             args.currency, args.as_of, args.batch)
