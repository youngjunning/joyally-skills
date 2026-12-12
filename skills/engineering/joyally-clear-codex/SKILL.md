---
name: joyally-clear-codex
description: 清理 Codex / clear codex。审计 Token、配置、MCP、插件、Skill、hooks、memory 和会话开销；盘点历史、附件、生成物、日志、备份、临时文件、worktree、自动化与运行状态，按授权清理并回验。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Clear Codex

目标是在不破坏用户依赖能力的前提下，减少 Codex 每次请求的固定上下文和任务过程中的无效回传。不要把磁盘占用、缓存命中、短回复或停用标记直接当成 Token 已下降。

## 先建立事实

默认只读审计。优先运行随包脚本取得可比较快照。`SKILL_DIR` 代表当前 `SKILL.md` 所在目录，执行时替换为实际绝对路径：

```bash
SKILL_DIR="/absolute/path/to/joyally-clear-codex"
python3 "$SKILL_DIR/scripts/audit_codex.py" --skip-tree-sizes --format text
python3 "$SKILL_DIR/scripts/inventory_codex.py" --format text
python3 "$SKILL_DIR/scripts/audit_codex.py" --session /path/to/current-rollout.jsonl --format json
python3 "$SKILL_DIR/scripts/audit_codex.py" --session /path/to/current-rollout.jsonl --detail-limit 40 --format json
```

“clear codex”“清理 Codex”默认运行配置/上下文审计和有界磁盘盘点。仅查 Token 或仅查磁盘时只走对应入口。两者均支持 `--codex-home`；磁盘盘点的 `--entry-limit` 默认 4000，分别限制根目录枚举和每类访问数。先按用户目标报告最有价值的几项，逐项说明证据、影响、拟操作和恢复条件。依据[资产清理手册](references/asset-cleanup.md)处理发现项与需要额外授权的位置。

脚本不输出凭据、配置原值、session 文件名、turn/call/session ID、工具参数、会话正文、附件内容或工具结果正文。报告会包含插件、marketplace、feature 和禁用 Skill 的名称或布尔状态，以及逐轮 usage、prompt cache、compaction、工具定义来源、重复调用候选、Subagent、附件、工具输出的计数、体积与序号；session 只使用固定来源标签。动态明细默认每类最多返回 20 项，可用 `--detail-limit 1..200` 在有明确需要时调整，不能无界输出。分享报告前仍按目标受众复核这些元数据。

把候选分成四类：每次请求常驻的指令和工具定义；按需加载的 Skill 正文与 memory 原文；仅占磁盘的缓存和备份；本轮工具结果、日志和重试形成的动态上下文。只有当前模型 usage 可称 Token，字符和字节只能作为体积代理。

先按可控收益排序：常驻 AGENTS、memory summary、工具定义和 Skill 目录；过宽的工具输出与重复读取；真实重复的能力入口；最后才是纯磁盘缓存。清理前读取[清理与能力边界](references/cleanup-contract.md)中与候选对应的部分。

## 解释会话增长

排查 Token 时先用 `audit_codex.py --session <rollout> --skip-tree-sizes --format text` 取紧凑报告。按下述[工具回传与缓存峰值](references/cleanup-contract.md#工具回传与缓存峰值)调整行为，再用可比任务复测。
读取 session JSONL 时，先用逐次 `token_usage_record` 判断实际模型调用，再用 turn、compaction、工具调用和附件事件解释增长来源。Prompt cache 命中率、context window 利用率和 reasoning token 只在日志提供对应数字时报告；缺失字段保持不可用，不用 `0` 代替。

精确相同的顶层工具调用、缓存命中率显著下降、轮询和重复附件只作为复核候选。Wrapper 源码中出现的嵌套工具名只能报告为词法引用，不能称为实际调用。它们可能来自必要重试、状态等待、条件分支或相同内容的合法复用，必须结合任务目标和结果判断后才能称为浪费。Subagent 只报告当前父 session 可见的创建、协作和活动事件；日志没有子 Agent 继承 prompt 体积时明确写不可用，不做估算。具体字段与判断见[清理与能力边界](references/cleanup-contract.md#会话生命周期与动态开销)。

## 保留能力边界

- Plugin、Skill、hook、marketplace、cache 和当前会话已加载的工具是不同对象。停用或删除其中一个，不自动清理其余对象；也不能据此删除同名 Skill 的维护源。
- 共享一个工具入口不证明能力重复。Browser、Chrome、Computer Use 与 unified-computer-use 必须按实际职责和当前版本 manifest/session 共同判断；用户仍需相关入口时保持可用。
- `MEMORY.md`、Skill 正文和插件缓存很大，不表示整份进入模型。先核对当前会话实际注入片段，再决定缩短摘要、隐藏目录项或删除磁盘内容。
- 用户级跨宿主 Skill 的安装与维护源分开处理。删除安装链接前解析来源；批量清理保留 `mastra`、全部 `joy-*` 和 `joyally-*`。只有用户明确点名并授权本次移除时才处理对应项。
- 当前宿主或配置开关可能只在新会话生效。不能用旧会话仍存在或刚消失的工具定义证明新配置最终状态。

## 执行获准清理

用户只要求排查时不修改。用户明确要求删除、禁用、去插件化或按已列候选清理时，范围只覆盖对应对象；删除目录优先移到废纸篓或其他可恢复位置。

修改前回读准确 section、符号链接、插件 manifest、hook state 与 cache 来源。使用宿主要求的文本编辑入口更新配置；随后解析配置文件，核对目标引用、安装入口和维护源。需要删除插件时，分别处理插件声明、仅供该插件使用的 marketplace、相关 hook state 与缓存；保留用户明确要求继续使用的同名全局 Skill。

能力开关、AGENTS 精简、memory 路由化和 Skill 目录收敛的具体判断见[清理与能力边界](references/cleanup-contract.md)。不要为了得到更小的数字关闭仍需功能，也不要让清理脚本自动删除未知数据。

## 回验

至少验证：配置可解析；目标引用和 cache 的实际状态；保留的 Skill 仍可读取且链接有效；没有超出授权范围；需要新会话生效的变更在新会话回读工具/Skill 目录。若有可比 usage，再报告首次输入、缓存输入与窗口占用；否则只报告体积变化，不声称节省比例。

分别说明配置已修改、当前会话状态、新会话待验证、磁盘对象是否可恢复。仓库源码、全局安装和运行中会话是三个交付面，不能互相替代。
