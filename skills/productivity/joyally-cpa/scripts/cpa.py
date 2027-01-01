"""Joyally CPA command line. Import only the selected business operation."""
import sys
from importlib import import_module

OPERATIONS = {
    "cash-analysis": "banking.analysis",
    "statement-to-csv": "banking.statement",
    "cash": "cash",
    "import-a5": "import_a5",
    "extract-pdf": "shared.pdf",
    "bank-statement-to-excel": "banking.build_workbook",
    "bank-rec-to-gl": "banking.reconcile",
    "bank-rec-review": "banking.rec_review",
    "cash-flow-tieout": "banking.cash_flow",
    "thirteen-week-cash-forecast": "banking.cash_forecast_13wk",
    "cash-application": "banking.cash_apply",
    "ar-aging-tie-out": "banking.ar_aging",
    "vendor-statement-recon": "banking.vendor_statement_recon",
    "intercompany-recon": "banking.ic_recon",
    "duplicate-payment-scan": "banking.duplicate_payment_scan",
    "three-way-match": "banking.three_way_match",
    "pbc-assembler": "audit.pbc_assembler",
    "trial-balance-integrity": "audit.tb_integrity",
    "audit-sampling": "audit.select_sample",
    "audit-workpaper": "audit.build_workpaper",
    "journal-entry-anomaly-scan": "audit.je_scan",
    "cutoff-and-unrecorded-liabilities": "audit.cutoff_test",
    "revenue-trace-to-source": "audit.revenue_trace",
    "expense-policy-testing": "audit.expense_test",
    "month-end-close-checklist": "closing.close_checklist",
    "balance-sheet-recon-pack": "closing.recon_pack",
    "accrual-proposals": "closing.accrual_proposal",
    "prepaid-amortization": "closing.prepaid_amortization",
    "depreciation-tie-out": "closing.depr_tieout",
    "lease-schedule-tie-out": "closing.lease_schedule",
    "fx-revaluation": "closing.fx_revaluation",
    "deferred-revenue-waterfall": "closing.deferred_revenue",
    "arr-waterfall": "closing.arr_waterfall",
    "consolidation-rollup": "closing.consolidation_rollup",
    "debt-covenant-check": "closing.debt_covenant_check",
    "invoice-coding": "reporting.invoice_coding",
    "receipts-to-expense": "reporting.build_expense_sheet",
    "commission-recalc": "reporting.commission_recalc",
    "budget-vs-actual": "reporting.budget_vs_actual",
    "flux-narrative": "reporting.flux_compare",
    "board-package-builder": "reporting.board_package",
    "dunning-drafts": "reporting.dunning_drafts",
    "tax-return-review": "tax.build_review",
    "k1-extract-summarize": "tax.build_k1_summary",
    "return-yoy-variance": "tax.yoy_compare",
    "filing-diff": "tax.filing_diff",
    "payroll-tax-reconciliation": "tax.payroll_recon",
    "sales-tax-reconciliation": "tax.sales_tax_recon",
}

# Historical two-step invocations select either extraction or workbook creation.
EXTRACTORS = {
    "bank-statement-to-excel": "extract_text.py",
    "receipts-to-expense": "extract_receipts.py",
    "k1-extract-summarize": "extract_text.py",
}


def resolve(name, args):
    if name not in OPERATIONS:
        sys.exit("未知工作流。运行 cpa.py list 查看名称")
    module = OPERATIONS[name]
    if args and name in EXTRACTORS and args[0] == EXTRACTORS[name]:
        return "shared.pdf", args[1:]
    if args and args[0] == module.split(".")[-1] + ".py":
        return module, args[1:]
    return module, args


def main(args):
    if not args or args[0] in ("list", "--help", "-h"):
        for name in OPERATIONS:
            print(name)
        return 0
    module, options = resolve(args[0], args[1:])
    return import_module(module).main(options)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
