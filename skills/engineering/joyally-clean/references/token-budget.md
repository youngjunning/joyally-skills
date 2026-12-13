# Codex 额度与 Token 诊断

先分清额度、模型 usage 和本地体积。Work 与 Codex 的额度可能共享，剩余额度和重置时间以当前账户的 Usage 页面为准；一段会话的 input tokens 不能换算成剩余周额度。模型、reasoning 设置和任务复杂度都会影响消耗。优先比较同类任务完成所用的额度，而非单条回复字数。

## 三步定位

1. 在当前宿主查看 Usage 的限制窗口、剩余量与按产品、模型、reasoning 的历史；只记录汇总，不收集账户或账单信息。核对当前模型选择器和可用 effort，不把 API 的参数或价格当作 Codex 桌面版的可用设置。
2. 对最近一个代表性任务运行 `audit_codex.py --skip-tree-sizes --session ... --format text`。记录首轮 input/cached、整段 input/cached/output/reasoning、工具定义体积、AGENTS/memory/skills 代理体积、大回传、未缓存峰值和重复调用。没有 session usage 时先保留“未知”，只给体积候选。
3. 按实际瓶颈选择一个小改动，保持任务质量门槛，取同模型、同类任务的新会话样本复测。改动前后的字节差只是代理；只有可比 usage 和完成质量才说明节省。

## 优先级与动作

| 观察 | 动作 | 回验 |
| --- | --- | --- |
| 每个新任务首轮输入高，AGENTS 或 memory 占比明显 | 把低频流程、长例子、过期流水移到按需 Skill/reference 或 registry；常驻入口保留身份、安全、路由和验收约束 | 新会话回读实际注入，测首轮 usage 与任务成功率 |
| Skill 列表大 | 合并确实重复的入口，缩短且准确地写 `description`；正文与 references 保持按需加载 | 新会话验证自然触发和未触发场景；目录大小不等于常驻输入 |
| 工具 schema 大 | 查当前 session 的 schema 来源和真实调用；只收敛无消费者的重复入口 | 新会话回读 schema 与所需能力烟测；关闭插件不保证 schema 下降 |
| 大工具回传或未缓存峰值集中 | 搜索先计数/位置/短摘录，日志在工具侧聚合，diff 按范围展开；保留错误和证据位置 | 同任务质量与回传体积，避免截断关键证据 |
| 任务很长、重复读相同材料或无效轮询 | 已完整读取且未变的材料复用；等待只在状态可改变时进行；独立例行任务开新线程并带短交接 | 比较完成所需模型调用、重试和压缩后前缀变化 |
| 输出或 reasoning 占比较高 | 在宿主实际可用的模型和 effort 中，用代表性任务试较轻选项 | 同等质量下比较完成任务的总消耗；复杂任务失败重做可能更贵 |

缓存命中属于另一维度。稳定前缀和连续会话有利于复用；改动早期指令、工具定义或压缩历史可能降低命中。高 cached 比例也不表示输入免费，不能据此推算账户额度。删除缓存文件、会话日志或磁盘备份不会减少已经进入模型的上下文。

## 固定注入的最小改动

AGENTS 只留每次任务都需要的规则和按情境触发的路由。让低频文档按任务读取，避免要求每次先读整套架构、测试和发布说明。Memory summary 留有界索引，细节在 registry 定向搜索；不为缩短首轮而删除底层记忆。Skill 的 `name` 与 `description` 是发现元数据，改正文或脚本不等于减少常驻列表。项目或用户级常驻文件写前保存备份，修改后用新会话核对注入和触发行为；本会话不能证明下一会话的结果。

## 官方依据

- [Work 与 Codex 额度说明](https://help.openai.com/en/articles/20001516-managing-usage-with-gpt-6-astra-in-work-and-codex)
- [Usage 与按模型分析](https://help.openai.com/en/articles/20001478-reviewing-work-and-codex-usage-and-using-personal-analytics-in-chatgpt-desktop)
- [重新审视 Skills 与 AGENTS.md](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)
- [Skill 渐进加载](https://developers.openai.com/blog/skills-agents-sdk)
- [模型选择](https://developers.openai.com/api/docs/guides/model-selection)
- [Prompt caching 原理；具体开关属于 API，不能直接推定桌面版支持](https://developers.openai.com/api/docs/guides/prompt-caching)
