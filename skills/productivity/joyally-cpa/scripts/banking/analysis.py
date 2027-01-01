"""专项资金复核。除 batch 外每份输入限一个主体、一种币种。"""
import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from shared.values import dec
from banking.reconcile import identity, load_side, match_all


def number(value):
    n = dec(value)
    if n is None:
        raise ValueError("缺少数值")
    return n


def rows(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        names = reader.fieldnames or []
        if len(names) != len(set(names)) or not set(fields.split()).issubset(names):
            raise ValueError(f"需要字段 {fields}")
        scopes = set()
        for i, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f"记录 {i} 列数不符")
            row = {k: v.strip() for k, v in row.items()}
            scopes.add((row.get("entity"), row.get("currency")))
            if len(scopes) > 1:
                raise ValueError("发现多个主体或币种，应分批检查")
            if not row["account"]:
                raise ValueError(f"记录 {i} 缺账户")
            yield i, row


def pools(args):
    yield ["记录", "账户", "归集户", "余额", "受限", "可用申报", "净归集", "归集户确认",
           "归集差额", "权属", "证据", "协议", "披露判断", "复核事项"]
    seen = set()
    for i, r in rows(args.input, "account balance restricted available owner evidence disclosure pool swept returned confirmed agreement"):
        a, p = r["account"], r["pool"]
        if a in seen:
            raise ValueError(f"重复账户 {a}")
        seen.add(a)
        bal, restricted, available = map(number, (r["balance"], r["restricted"], r["available"]))
        issues = []
        if not 0 <= restricted <= bal or bal - restricted != available:
            issues.append("受限与可用金额不符")
        if identity(r["owner"]) != identity(args.entity) or not r["owner"]:
            issues.append("权属待核")
        if not r["evidence"] or (restricted and not r["disclosure"]):
            issues.append("补证据或披露判断")
        net = diff = None
        confirmed = dec(r["confirmed"])
        if p or r["agreement"] or any(dec(r[k]) for k in ("swept", "returned", "confirmed")):
            if not p or a == p or not r["agreement"]:
                issues.append("核对归集户及协议")
            if not r["swept"] or not r["returned"] or confirmed is None:
                issues.append("缺归集、下拨或确认金额")
            else:
                swept, returned = number(r["swept"]), number(r["returned"])
                if min(swept, returned) < 0:
                    raise ValueError("归集与下拨填正数或零")
                net = swept - returned
                diff = net - confirmed
                if diff:
                    issues.append("净归集与确认不符")
        yield [i, a, p, bal, restricted, available, net, confirmed, diff, r["owner"],
               r["evidence"], r["agreement"], r["disclosure"], "；".join(issues) or "未触发"]


def interest(args):
    yield ["记录范围", "账户", "起日", "止日", "天数", "日均余额", "预计利息", "入账利息",
           "差额", "容差", "复核事项"]
    if args.end < args.start or args.tolerance < 0:
        raise ValueError("检查期间与容差")
    groups = defaultdict(dict)
    for i, r in rows(args.input, "account date balance annual_rate basis posted"):
        day = date.fromisoformat(r["date"])
        data = groups[r["account"]]
        if day in data or not args.start <= day <= args.end:
            raise ValueError(f"记录 {i} 重复日期或超出期间")
        balance, rate, posted = map(number, (r["balance"], r["annual_rate"], r["posted"]))
        basis = int(r["basis"])
        if basis not in (360, 365, 366) or balance < 0 or abs(rate) > 1:
            raise ValueError(f"记录 {i} 检查计息基础、存款余额与年利率")
        data[day] = (i, balance, balance * rate / basis, posted)
    days = (args.end - args.start).days + 1
    for account, data in groups.items():
        if len(data) != days:
            raise ValueError(f"{account} 缺少 {days-len(data)} 天，拒绝补零")
        indices, balances, accrued, posted = zip(*data.values())
        expected = sum(accrued).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        diff = sum(posted) - expected
        yield [f"{min(indices)}–{max(indices)} 按户", account, args.start, args.end, days,
               sum(balances)/days, expected, sum(posted), diff, args.tolerance,
               "超容差" if abs(diff) > args.tolerance else "未触发"]


