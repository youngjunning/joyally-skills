"""Standalone integration checks using synthetic records only."""
import contextlib
import csv
import io
import json
import shlex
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
from banking import reconcile
from closing import debt_covenant_check
from shared import values

SCRIPTS = Path(__file__).resolve().parent


class CPA(unittest.TestCase):
    def test_index(self):
        index = (SCRIPTS.parent / "references/workflows.md").read_text()
        self.assertFalse((SCRIPTS.parent / "vendor").exists())
        self.assertEqual(len(cpa.OPERATIONS), 46)
        for name, module in cpa.OPERATIONS.items():
            with self.subTest(name=name):
                self.assertIn(f"`{name}`", index)
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    with self.assertRaises(SystemExit) as exit_status:
                        cpa.main([name, "--help"])
                self.assertEqual(exit_status.exception.code, 0)
                self.assertIn("usage:", output.getvalue())
                filename = module.split(".")[-1] + ".py"
                self.assertEqual(cpa.resolve(name, [filename, "--help"]), (module, ["--help"]))
        for name, filename in cpa.EXTRACTORS.items():
            self.assertEqual(cpa.resolve(name, [filename]), ("shared.pdf", []))

    def test_shared_values(self):
        self.assertEqual(values.dec("1,200.01-"), Decimal("-1200.01"))
        self.assertEqual(values.percent_amount("(12%)"), Decimal("-12"))
        self.assertIsNone(values.dec(""))
        self.assertEqual(values.dec("0"), 0)
        for value in ["NaN", "Infinity", "-Infinity"]:
            with self.assertRaises(ValueError):
                values.dec(value)

    def test_reconciliation_exceptions(self):
        items = [{"key": "A", "amount": Decimal("5"), "side": "bank"},
                 {"key": "B", "amount": Decimal("-5"), "side": "bank"}]
        classifications = {k: {"classification": "unidentified"} for k in ("A", "B")}
        self.assertFalse(reconcile.build_rec(items, classifications, 0, 0)["reconciled"])
        classifications["A"]["classification"] = "deposit_in_transit"
        with self.assertRaises(ValueError):
            reconcile.build_rec(items, classifications, 0, 0)

    def test_covenant(self):
        module = debt_covenant_check
        metrics = {"Debt": Decimal("0.3"), "Net Debt": Decimal("0.1")}
        self.assertEqual(module.eval_formula("Debt - Net Debt", metrics), Decimal("0.2"))
        self.assertIsNone(module.eval_formula("Debt / 0", metrics))
        with self.assertRaises(ValueError):
            module.eval_formula("Debt ** 2", metrics)

    def test_replay_sampling(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "scripts").symlink_to(SCRIPTS, target_is_directory=True)
            pop = root / "sample population.csv"
            pop.write_text("item_id,description,book_value\n" +
                           "".join(f"A{i},Item {i},{i * 10}\n" for i in range(1, 21)))
            for method, params in [
                ("attribute", ["--sample-size", "5"]),
                ("stratified", ["--strata-bounds", "100", "--strata-sizes", "3,2"]),
            ]:
                output = root / (method + " selection.xlsx")
                subprocess.run([sys.executable, "scripts/cpa.py", "audit-sampling",
                                "--population", pop.name, "--control-total", "2100",
                                "--method", method, *params, "--seed", "42", "--out", output],
                               cwd=root, check=True, capture_output=True)
                original = load_workbook(output)
                command = next(row[2] for row in original["Reproducibility"].values
                               if row[1] == "Replay command")
                _, *args = shlex.split(command)
                subprocess.run([sys.executable, *args], cwd=root, check=True, capture_output=True)
                replay = load_workbook(root / args[-1])
                self.assertEqual(list(original["Selection"].values), list(replay["Selection"].values))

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
        invalid = args.copy()
        invalid[invalid.index("--opening-bank") + 1] = "989"
        run("cpa.py", *invalid, "--classifications", "classified.csv", "--unmatched-out",
            "invalid.csv", "--out", "invalid.xlsx", expected=1)
        self.assertTrue((root / "invalid [NOT RECONCILED].xlsx").exists())
        book = load_workbook(cash.TEMPLATE)
        book["审定汇总"]["F5"] = date(2025, 12, 31)
        for col, value in {"B":"B01", "C":"银行存款", "F":"CNY", "G":1000, "J":1000}.items():
            book["账户明细"][col+"10"] = value
        book["银行调节"]["B10"] = "B01"
        book["银行调节"]["H10"] = 995
        book.save(root / "source.xlsx")
        flags = ["--account", "B01", "--currency", "CNY", "--as-of", "2025-12-31", "--batch", "REC01"]
        run("cpa.py", "import-a5", "source.xlsx", "reviewed.csv", "new.xlsx", *flags)
        check = json.loads(run("cpa.py", "cash", "review", "new.xlsx"))
        self.assertFalse(check["与原模板不同的公式单元格"])
        issues = str(check["待核事项"])
        self.assertEqual(issues.count("追查期后"), 4)
        self.assertNotIn("调节后账面减银行", issues)
        saved = load_workbook(root / "new.xlsx")
        self.assertEqual({saved["未达账项"][f"C{r}"].value for r in range(10,14)}, {"银收企未收", "银付企未付", "企收银未收", "企付银未付"})
        run("import_a5.py", "new.xlsx", "reviewed.csv", "dup.xlsx", *flags, expected=1)
        self.assertFalse((root / "dup.xlsx").exists())
        with self.assertRaises(ValueError):
            import_a5.read_items(root / "pending.csv", date(2025, 12, 31))


if __name__ == "__main__":
    unittest.main()
