---
name: joyally-clean
description: 清理 Codex 或 Mac。用于审计和精简 Codex 的 Token、配置、插件、Skill、hooks、memory、会话与本地资产，也用于盘点 Mac 磁盘、缓存、下载、卸载残留、废弃目录及 HyperFrames 视频中间产物；只清理已核实且获准的对象，并回验配置、链接和可用空间。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Clean

用一个入口处理 Codex 与 Mac 清理，但先明确目标面，再加载对应分支。两条分支共享“建立基线、识别真实消费者、限定授权、保留恢复路径、写后回验”的契约；不得把 Codex 配置精简扩大成整机清理，也不得因磁盘占用大就改动 Codex 能力。

## 选择分支

- 用户说“clear codex”“清理 Codex”、额度不够、节省 Token，或排查 Token、上下文、配置、MCP、插件、Skill、hooks、memory、会话、worktree 或 Codex 本地资产时，进入 **Codex 分支**。
- 用户说“clear mac”“清理电脑”“腾空间”、清理缓存、下载、开发工具产物、废弃目录或某个 App 的卸载残留时，进入 **Mac 分支**。废弃 Skill 目录同时按 Codex 分支核对安装入口与消费者。
- 用户同时要求两者时分别建立清单、授权和回验，不用一个总数字混报。目标仍不清楚时先只读盘点，不猜删除范围。

“只看看”“盘点”“分析”保持只读。用户明确说清理、删除、禁用或继续处理已列候选时，才在对应范围内执行；仍需单独确认唯一数据、活跃任务、凭据、同步资料、宿主管理归档、废纸篓以及会扩大到其他产品或项目的对象。

## Codex 分支

目标是在不破坏用户依赖能力的前提下，减少 Codex 每次请求的固定上下文、任务中的无效回传和不必要的本地资产。不要把磁盘占用、缓存命中、短回复或停用标记直接当成 Token 已下降。

额度不足时先读[额度与 Token 诊断](references/token-budget.md)：核对当前窗口、模型与 reasoning 设置，再用本机 usage 定位可控开销。只优化固定注入时按[纯固定开销](references/cleanup-contract.md#纯固定开销)核对首轮输入和新会话效果。

按目标运行随包脚本；`SKILL_DIR` 替换为本 Skill 的实际目录。额度或常驻 Token 任务先用当前 session 的有界文本报告：

```bash
SKILL_DIR="/absolute/path/to/joyally-clean"
python3 "$SKILL_DIR/scripts/audit_codex.py" --skip-tree-sizes --session /path/to/current-rollout.jsonl --format text
```

只查磁盘时运行 `inventory_codex.py --format text`；没有 session 时运行不带 `--session` 的审计取得配置与安装快照；需要定向字段时再用 `--format json` 并在工具侧筛选。动态明细保持有界，不输出凭据、配置原值、会话正文、附件内容、工具参数或工具结果正文。先区分常驻指令与工具定义、按需 Skill 与 memory、纯磁盘缓存、以及本轮日志和重试形成的动态上下文；只有模型 usage 可称 Token，字符和字节只是体积代理。

按本轮 usage 和首轮注入证据排序；先查能控制的 AGENTS、memory summary、Skill 元数据和重复入口，再查过宽工具输出、重复读取与无效轮询。工具 schema 只在确认对应能力无消费者时调整；磁盘缓存另算。涉及本地资产时读[资产清理手册](references/asset-cleanup.md)，解释会话增长和能力边界时读[清理契约](references/cleanup-contract.md)。用户点名精简 `config.toml` 时读[配置精简](references/config-simplification.md)。

修改前回读准确 section、软链、插件 manifest、hook state 和 cache 来源；配置修改前保留当前文件备份。Plugin、Skill、hook、marketplace、cache 和当前会话已经加载的工具是不同对象，停用或删除一个不自动处理其他对象。用户级批量 Skill 清理保留 `mastra`、全部 `joy-*` 和 `joyally-*`，除非用户明确点名并授权本次移除。

回验至少覆盖：配置可解析、目标引用和缓存实际状态、保留 Skill 可读且无坏链、修改未超出授权，以及需要新会话生效的发现范围。分别报告配置、全局安装、源码和当前会话状态。

## Mac 分支

先用目标卷的 `df -k` 记录可用空间基线，再用 `du -k` 从大目录逐层下钻；优先使用应用自己的缓存查询和清理入口。按授权内可释放的实占排序，说明重新使用的代价和仍待确认的消费者。开发缓存、模型下载和更新暂存按需读[缓存与下载判断](references/cache-and-downloads.md)。

整机清理固定执行[卸载残留检查](references/uninstalled-apps.md)。用户指定某个 App 时只处理该 App，分别识别独占残留、共享项和用户数据。可使用 `scripts/find_app_residue.py` 辅助定位，但脚本发现不等于删除授权。

清理废弃目录时按[废弃目录清理](references/retired-directories.md)核对目录归属、维护清单、迁移证据、活跃消费者及目录内部数据；整机清理将此项纳入已定位的大目录检查。Skill 仓库可运行 `scripts/inventory_skill_residue.py --repo <仓库路径>` 进行只读登记核对。未登记、空目录、长时间未修改或占用较大都只是线索；有唯一文件或历史数据则先核对并保全，再处理已确认废弃的目录。

整机盘点发现 HyperFrames 历史视频工作区，或用户指定清理视频中间产物时，按[HyperFrames 中间产物清理](references/hyperframes-artifacts.md)核对交付成片、原始素材、当前工程及渲染成果，识别已完成任务的可清理帧序列、缓存、临时渲染与试听预览。清理前后验证成片文件摘要和媒体信息，原始输入缺失时保全仅存的源帧及源音频。

优先使用应用原生清理命令。按文件操作时保存本批准确清单，删除前复核规范路径、软链、设备与 inode、大小、修改时间和占用；对象变化或检查受阻就跳过。已核实且可重建的缓存或明确卸载残留可按清理请求处理；项目文件、唯一成品、同步资料、凭据、活跃任务和废纸篓仍需对应授权。

执行后按启动清单回读原路径和宿主记录，再扫描目标目录；分别报告已删、跳过、失败和并发新增，并用同一卷的 `df -k` 回读可用空间。逻辑字节、目录实占和卷净变化需分别说明，APFS 共享块、稀疏文件和后台写入可能造成差异。

## 恢复与报告

能用原生卸载、缓存管理或可恢复移动完成的，优先保留恢复路径。确需永久删除时，先确认精确目标、范围和不可恢复后果。最终只报告实际完成的清理、恢复位置、验证证据和仍需用户决定的对象，不把“命令成功”冒充空间、配置或业务结果已经改善。