def flows(args):
    yield ["记录", "账户", "日期", "对手方", "金额", "摘要", "关联记录", "复核事项"]
    if args.limit <= 0 or args.days < 0:
        raise ValueError("阈值应为正数，天数不能为负")
    history = defaultdict(list)
    daily = defaultdict(list)
    items = []
    for i, r in rows(args.input, "account date amount counterparty description"):
        day, amount = date.fromisoformat(r["date"]), number(r["amount"])
        if not amount:
            raise ValueError(f"记录 {i} 为零")
        party = identity(r["counterparty"])
        flags, related = [], set()
        if abs(amount) >= args.limit:
            flags.append("大额")
        if not party or party in args.watch:
            flags.append("对手方缺失或命中关注名单")
        item = (day, i, r, amount, party, flags, related)
        items.append(item)
        if party and abs(amount) < args.limit:
            daily[r["account"], day, party, amount > 0].append(item)
    for group in daily.values():
        if abs(sum(x[3] for x in group)) >= args.limit:
            for x in group:
                x[5].append("同日同向疑似拆分")
                x[6].update(y[1] for y in group[:100] if y is not x)
                if len(group) > 100:
                    x[5].append("关联记录仅列前100笔，按同组筛选")
    for day, i, r, amount, party, flags, related in sorted(items):
        if party:
            key = (r["account"], party)
            for prior, line in reversed(history[key, -amount]):
                if (day - prior).days > args.days:
                    break
                flags.append("等额反向疑似回流")
                related.add(line)
            history[key, amount].append((day, i))
        yield [i, r["account"], day, r["counterparty"], amount, r["description"],
               ",".join(map(str, sorted(related))), "；".join(dict.fromkeys(flags)) or "未触发"]


def batch(args):
    yield ["主体", "账户", "币种", "来源", "行键", "原始编号", "日期", "摘要", "对手方",
           "金额", "匹配键", "规则或复核事项"]
    groups = defaultdict(lambda: ([], []))
    for n, side in enumerate(("bank", "book")):
        for row in load_side(getattr(args, side), side):
            if not all(row["scope"]):
                raise ValueError("批量匹配需要 entity,account,currency")
            groups[row["scope"]][n].append(row)
    for scope, (bank, book) in groups.items():
        match_all(bank, book, args.days, 0.6, 14)
        for r in bank + book:
            yield [*scope, r["side"], r["key"], r["doc_id"], r["date"], r["description"],
                   r["party"], r["amount"], ",".join(r["match_keys"]),
                   r["match_rule"] or r.get("review", "未匹配")]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(required=True)
    for op in (pools, interest, flows, batch):
        sub = subs.add_parser(op.__name__)
        sub.set_defaults(run=op)
        sub.add_argument("--out", type=Path, required=True)
        if op == batch:
            for name in ("bank", "book"):
                sub.add_argument("--" + name, type=Path, required=True)
        else:
            sub.add_argument("--input", type=Path, required=True)
        if op == pools:
            sub.add_argument("--entity", required=True)
        if op == interest:
            for name in ("start", "end"):
                sub.add_argument("--" + name, type=date.fromisoformat, required=True)
            sub.add_argument("--tolerance", type=number, required=True)
        if op in (flows, batch):
            sub.add_argument("--days", type=int, default=5)
        if op == flows:
            sub.add_argument("--limit", type=number, required=True)
            sub.add_argument("--watch", action="append", type=identity, default=[])
    args = parser.parse_args(argv)
    wb = Workbook()
    ws = wb.active
    ws.title = {"batch":"批量匹配", "pools":"受限及归集", "interest":"利息复算",
                "flows":"流水筛查"}[args.run.__name__]
    for i, row in enumerate(args.run(args), 1):
        for j, value in enumerate(row, 1):
            cell = ws.cell(i, j, value)
            if isinstance(value, str):
                cell.data_type = "s"
            if cell.row == 1:
                cell.font = Font(color="FFFFFF", bold=True)
                cell.fill = PatternFill("solid", fgColor="164466")
                ws.column_dimensions[cell.column_letter].width = 38 if cell.column == len(row) else 18
    if ws.max_row < 2:
        raise ValueError("无记录")
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    with args.out.open("xb") as stream:
        wb.save(stream)
    return 0
