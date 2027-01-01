# 银行对账与 A5 衔接

每批只含一个主体、账户、币种和截止日。原始行号和文件版本随批次号留在项目资料台账。下例金额、日期及代号为模拟值。假设在独立工作目录运行，CPA 指向技能根目录。

1. PDF 先按[对账单提取](../vendor/adoptai/bank-statement-to-excel/GUIDE.md)执行。提取文本后逐页整理交易，核对期初、收支、期末和页数。检查 OCR 的负号及小数点。已提供 CSV 时直接映射。
2. 按[对账指南](../vendor/adoptai/bank-rec-to-gl/GUIDE.md)准备 bank.csv、book.csv。两者均用 date,description,amount，可附 check_no,reference,doc_id。日期 YYYY-MM-DD，流入为正。核实两边期初、合计及期末。上游导出未达项保留两位小数，仅将两位以内原币金额接入 A5。中国账户检查中文摘要匹配、同额碰撞、日期容差及一对多结果。自动配对保留双方原始行号并复核。

```sh
python3 "$CPA/scripts/cpa.py" bank-rec-to-gl --bank bank.csv --book book.csv --opening-bank 990 --opening-book 990 --closing-bank 995 --closing-book 1000 --as-of 2025-12-31 --unmatched-out pending.csv --out recon.xlsx
```

3. 首轮可能返回 1 并生成未分类清单。先查控制总数与异常。全匹配时可能没有 CSV。复制 pending.csv 为 classified.csv，在原行填写 classification 等判断字段。BNK 与 GL 的编号随输入行序变化，复跑前锁定两份输入的内容与排序。在原命令中追加 `--classifications classified.csv` 并把两个输出改成 reviewed.csv 和 final.xlsx。复核未达原始行、方向、金额、分类、调节后余额及异常标记。出现错误或未识别款项时单列跟进，保留未完成状态。
4. 在内置底稿副本填 A0 主体与报表日、A2 银行存款编号和币种、原币及账面额、A4 编号及对账单余额。核对批次与账户对应关系，CSV 本身不含主体和账号。确认分类后执行下列命令。

```sh
python3 "$CPA/scripts/import_a5.py" project.xlsx reviewed.csv updated.xlsx --account B01 --currency CNY --as-of 2025-12-31 --batch REC01
python3 "$CPA/scripts/cash.py" review updated.xlsx --register register.csv
```

| 已复核分类 | A5 类型 | 方向 |
|---|---|---|
| deposit_in_transit | 企收银未收 | 企业正数 |
| outstanding_check | 企付银未付 | 企业负数 |
| unrecorded_bank_credit | 银收企未收 | 银行正数 |
| unrecorded_bank_debit | 银付企未付 | 银行负数 |

导入写入金额绝对值和批次行号，状态为待追查。出错整批停止，保留原文件。银行或企业差错、未识别项、已存在该户记录或超出 80 行时人工处理。只对内置版使用导入器。打开输出重算，核实 A4、A5 和 A6，再按[复核指南](../vendor/adoptai/bank-rec-review/GUIDE.md)检查长期项与证据。以回函核对未调节对账单，期后结清另填证据，A9 只接收已查明的调整。
