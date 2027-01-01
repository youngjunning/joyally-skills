# 工作流索引

按业务选指南。调用格式为 `python3 scripts/cpa.py 工作流名 [脚本名] --help`。同一工作流包含多个脚本时指定文件名。指南内保留上游示例，示例数据仅用于说明。

## 资金、往来及付款

- 银行或信用卡对账单转表 [bank-statement-to-excel](../vendor/adoptai/bank-statement-to-excel/GUIDE.md)
- 银行流水与总账匹配 [bank-rec-to-gl](../vendor/adoptai/bank-rec-to-gl/GUIDE.md)
- 银行调节表复核 [bank-rec-review](../vendor/adoptai/bank-rec-review/GUIDE.md)
- 现金流量表勾稽 [cash-flow-tieout](../vendor/adoptai/cash-flow-tieout/GUIDE.md)
- 十三周现金预测 [thirteen-week-cash-forecast](../vendor/adoptai/thirteen-week-cash-forecast/GUIDE.md)
- 收款核销 [cash-application](../vendor/adoptai/cash-application/GUIDE.md)
- 应收账龄勾稽 [ar-aging-tie-out](../vendor/adoptai/ar-aging-tie-out/GUIDE.md)
- 供应商对账 [vendor-statement-recon](../vendor/adoptai/vendor-statement-recon/GUIDE.md)
- 内部往来核对 [intercompany-recon](../vendor/adoptai/intercompany-recon/GUIDE.md)
- 重复付款扫描 [duplicate-payment-scan](../vendor/adoptai/duplicate-payment-scan/GUIDE.md)
- 采购订单收货发票三单匹配 [three-way-match](../vendor/adoptai/three-way-match/GUIDE.md)

## 审计与取证

- 审计资料清单与交付包 [pbc-assembler](../vendor/adoptai/pbc-assembler/GUIDE.md)
- 试算平衡检查 [trial-balance-integrity](../vendor/adoptai/trial-balance-integrity/GUIDE.md)
- 审计抽样 [audit-sampling](../vendor/adoptai/audit-sampling/GUIDE.md)
- 通用审计底稿 [audit-workpaper](../vendor/adoptai/audit-workpaper/GUIDE.md)
- 异常分录扫描 [journal-entry-anomaly-scan](../vendor/adoptai/journal-entry-anomaly-scan/GUIDE.md)
- 截止与未入账负债 [cutoff-and-unrecorded-liabilities](../vendor/adoptai/cutoff-and-unrecorded-liabilities/GUIDE.md)
- 收入追溯至原始凭据 [revenue-trace-to-source](../vendor/adoptai/revenue-trace-to-source/GUIDE.md)
- 费用政策检查 [expense-policy-testing](../vendor/adoptai/expense-policy-testing/GUIDE.md)

## 月结与计量

- 月结清单 [month-end-close-checklist](../vendor/adoptai/month-end-close-checklist/GUIDE.md)
- 资产负债表科目调节包 [balance-sheet-recon-pack](../vendor/adoptai/balance-sheet-recon-pack/GUIDE.md)
- 应计费用建议 [accrual-proposals](../vendor/adoptai/accrual-proposals/GUIDE.md)
- 预付费用摊销 [prepaid-amortization](../vendor/adoptai/prepaid-amortization/GUIDE.md)
- 折旧复核 [depreciation-tie-out](../vendor/adoptai/depreciation-tie-out/GUIDE.md)
- 租赁明细复核 [lease-schedule-tie-out](../vendor/adoptai/lease-schedule-tie-out/GUIDE.md)
- 外币重估 [fx-revaluation](../vendor/adoptai/fx-revaluation/GUIDE.md)
- 递延收入结转 [deferred-revenue-waterfall](../vendor/adoptai/deferred-revenue-waterfall/GUIDE.md)
- 年度经常性收入变动 [arr-waterfall](../vendor/adoptai/arr-waterfall/GUIDE.md)
- 合并汇总 [consolidation-rollup](../vendor/adoptai/consolidation-rollup/GUIDE.md)
- 债务契约指标 [debt-covenant-check](../vendor/adoptai/debt-covenant-check/GUIDE.md)

## 费用与管理报告

- 发票科目建议 [invoice-coding](../vendor/adoptai/invoice-coding/GUIDE.md)
- 票据转费用表 [receipts-to-expense](../vendor/adoptai/receipts-to-expense/GUIDE.md)
- 佣金复算 [commission-recalc](../vendor/adoptai/commission-recalc/GUIDE.md)
- 预算与实际差异 [budget-vs-actual](../vendor/adoptai/budget-vs-actual/GUIDE.md)
- 科目变动说明 [flux-narrative](../vendor/adoptai/flux-narrative/GUIDE.md)
- 董事会报告 [board-package-builder](../vendor/adoptai/board-package-builder/GUIDE.md)
- 催款函草稿 [dunning-drafts](../vendor/adoptai/dunning-drafts/GUIDE.md)

## 美国税务与申报比较

- 美国纳税申报复核 [tax-return-review](../vendor/adoptai/tax-return-review/GUIDE.md)
- 美国K-1表提取汇总 [k1-extract-summarize](../vendor/adoptai/k1-extract-summarize/GUIDE.md)
- 美国申报表同比 [return-yoy-variance](../vendor/adoptai/return-yoy-variance/GUIDE.md)
- 申报版本差异 [filing-diff](../vendor/adoptai/filing-diff/GUIDE.md)
- 美国工资税核对 [payroll-tax-reconciliation](../vendor/adoptai/payroll-tax-reconciliation/GUIDE.md)
- 美国销售税核对 [sales-tax-reconciliation](../vendor/adoptai/sales-tax-reconciliation/GUIDE.md)
