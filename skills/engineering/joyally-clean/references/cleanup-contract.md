# 清理与能力边界

只读取与当前候选相关的部分。这里提供判断契约，不把固定路径或插件名称当成所有 Codex 版本都成立的事实。

## 证据与收益排序

| 对象 | 先核对 | 常见动作 |
| --- | --- | --- |
| 常驻指令 | 当前会话实际注入文本、项目覆盖关系 | 把低频细节移入按需 Skill/reference，保留路由和安全不变量 |
| Memory | 注入摘要与磁盘 registry 的实际大小 | 缩短 summary 为路由索引，保留 registry 按需检索 |
| Skill | 目录清单、description、正文加载时机、来源 | 隐藏低频入口或收敛叶子路由；不因源码目录大而删除 |
| Plugin/tool | manifest、启用值、当前 session tools、替代能力 | 只处理已确认重复或用户不再需要的入口 |
| Hook | 事件、输出、阻断或追加模型回合的行为 | 删除无价值模型回合；空输出 hook 主要评估延迟而非 Token |
| Session/compaction | 逐次 usage、turn 边界、压缩前后代理体积 | 定位增长拐点；不能只凭压缩次数判断收益 |
| Prompt cache | 逐次 input/cached/cache-write 与前缀变化 | 找命中率下降点；只在同模型和同类请求间比较 |
| MCP/App/Connector | 工具定义来源、schema 体积、实际调用与输出 | 收敛未使用的常驻 schema，保留仍需能力入口 |
| 重试与轮询 | 精确重复调用、等待次数、失败后的后续调用 | 先判定是必要恢复还是无效循环，再调整停止条件 |
| Subagent | 创建、协作、活动事件与可见继承开销 | 控制无收益 fan-out；不可见继承体积保持未知 |
| 附件与多模态 | 类型、序列化体积、重复内容块 | 避免重复截图或整份附件；不把字节换算成 vision token |
| 输出与推理 | output、reasoning 与工具结果体积 | 调整 effort、verbosity 或聚合方式，保留质量门槛 |
| Cache/backup | 是否进入上下文、是否可再生 | 作为磁盘清理处理，不宣称减少模型输入 |
| 工具输出 | 完整性、截断、与结论相关字段 | 在工具侧聚合、分页和筛选，保留证据位置与退出状态 |

相同目标、模型、设置、缓存状态和质量门槛下才比较 usage。没有匹配 tokenizer 或接口分项时，不把 UTF-8 字节换算成精确 Token。

## 纯固定开销

用户只问常驻 Token 时，先审计一个新会话首轮调用。`audit_codex.py --session` 的 `first_usage` 是模型 Token；`initial_message_bytes_by_role`、`agents_prompt_bytes`、`memory_prompt_bytes`、`skills_prompt_bytes` 和初始工具 schema 只是来源体积代理，类别可能因宿主包装而重叠，不能相加推算 Token。先标出能改的文件与宿主提供的部分；后者不通过删除本地缓存处理。

对每项候选记录现行触发场景、消费者、迁移目的地和失效风险。常驻 AGENTS 精简为每次都必要的规则与按需入口，低频执行细节移入相应 reference；memory summary 保留稳定索引与查询线索，registry 留在原位；Skill 只缩短经确认冗余的发现元数据，不牺牲路由。写后读回文件和配置，再用新会话验证实际注入与自然触发。没有新会话时只报告已改的字节代理与待验证状态。

## 会话生命周期与动态开销

逐次 usage 时间线按 turn 内模型调用排序，只暴露序号与 Token 字段。Thread totals 以日志最后一条权威累计值为准；日志未提供累计值时才求和逐次 usage。Prompt cache 命中率是 `cached_input_tokens / input_tokens`，命中率下降只标记复核点，不证明前缀配置有问题。Context window 只有明确数值时才计算峰值利用率；只有 window ID 时保持未知。

Compaction 记录 replacement history、retained context 和 metadata 的序列化体积与条数，不输出摘要或保留消息。体积变化是上下文代理值，不等于压缩节省的精确 Token；要判断收益还需比较压缩前后可比模型调用。

工具定义按 session 中每次 `additional_tools` 的 namespace/source 累计 schema 字符数和工具数，并区分首次 usage 前的初始注入与后续 lazy load；不能只看首轮 schema。顶层 tool call 才称为实际调用。Wrapper 源码中可识别的 `tools.*` 只统计为词法引用，因为循环、条件分支或未执行代码无法从源码证明调用次数。MCP、App、Connector 或共享运行时名称相近时仍以实际 schema 来源为准。工具参数只用于本机计算精确顶层调用指纹，报告不输出参数、指纹或 call ID；相同指纹只说明调用完全相同，不能单独证明是错误重试。

