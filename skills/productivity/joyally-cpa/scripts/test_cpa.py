"""Standalone integration checks using synthetic records only."""
import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

import cash
import cpa
import import_a5

SCRIPTS = Path(__file__).resolve().parent


class CPA(unittest.TestCase):
    def test_index(self):
        index = (SCRIPTS.parent / "references/workflows.md").read_text()
        commands = cpa.commands()
        self.assertEqual(len(commands), 43)
        self.assertEqual(sum(map(len, commands.values())), 46)
        for name, files in commands.items():
            self.assertTrue(files)
            self.assertEqual(index.count(f"/{name}/GUIDE.md"), 1)
            for file in files:
                compile(file.read_bytes(), str(file), "exec")

    def test_covenant(self):
        path = cpa.commands()["debt-covenant-check"][0]
        spec = importlib.util.spec_from_file_location("covenant", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        metrics = {"Debt": Decimal("0.3"), "Net Debt": Decimal("0.1")}
        self.assertEqual(module.eval_formula("Debt - Net Debt", metrics), Decimal("0.2"))
        self.assertIsNone(module.eval_formula("Debt / 0", metrics))
        with self.assertRaises(ValueError):
            module.eval_formula("Debt ** 2", metrics)

    def test_bank(self):
        with tempfile.TemporaryDirectory() as folder:
            self.run_bank(Path(folder))

    def run_bank(self, root):
        def run(script, *args, expected=0):
            result = subprocess.run([sys.executable, SCRIPTS / script, *args],
                                    cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
            return result.stdout

        header = "date,description,amount\n"
        (root / "bank.csv").write_text(header + "2025-12-30,interest,10\n2025-12-30,fee,-5\n")
        (root / "book.csv").write_text(header + "2025-12-30,deposit,13\n2025-12-30,check,-3\n")
        args = ["bank-rec-to-gl", "--bank", "bank.csv", "--book", "book.csv",
                "--opening-bank", "990", "--opening-book", "990", "--closing-bank", "995",
                "--closing-book", "1000", "--as-of", "2025-12-31"]
        run("cpa.py", *args, "--unmatched-out", "pending.csv", "--out", "rec.xlsx", expected=1)
        with (root / "pending.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 4)
        classes = {"10.00": "unrecorded_bank_credit", "-5.00": "unrecorded_bank_debit",
                   "13.00": "deposit_in_transit", "-3.00": "outstanding_check"}
        with (root / "classified.csv").open("w", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                row["classification"] = classes[row["amount"]]
                writer.writerow(row)
        run("cpa.py", *args, "--classifications", "classified.csv", "--unmatched-out",
            "reviewed.csv", "--out", "final.xlsx")
        book = load_workbook(cash.TEMPLATE)
        book["审定汇总"]["F5"] = date(2025, 12, 31)
        for col, value in {"B":"B01", "C":"银行存款", "F":"CNY", "G":1000, "J":1000}.items():
            book["账户明细"][col+"10"] = value
        book["银行调节"]["B10"] = "B01"
        book["银行调节"]["H10"] = 995
        book.save(root / "source.xlsx")
        flags = ["--account", "B01", "--currency", "CNY", "--as-of", "2025-12-31", "--batch", "REC01"]
        run("import_a5.py", "source.xlsx", "reviewed.csv", "new.xlsx", *flags)
        check = json.loads(run("cash.py", "review", "new.xlsx"))
        self.assertFalse(check["与原模板不同的公式单元格"])
        issues = str(check["待核事项"])
        self.assertEqual(issues.count("追查期后"), 4)
        self.assertNotIn("调节后账面减银行", issues)
        saved = load_workbook(root / "new.xlsx")
        self.assertEqual({saved["未达账项"][f"C{r}"].value for r in range(10,14)}, set(cash.TYPES))
        run("import_a5.py", "new.xlsx", "reviewed.csv", "dup.xlsx", *flags, expected=1)
        self.assertFalse((root / "dup.xlsx").exists())
        with self.assertRaises(ValueError):
            import_a5.read_items(root / "pending.csv", date(2025, 12, 31))


if __name__ == "__main__":
    unittest.main()
