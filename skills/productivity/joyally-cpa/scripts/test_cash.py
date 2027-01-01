"""Synthetic round-trip tests. Run from the skill directory with openpyxl."""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import openpyxl
import cash


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = self.folder / "sample.xlsx"
        self.cli = [sys.executable, str(Path(cash.__file__))]
        subprocess.run(self.cli + ["new", self.path], check=True)
        self.book = openpyxl.load_workbook(self.path)
        self.s = self.book.worksheets
        self.register = self.folder / "register.csv"
        self.register.write_text("账户编号\nB01\n", encoding="utf-8")
        self.put(0, C5="模拟主体", F5=date(2025, 12, 31), D12=0, D13=1000, D14=0)
        self.put(2, B10="B01", C10="银行存款", F10="CNY", G10=1000, J10=1000, M10="S")
        self.put(4, B10="B01", H10=995, M10="statement")
        for row, (kind, value) in enumerate(zip(("银收企未收", "银付企未付", "企收银未收", "企付银未付"), (10, 5, 13, 3)), 10):
            for col, item in zip("BCDGHIJ", ("B01", kind, date(2025, 12, 30), value, date(2026, 1, 2), "已结清", "V")):
                self.s[5][f"{col}{row}"] = item
        self.put(6, B10="B01", C10="R", E10=date(2026, 1, 2), F10=date(2026, 1, 9),
                 G10="数字", H10="已回函", J10=995, L10="receipt")

    def put(self, i, **values):
        for cell, value in values.items():
            self.s[i][cell] = value

    def result(self):
        return cash.review(self.book, self.register)

    def test_evidence(self):
        self.assertFalse(self.result()["待核事项"])
        self.register.write_text("账户编号\nB01\nB02\n", encoding="utf-8")
        self.put(5, J12=None)
        self.put(6, J10=996)
        self.put(4, L10=0)
        self.book.save(self.path)
        before = self.path.read_bytes()
        output = subprocess.check_output(self.cli + ["review", self.path, "--register", self.register])
        result = json.loads(output)
        self.assertEqual(before, self.path.read_bytes())
        self.assertEqual(result["与原模板不同的公式单元格"], ["银行调节!L10"])
        self.assertEqual({x["位置"] for x in result["待核事项"]},
                         {"账户明细!B10", "未达账项!12", "银行函证!10", "审定汇总!D13"})
        self.assertIn("1 原币", str(result))
        self.put(4, H10=994)
        self.assertIn("调节后账面减银行 1 原币", str(self.result()))

    def test_missing_detail(self):
        self.put(0, C5=None, D13=1000000)
        self.put(2, J10=None)
        result = str(self.result())
        self.assertIn("缺被审计单位", result)
        self.assertIn("无法比较总账", result)
        self.assertNotIn("-1000000", result)
        self.put(2, B11="B02", C11="银行存款", J11=10)
        self.assertIn("有效行小计 10 元", str(self.result()))

    def test_zero_duplicate_and_cutoff(self):
        self.put(2, B69="B02", C69="银行存款", F69="CNY", G69=0, J69=0, L69="本期销户", M69="P")
        self.assertIn("未登记函证", str(self.result()))
        self.put(2, B69="b01")
        self.assertIn("重复账户编号", str(self.result()))
        self.put(8, B10="B01", F10=date(2026, 1, 1), G10=date(2025, 12, 31))
        self.assertIn("跨越报表日", str(self.result()))

    def test_cash_and_adjustments(self):
        self.put(0, D12=100)
        self.put(2, B11="C01", C11="库存现金", G11=100, J11=100, F11="CNY", M11="C")
        self.put(3, B10="C01", C10=date(2026, 1, 2), F10=108, G10=12, H10=4, M10="X")
        self.assertFalse(self.result()["待核事项"])
        self.put(3, C10=date(2025, 12, 30), F10=92)
        self.assertFalse(self.result()["待核事项"])
        self.put(3, G10=None)
        self.assertIn("缺监盘日期", str(self.result()))
        self.put(9, B10="A", C10="银行存款", F10=5, I10="已采纳", L10="X",
                 B11="B", C11="银行存款", G11=9, I11="未采纳", L11="Y")
        self.assertEqual(self.result()["按有效已采纳行试算_元"]["银行存款"], "1005")


if __name__ == "__main__":
    unittest.main()
