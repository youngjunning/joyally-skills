# 货币资金专项检查

在技能根目录执行，命令中的文件名、日期、容差、阈值和主体均为示例。先从项目资料确定参数，把参数和输入版本随结果归档。原始文件只读，输出另存。CSV 使用 UTF-8、英文表头、ISO 日期和原币金额。记录号按 CSV 逻辑记录计，表头为 1。除批量匹配外每份文件限一个主体、一个币种。核对行数、控制总额和复核事项后，把证据编号和专项附件索引填回 A4、A7 或 A8，判断留给项目组。

## 银行 PDF

```sh
python3 scripts/cpa.py statement-to-csv --input statement.pdf --opening 100 --closing 90 --count 3 --out bank.csv
python3 scripts/cpa.py bank-statement-to-excel --transactions bank.csv --opening 100 --closing 90 --out statement.xlsx
```

每次一户，使用独立取得的笔数及余额。按每页表头识别有框表格或列对齐文本，支持借方支出与贷方收入分列、带符号金额、收支方向加金额。需要正序流水，逐行余额如有则逐笔核验。单金额无方向时正数视为流入，先核准银行口径。输出同时供对账和制表，保留来源页与页内记录号。扫描件可加 --ocr 调用本地 OCRmyPDF，核对语言包及原图。多行摘要、跨页续行、无表头或复杂版式请按[手工整理](bank.md)回查。不得为通过检查而改动控制数。核对每页和对手方，尤其是方向、账户、日期及小数点。

## 批量流水

```sh
python3 scripts/cpa.py cash-analysis batch --bank banks.csv --book books.csv --days 5 --out matches.xlsx
```

两侧字段 entity,account,currency,date,description,amount，可附 counterparty,check_no,reference,doc_id。先从可靠来源给各文件补主体、账户、币种再拼接。保留前导零，流入为正。双方统一对手方代号与交易编号含义，不可比的单侧凭证号放 doc_id。按主体、账户、币种分组，行键按原文件顺序生成，输出两侧全部行。按来源分别汇总，避免重复统计。

同额且日期差在窗口内，检查票号、交易编号和对手方冲突。按票号、交易编号、对手方、摘要一致、中文相邻字或英文词重合度及日期差排序。无编号和对手方佐证时要求摘要相同或重合度至少 60%。只有双方互为唯一最佳候选才配对。剩余无同额冲突的记录尝试同向 2–6 笔组合，每笔最多考虑 14 个候选，超限、组合不唯一或共享记录留待复核。组合仅为金额线索。异名、简称和歧义回查凭证，禁止为调平手工覆盖自动判定。批量结果不证明余额相符，逐户接[余额调节及 A5](bank.md)。

## 受限资金与资金池

```sh
python3 scripts/cpa.py cash-analysis pools --entity 甲公司 --input pools.csv --out pools.xlsx
```

每账户一行，字段 account,balance,restricted,available,owner,evidence,disclosure,pool,swept,returned,confirmed,agreement。依次填账户、余额、受限金额、申报可用额、权属主体、证据索引、披露判断、归集户、期间上划、期间下拨、归集户独立确认的同期净流入及协议索引。非资金池最后五列留空。核对受限加可用与余额、上划减下拨与独立确认数。按协议、函证及实际支配权复核列报，不能凭名称相同或附件编号存在认定权属。

## 异常流水

```sh
python3 scripts/cpa.py cash-analysis flows --input flows.csv --limit 100000 --days 5 --watch 对手方代号 --out flows.xlsx
```

字段 account,date,amount,counterparty,description。可重复传入 --watch。逐笔筛查达到阈值、对手方缺失或在名单中、同户同日同对手同向小额合计达到阈值、窗口内同户同对手等额反向往来。回流标在后笔，关联前笔。筛查不涵盖跨主体多跳路径，不据此定性舞弊。

## 利息复算

```sh
python3 scripts/cpa.py cash-analysis interest --input daily.csv --start 2026-01-01 --end 2026-01-31 --tolerance 0.01 --out interest.xlsx
```

字段 account,date,balance,annual_rate,basis,posted。每户每日一行，含首尾和节假日。填合同计息余额、当日年利率小数（1.5% 填 0.015）、合同年天数 360/365/366、归属于本期的当日入账利息，无入账填零。逐日余额乘年利率除年天数，期间合计四舍五入到分。差额为入账减预计，按绝对值比较容差。缺日、重日或越界停止。适合逐日单利，阶梯、复利、不同舍入时点或跨期结息须另按合同拆算。
