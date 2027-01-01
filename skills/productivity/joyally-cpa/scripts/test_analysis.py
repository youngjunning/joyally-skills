"""Synthetic statement layouts, exception cases and matching regressions."""
import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen.canvas import Canvas

import cpa
from banking import reconcile, build_workbook


class Analysis(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.output = self.root / "output.xlsx"

    def file(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_analysis(self, op, text, *options):
        src = self.file("input.csv", text)
        cpa.main(["cash-analysis", op, "--input", str(src), "--out", str(self.output), *options])
        return list(load_workbook(self.output).active.values)[1:]

    def test_interest(self):
        data = ("account,date,balance,annual_rate,basis,posted\n"
                "A,2026-01-01,10000,0.036,360,0\nA,2026-01-02,20000,0.0365,365,4\n")
        args = ["--start", "2026-01-01", "--end", "2026-01-02", "--tolerance", "0.01"]
        for bad in [data.split("A,2026-01-02")[0], data.replace("01-02", "01-01")]:
            with self.assertRaises(ValueError):
                self.run_analysis("interest", bad, *args)
        row, = self.run_analysis("interest", data, *args)
        self.assertEqual(row[4:9], (2, 15000, 3, 4, 1))
        self.assertEqual(row[-1], "超容差")

    def test_pools(self):
        data = ("account,balance,restricted,available,owner,evidence,disclosure,pool,swept,returned,confirmed,agreement\n"
                "A,100,30,80,乙,,,P,80,20,55,\nB,100,20,80,甲,T,Y,P,80,20,60,X\n")
        first, second = self.run_analysis("pools", data, "--entity", "甲")
        self.assertEqual(first[8], 5)
        for word in ("权属", "协议", "受限", "披露", "确认"):
            self.assertIn(word, first[-1])
        self.assertEqual(second[-1], "未触发")

    def test_flows(self):
        data = ("account,date,amount,counterparty,description\nA,2026-01-01,-60,甲,=1+1\n"
                "A,2026-01-01,-50,甲,款\nA,2026-01-03,60,甲,款\nB,2026-01-01,100,乙,款\n")
        rows = self.run_analysis("flows", data, "--limit", "100", "--watch", "乙")
        self.assertIn("拆分", rows[0][-1])
        self.assertIn("回流", rows[-1][-1])
        self.assertIn("大额", rows[2][-1])
        self.assertIn("关注", rows[2][-1])
        self.assertEqual(load_workbook(self.output).active["F2"].data_type, "s")

    def match(self, bank, book):
        def side(name, items):
            text = "date,description,amount,counterparty,reference\n" + "".join(
                "2026-01-01,"+r+"\n" for r in items)
            return reconcile.load_side(self.file(name, text), name)
        return reconcile.match_all(side("bank", bank), side("book", book), 5, .6, 14)

    def test_order(self):
        data = ["甲公司,100,,", "乙公司,100,,"]
        for rows in (data, data[::-1]):
            pairs = self.match(data, rows)
            self.assertEqual(len(pairs), 2)
            for pair in pairs:
                self.assertEqual(pair["bank"]["description"], pair["book"]["description"])

    def test_conflicts(self):
        for left, right in [
            (["支付,100,甲,"], ["支付,100,乙,"]),
            (["支付,100,,A"], ["支付,100,,B"]),
            (["甲公司,100,,"], ["乙公司,100,,"]),
            (["甲公司货款,100,,"], ["乙公司货款,100,,"]),
            (["甲公司,100,,"], ["乙公司,60,,", "乙公司,40,,"]),
            (["转账,100,,"]*2, ["转账,100,,"]*2),
            (["转账,100,,"], ["转账,100,,"]*2),
            (["转账,100,,"]*2, ["转账,100,,"]),
            (["甲,300,,"], ["甲,100,,", "甲,200,,", "甲,110,,", "甲,190,,"])]:
            self.assertFalse(self.match(left, right))

    def test_splits(self):
        a, b = ["甲,300,,"], ["甲,110,,", "甲,190,,"]
        for left, right in ((a,b),(b,a)):
            self.assertEqual(len(self.match(left, right)), 2)

    def test_ambiguous_reconciliation(self):
        src = self.file("both.csv", "date,description,amount\n" + "2026-01-01,转账,100\n"*2)
        pending = self.root / "pending.csv"
        with contextlib.redirect_stdout(io.StringIO()):
            status = cpa.main(["bank-rec-to-gl", "--bank", str(src), "--book", str(src),
                               "--closing-bank", "200", "--closing-book", "200",
                               "--unmatched-out", str(pending), "--out", str(self.output)])
        self.assertEqual(status, 1)
        with pending.open() as stream:
            items = list(csv.DictReader(stream))
        self.assertEqual(len(items), 4)
        self.assertTrue(all("不唯一" in row["notes"] for row in items))
        self.assertFalse(self.output.exists())

    def test_mixed_currencies(self):
        with self.assertRaises(ValueError):
            self.run_analysis("flows", "account,date,amount,counterparty,description,currency\n"
                              "A,2026-01-01,60,甲,转账,CNY\nA,2026-01-01,50,甲,转账,USD\n",
                              "--limit", "100")

    def test_batch(self):
        header = "entity,account,currency,date,description,amount\n"
        bank = self.file("bank", header+"X,A,CNY,2026-01-01,甲,1\nX,B,CNY,2026-01-01,甲,1\n")
        book = self.file("book", header+"X,A,CNY,2026-01-01,甲,1\nX,B,USD,2026-01-01,甲,1\n")
        cpa.main(["cash-analysis","batch","--bank",str(bank),"--book",str(book),"--out",str(self.output)])
        rows = list(load_workbook(self.output).active.values)[1:]
        self.assertEqual(sum(bool(row[-2]) for row in rows), 2)

    def test_statement(self):
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
        pdf = self.root / "test.pdf"
        canvas = Canvas(str(pdf))
        for header, record in [
            ("交易日期 摘要 借方金额 贷方金额 余额", "20260101 付款 10 - 90"),
            ("记账日期 对方户名 交易金额 账户余额", "2026/01/02 甲公司 +20 110"),
            ("日期 摘要 收支方向 金额 余额", "2026-01-03 货款 支出 20 90")]:
            canvas.setFont("STSong-Light", 11)
            for y, line in [(750,header),(725,record)]:
                for i, word in enumerate(line.split()):
                    canvas.drawString(30+i*100, y, word)
            canvas.showPage()
        canvas.save()
        dest = self.root / "bank.csv"
        args = ["statement-to-csv","--input",str(pdf),"--out",str(dest),"--opening","100",
                "--closing","90","--count","3"]
        for index in (-1,-3,-5):
            bad = args.copy()
            bad[index] = "99"
            with self.assertRaises(ValueError):
                cpa.main(bad)
            self.assertFalse(dest.exists())
        cpa.main(args)
        self.assertEqual([r["amount"] for r in reconcile.load_side(dest,"bank")], [-10,20,-20])
        self.assertEqual([r["source_page"] for r in build_workbook.load_rows(dest)], [1,2,3])


if __name__ == "__main__":
    unittest.main()
