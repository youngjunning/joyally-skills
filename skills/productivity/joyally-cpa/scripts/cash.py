"""Create a blank working copy or independently review entered values."""
import argparse
import csv
import json
import shutil
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

from banking.timing import BY_LABEL, adjusted_balances

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "cash.xlsx"
LIMITS = [35, 31, 69, 34, 69, 89, 69, 49, 69, 49]
INPUTS = ["", "", "BCDEFGHJLM", "BCDEFGHMN", "BHMN", "BCDEFGHIJK",
          "BCEFGHJLMN", "BCDEFGHIJKL", "BCDEFGHIJLMN", "BCDEFGIL"]
SUBJECTS = ("库存现金", "银行存款", "其他货币资金")


def money(value):
    if type(value) in (int, float):
        number = Decimal(str(value))
        if number.is_finite():
            return number
    return None


def day(value):
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else None


def key(value):
    return str(value).strip().upper() if value is not None else ""


def review(book, register=None):
    issues, totals = [], {}
    groups = [defaultdict(list) for _ in LIMITS]
    sheets = [book[name] for name in book.sheetnames]
    cutoff = day(sheets[0]["F5"].value)

    def flag(sheet, row, reason):
        issues.append({"位置": f"{sheets[sheet].title}!{row}", "事项": reason})

    if not key(sheets[0]["C5"].value):
        flag(0, "C5", "缺被审计单位")
    if not cutoff:
        flag(0, "F5", "报表日缺失或格式不明")
    for i in range(2, 10):
        for row in range(10, sheets[i].max_row + 1):
            data = {col: sheets[i][f"{col}{row}"].value for col in INPUTS[i]}
            if all(v is None or v == "" for v in data.values()):
                continue
            if row > LIMITS[i]:
                flag(i, row, "超出模板公式范围，另行复算")
                continue
            if any(sheets[i][f"{col}{row}"].data_type in ("f", "e") for col in data):
                flag(i, row, "输入含公式或错误，需核实原值后重跑")
                continue
            ident = key(data["B"])
            if not ident:
                flag(i, row, "缺少编号")
                continue
            groups[i][ident].append((row, data))

    accounts = groups[2]
    if not accounts:
        flag(2, "B10", "缺账户总体")
    if register is None:
        flag(2, "B10", "缺独立账户清单，无法反查漏户")
    else:
        external = set()
        with open(register, encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            if not reader.fieldnames or "账户编号" not in reader.fieldnames:
                raise ValueError("独立清单缺少账户编号列")
            for item in reader:
                ident = key(item["账户编号"])
                if not ident or ident in external:
                    raise ValueError(f"独立清单第 {reader.line_num} 行编号空白或重复")
                external.add(ident)
                if ident not in accounts:
                    flag(2, "B10", f"独立清单第 {reader.line_num} 行未在账户明细找到，核查漏户")
            if not external:
                flag(2, "B10", "独立清单为空")
    for i in range(3, 9):
        for ident, entries in groups[i].items():
            for row, data in entries:
                if len(accounts.get(ident, [])) != 1:
                    flag(i, row, "账户编号无法唯一关联")
                elif i == 3 and accounts[ident][0][1]["C"] != SUBJECTS[0]:
                    flag(i, row, "监盘对象的科目需复核")
                if i == 8:
                    posted, expected = day(data["F"]), day(data["G"])
                    if not all((posted, expected, cutoff)):
                        flag(i, row, "缺截止核对日期")
                    elif (posted <= cutoff) != (expected <= cutoff):
                        flag(i, row, "应归属日与入账日跨越报表日")
                if i == 7 and (money(data["D"]) is None or not data["J"] or not data["L"]):
                    flag(i, row, "补受限金额、证据及披露判断")

    balance = defaultdict(Decimal)
    incomplete = set()
    unresolved = any(item["位置"].startswith("账户明细!") for item in issues)
    adjustments = defaultdict(Decimal)
    for ident, entries in accounts.items():
        if len(entries) != 1:
            incomplete.update(data["C"] for _, data in entries)
            for row, _ in entries:
                flag(2, row, "重复账户编号，暂停该编号的计算")
            continue
        row, account = entries[0]
        subject = account["C"]
        amount, local = money(account["G"]), money(account["J"])
        if subject not in SUBJECTS or not account["F"] or not account["M"] or local is None:
            flag(2, row, "核查科目、币种、账面人民币额及证据")
        if local is not None:
            balance[subject] += local
        else:
            incomplete.add(subject)
        if subject not in SUBJECTS:
            unresolved = True
        if amount is None:
            flag(2, row, "缺期末原币余额")
        if subject == SUBJECTS[0]:
            if len(groups[3][ident]) != 1:
                flag(2, row, "核实现金监盘范围或重复记录")
                continue
            r, cash = groups[3][ident][0]
            when = day(cash["C"])
            count, receipts, payments = [money(cash[c]) for c in "FGH"]
            if None in (cutoff, when, count, receipts, payments, amount):
                flag(3, r, "缺监盘日期、收支或余额")
            elif when == cutoff and (receipts or payments):
                flag(3, r, "同日存在收支，按具体盘点时点重算")
            else:
                diff = count + (1 if when < cutoff else -1) * (receipts - payments) - amount
                if diff:
                    flag(3, r, f"推算减账面 {diff} 原币")
            if not cash["M"]:
                flag(3, r, "缺签认单索引")
            continue
        if subject != SUBJECTS[1] and not any(ident in groups[i] for i in (4, 5, 6)):
            continue
        if subject == SUBJECTS[1] and register is not None and ident not in external:
            flag(2, row, "独立清单缺此银行账户，核查差异")
        items = defaultdict(Decimal)
        valid = True
        for r, item in groups[5][ident]:
            value = money(item["G"])
            if item["C"] not in BY_LABEL or value is None or value <= 0:
                flag(5, r, "未达类型或金额无效")
                valid = False
            else:
                items[item["C"]] += value
            issued, cleared = day(item["D"]), day(item["H"])
            if not issued or not cutoff or issued > cutoff:
                flag(5, r, "核实是否属于期末未达")
                valid = False
            if item["I"] != "已结清" or not item["J"] or not cleared or not cutoff or cleared <= cutoff:
                flag(5, r, "追查期后清算日期、状态和证据")
        bank = None
        if len(groups[4][ident]) != 1:
            flag(2, row, "缺唯一银行调节行，销户另核销户证明")
        else:
            r, rec = groups[4][ident][0]
            bank = money(rec["H"])
            if bank is None or not rec["M"]:
                flag(4, r, "缺对账单金额或索引")
            if valid and bank is not None and amount is not None:
                book_total, bank_total = adjusted_balances(amount, bank, items)
                diff = book_total - bank_total
                if diff:
                    flag(4, r, f"调节后账面减银行 {diff} 原币")
        if not groups[6][ident]:
            flag(2, row, "未登记函证，核实覆盖及例外依据")
        if len(groups[6][ident]) > 1:
            flag(2, row, "多条函证，核实补函版本及最终有效回函")
        for r, letter in groups[6][ident]:
            if letter["H"] != "已回函":
                flag(6, r, "复核未函证依据" if letter["H"] == "未发函" else "跟进未回函及替代证据")
                continue
            sent, received = day(letter["E"]), day(letter["F"])
            reply = money(letter["J"])
            if not all((sent, received, letter["C"], letter["G"], letter["L"])) or sent > received:
                flag(6, r, "复核函号、收发渠道、日期及验真记录")
            if bank is None or reply is None:
                flag(6, r, "缺可比的对账单或回函金额")
            elif bank != reply:
                flag(6, r, f"回函减对账单 {reply-bank} 原币，核查基准日和口径")
    for entries in groups[9].values():
        for r, entry in entries:
            debit, credit = money(entry["F"]), money(entry["G"])
            if (debit is None) == (credit is None) or (debit or credit or 0) <= 0 or entry["C"] not in SUBJECTS or not entry["L"]:
                flag(9, r, "核查调整方向、金额、科目和证据")
            elif entry["I"] == "已采纳":
                adjustments[entry["C"]] += debit if debit is not None else -credit
            else:
                flag(9, r, "逐项评价未采纳或待确认事项")
    for row, subject in enumerate(SUBJECTS, 12):
        ledger = money(sheets[0][f"D{row}"].value)
        if ledger is None:
            flag(0, f"D{row}", "缺数值型期末总账")
            continue
        if subject not in balance:
            if ledger or subject in incomplete:
                flag(0, f"D{row}", "缺有效明细，无法比较总账")
        elif subject in incomplete or unresolved:
            flag(0, f"D{row}", f"账户范围待核，有效行小计 {balance[subject]} 元，暂缓认定差异")
        elif balance[subject] != ledger:
            flag(0, f"D{row}", f"可汇总明细减总账 {balance[subject]-ledger} 元")
        totals[subject] = str(ledger + adjustments[subject])
    return {"按有效已采纳行试算_元": totals, "待核事项": issues,
            "范围": "仅核对可读取的输入值。需人工核实证据真实性、清单完整性、列报及最终判断。"}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["new", "review"])
    parser.add_argument("file", type=Path)
    parser.add_argument("--register", type=Path)
    args = parser.parse_args(argv)
    if args.mode == "new":
        with TEMPLATE.open("rb") as source, args.file.open("xb") as dest:
            shutil.copyfileobj(source, dest)
        return
    from openpyxl import load_workbook
    book = load_workbook(args.file, keep_links=False)
    original = load_workbook(TEMPLATE, keep_links=False)
    if book.sheetnames != original.sheetnames:
        parser.error("工作表名称或顺序变化，请先映射到内置模板")
    changes = []
    for i, sheet in enumerate(original):
        target = book[sheet.title]
        for cells in sheet:
            for cell in cells:
                if cell.value is None or target[cell.coordinate].value == cell.value:
                    continue
                if cell.data_type == "f":
                    changes.append(f"{sheet.title}!{cell.coordinate}")
                elif (i >= 1 and cell.row == 9) or (i == 0 and cell.row in (5, 11, 12, 13, 14)):
                    parser.error(f"{sheet.title}!{cell.coordinate} 布局变化，请先核对映射")
    result = review(book, args.register)
    result["与原模板不同的公式单元格"] = changes
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