多模态内容只统计非文本 block 的类型、序列化字节和本机重复计数，不输出 URL、base64 或内容哈希。Subagent 只统计当前日志中的 spawn、collaboration、activity 与 communication 事件；子 Agent 独立日志、继承 prompt 和实际成果不在父 session 可见时，不推断其成本或收益。

逐次 usage、turn、cache drop、compaction 和重复候选等动态列表默认采用有界 head/tail 或 top-N，并同时报告 total、returned 与 truncated。调用方可以显式提高有界上限，但默认 JSON 不能随长会话无界增长；需要逐项取证时回到原始 session 做定向筛选。

## Browser 与 Computer Use

按当前安装的 manifest、Skill 和 session tool schema 回读职责，不能只看名称：

- Browser 通常提供 ChatGPT 内置浏览器和 localhost/file 页面入口。
- Chrome 通常提供现有 Chrome 标签、登录态、Cookie 与扩展入口。
- Computer Use 通常提供本机 App 操作能力。
- unified-computer-use 通常提供共享自动化运行时。

它们共享一个运行时或工具 schema 时，意味着入口复用，不意味着四个插件重复。只关闭 Browser/Chrome 而保留运行时，通常不会移除共享工具定义，却会失去对应浏览器入口；关闭 unified-computer-use 可能让 Computer Use 也不可用。任何优化都先写出用户仍需的能力、现有替代入口和新会话验证方法。

## Plugin 与同名 Skill

去插件化时先画出对象关系：插件配置、marketplace、hook、plugin cache、全局 Skill 安装和 Skill 维护源。用户要求“不要插件化”通常只授权移除插件层；保留同名 Skill 时必须在清理后验证 `SKILL.md` 仍可读取。

处理顺序：

1. 回读目标插件 section、相关 hook state、cache 和 marketplace 使用者。
2. 只删除目标插件声明；marketplace 仍被其他插件使用时保留。
3. 清除仅属于目标插件的 hook state。
4. 把目标 cache 移到可恢复位置，不扩大到同 marketplace 的其他插件。
5. 解析配置并搜索遗留引用；验证保留的 Skill 安装与维护源。
6. 新会话回读插件、Skill 和工具目录；旧会话状态只作为过渡事实。

## Skills 与安装来源

盘点顶层条目、有效 `SKILL.md`、软链接、断链和真实来源。删除链接不等于删除维护源；删除维护源也不能靠移除链接替代。批量精简先给候选、触发场景、替代入口和可恢复性，用户授权哪个候选就处理哪个。

优先收敛无独立职责的入口，而不是合并所有相邻能力。父 Skill 能否按需发现叶子 Skill 必须以宿主行为验证；目录项减少但路由失效不算优化。

## AGENTS、Memory 与会话输出

AGENTS 保留每次任务都需要的身份、安全、交付和路由不变量。平台专项流程、罕见口令、长示例和具体实现步骤应进入对应 Skill/reference，但迁移后要验证触发入口仍存在。

Memory summary 适合作为项目、稳定偏好和检索关键词的有界索引；历史细节留在 registry 并按任务定向查询。不要删除 registry 来追求首轮输入下降。

检索和日志先在工具侧筛字段与范围。完整 JSONL 行、宽站内搜索和无界日志会让一次审计本身成为 Token 浪费；只输出计数、首末 usage、候选定位和影响结论。

## 工具回传与缓存峰值

先读 text 报告的 large outputs 和 uncached peaks。前者统计严格超过 16 KiB 的工具结果数及其占所有工具结果序列化字节的比例；这是复核阈值，不是强制截断线。后者从整条会话中有有效 input/cached 数值的调用取未缓存输入最大的三次，分母为这些有效调用的未缓存输入总和。缺数据时同时看覆盖数。集中度用于定位，不单凭缓存跌落归因。

对大输出先核对调用目的：检索先取计数、位置和短摘录；diff 先看范围，再看相关 hunk；日志在工具侧聚合，保留错误、退出状态及原文位置。同任务复用已读完且版本未变的 Skill；版本变化、上下文缺失或必须完整复核时再读原文。连续实现和评审保持同线程；上下文很长、下个例行任务可从当前环境独立重建时，提示从新会话开始，保留必要交接。不自动搬迁会话。

前后对比采用同模型、同类任务和相同验收标准，记录每任务实际调用数、未缓存输入和大回传体积。大结果若是交付必需或复核所需应保留；没有可比运行时只记录已实施的措施和基线。

## 完成条件

- 配置语法通过，目标 section 与遗留引用符合预期。
- 被移除对象不存在或已在明确的可恢复位置；保留对象仍可读取。
- 当前会话与新会话边界写清，必要的新会话回验已完成或明确待验证。
- 功能烟测覆盖受影响入口；没有用配置开关替代真实可用性。
- 只在存在可比 usage 时报告 Token 变化；磁盘释放和输入上下文分别报告。
