# Changelog

## 2027-01-02

17. [Joyally Illust](https://illust.youngjunning.com/) 从 Studio 迁至独立仓库。统一安装器按新版清单升级，保留旧名查询与按组浏览。

16. 新增[统一版本清单和安装器](references/releases.md)，支持按技能选择、校验来源、整套升级和离线回滚。

15. 动态插画支持按创作技术、动画驱动和渲染方式查询。Illust 提供多维对照表与同源示例。

14. 场景叙事型 Hero（Scenic Narrative Hero）由 `joyally-illust` 维护与主导，静态和动态均适用。完整落地页仍交给 `joyally-design`。

13. 动态插画更名为 `joyally-illust`。旧名可在目录中查询新安装命令，见[迁移说明](README.md#从旧版迁移)。

12. 动态插画由 Studio 的独立技能 `joyally-animated-illustration` 主导，支持实时、预渲染和混合渲染。单独调整动作仍由 Motion 负责。

11. 主入口从 `skills/productivity/joyally-skills/` 移到仓库根目录，技能名和安装命令保持不变。旧软链接需改指根目录。清除并忽略 `.codex-tmp/` 临时文件。

10. **安装源变更**。本仓仅分发 `joyally-skills`。写作与小说迁入 [Writing](https://github.com/youngjunning/joyally-writing)，十项通用工具和工程专项迁入 [Tools](https://github.com/youngjunning/joyally-tools)。主题制作并入 [Design](https://github.com/youngjunning/joyally-design)，不再单独安装。新增 Studio 联合查询、常用任务词及跨仓来源核对。升级见 [迁移说明](README.md#从旧版迁移)。

9. 音视频仓库更名为 [Joyally Studio](https://github.com/youngjunning/joyally-studio)。五个技能的名称与职责不变，新安装和更新使用 `youngjunning/joyally-studio`。

8. `joyally-clean` 支持 `clean tab` 和 `clean chrome`。在当前 Chrome 中按窗口筛选重复页和空白页，确认具体批次后逐页复查、关闭并回验。整机清理保留大文件盘点。

7. 暂时退役 `tauri-skills` 与 `adsense-site-builder`，从技能发现与安装清单移除。需要恢复时可查阅 [v5.0.0 的 Tauri](https://github.com/youngjunning/joyally-skills/tree/v5.0.0/skills/engineering/tauri-skills) 和 [AdSense](https://github.com/youngjunning/joyally-skills/tree/v5.0.0/skills/publishing/adsense-site-builder) 原目录及许可。

6. [Motion](https://github.com/youngjunning/joyally-motion) 开放安装。Music、Voice、Video、Avatar 和 Media 迁至 [Joyally Studio](https://github.com/youngjunning/joyally-studio)，保留原技能名与 Audio、Video 查询分组。移除 Image、Icons、Charts、Diagrams 四个兼容副本，统一从 [Joyally Images](https://github.com/youngjunning/joyally-images) 安装。升级前请备份本地改动，将原主仓目录的软链接切换到对应仓库的 `skills/<技能名>`。

5. 明确 `joyally-skills` 主入口在选型、复用、分工和验收中的职责。查询新增 `--have` 标记已有材料，输入「仪表盘」时按整页与图表区分主导。无参数文本改为分组概览，完整详情用 `--all`，无参数 JSON 保留完整目录。

4. `joyally-chrome-extensions` 与 `joyally-aice` 合并为 [joyally-browser-extension](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-browser-extension)。旧安装需切换到新名称，Agent 扩展指南随包提供。移除主仓的 Motion 兼容快照，目录仍能发现宿主已有的 Motion。

3. Blender 实现迁至 [Joyally 3D](https://github.com/youngjunning/joyally-images/blob/main/skills/joyally-3d/references/blender-animation.md)。旧命令需安装 `joyally-3d` 并把 `meadow.py`、`breeze.py`、`botanical_motion.py`、`garden_camera.py` 的脚本目录和模块搜索路径从 `joyally-video/scripts/` 改为 `joyally-3d/scripts/`。Video 保留分镜、剪辑与成片验收。

2. 按专业分组查询技能，按主成果和未满足的需求跨仓发现协作者。Audio 可独立为网页提供声音，Video 保留镜头控制。真实三维模型改用 Joyally Images 的 `joyally-3d`，原 Image 继续交付图像和分层原画。

1. 增加 `joyally-skills` 发现入口、跨仓专业目录与协作示例。链接安装跳过五个兼容快照，避免覆盖独立维护的版本。

## 2026-12-31

1. 新增 `joyally-ubuntu`，提供 Ubuntu 桌面配置、搜狗输入法兼容排查、锁屏与后台任务验证和操作教学。本机基线保存在用户配置目录，由技能按需读取。

## 2026-12-29

2. 新增 `joyally-chrome-extensions`，原样收录固定版本的 Chrome 官方 `chrome-extensions` 子 Skill，另附 CSS 兼容、随包资源、原扩展重载、后台冷启动和页面切换的排障经验。
1. 将 `joyally-answer-page` 更名为 `joyally-page`，同步安装与调用标识。原有一页 HTML 回答流程继续沿用。

## 2026-12-15

1. 新增 `joyally-diagrams`，接管静态架构图、交互结构图、Markmap 思维导图和随包 Archify 运行时。`joyally-charts` 负责数据图表并保留旧制图命令的兼容入口。`joyally-image` 按需为图示生成位图素材。

## 2026-12-13

2. 将 `joyally-clear-codex` 与 `joyally-clear-mac` 合并为 `joyally-clean`：统一盘点、授权、恢复与回验契约，保留 Codex 上下文/配置审计和 Mac 磁盘/缓存/卸载残留两条按需分支及原有脚本。
1. 退役 `skills/design/joyally-design` 公开兼容副本；目录、安装入口、许可声明、CI 与仓内测试统一切换到独立维护源 `youngjunning/joyally-design`，Joyally Charts 独立持有并验证其运行时配色快照。

## 2026-12-12

1. 将 `browser-performance-audit` 更名并全面升级为 `joyally-web-perf`：从绑定单一浏览器工具的页面检查扩展为工具无关的 field/lab、首载、用户流、长会话、内存回归和性能预算工作流；新增可比实验协议、只读浏览器探针、诊断与报告契约，以及重复运行统计和预算检查脚本。

## 2026-12-06

1. Joyally Video 的运动叙事质检加入逐镜审引线与最终文件的画面门禁，复查字幕、容器对齐及运动极值。

## 2026-12-05

1. 新增 `joyally-craft`：编排 Craft Anything 的可见流程与对照、REA 的定向制品证据，以及现有项目中的独立实现和测试；按可验收纵向切片边拆解边开发，区分观察、推断、原创设计与真实运行验收，不要求先完成整包拆解，也不把研究记录凑作开发轮次。

## 2026-11-29

1. 将 `joyally-report` 重新设计并更名为 `joyally-answer`：先回答用户问题，再按客户价值、坦诚、变化、可比基线和责任闭环判断结果；汇报格式与蒸馏、技能、Git 回执保留为最后的呈现层。新增真实纠错场景的手工演练，并同步目录和调用元数据。

## 2026-11-27

1. 新增 `joyally-answer-page`：选择适合一页 HTML 的复杂回答，先组织结论和来源，再复用 Joyally Design 的静态成品模式制作、验证与交付；记录 `answer-me-with-html` 的启发来源，不复制其 CLI 或模板。

## 2026-11-24

1. 新增 `joyally-video` 视频制作总流程：按范围协调脚本、美术、动画、人声、音乐及HyperFrames，以组合短样和目标播放器视听验收推进全片；保留观众否决、静音／局部修改边界、实际导出音轨诊断、输出规格与素材精度区分，并分开记录代码、渲染、观看质量、归档与平台发布。不把安装或静态校验当视频质量改善证据。

## 2026-11-23

2. `joyally-writing` 新增证据化中文文风审查：区分观测、语义判断与编辑决策，检查概念别名和冗余铺垫，并按相同口径复查保留项与修改结果。参考 Lieflat 的研究方法与反证记录，但不复制 CC BY-NC 上游的代码、提示词、规则包或素材；保留既有授权改写、信息保真和首遍理解门禁。
1. 将 `joyally-writting` 更名为 `joyally-writing`，同步目录、调用标识、UI 元数据、协作引用、公开索引与 CI 测试入口。基于老王《AI味到底是什么？》及其引用的英语研究，在 deslop 中加入首遍理解检查：语义搭配、长依赖、名词堆叠、关系提示与过度压缩；保留有效技术表达、事实限定及原声线，不将词数或 AI 检测分数当验收标准。

## 2026-11-22

14. 将 `joyally-loop` 晋升并迁移为独立 [JoyStack `joy-loop`](https://github.com/youngjunning/joystack/tree/main/skills/joy-loop)：有限轮次、finding ledger 与停止条件归 Loop，评审、修正、验证和 Git 交付分别复用 `joy-review`、`joy-build`、`joy-verify` 与 `joy-git`；本仓库移除重复实体、目录项与许可副本。
13. 将 `distill-me` 迁至独立仓库维护并保留原目录 Git 历史；本仓库移除重复实体和目录项，改为链接 [youngjunning/distill-me](https://github.com/youngjunning/distill-me)。
12. 删除 `joyally-send` 与 `joyally-stop`：两者原本服务显式触发的 PR 合并与停在合并前工作流；移除 PR 语义后分别与全局执行约定和 JoyStack `joy-git` 重复。保留职责独立的 `joyally-loop` 代码复查闭环。
11. 重整 `joyally-loop`、`joyally-send` 与 `joyally-stop`：从 PR 和分支编排改为 Codex 可自动选择的工程完成闭环；分别负责独立复查修正、既有授权内完成交付，以及完成本地验证后停在 Git 与外部交付之前。保留 t3dotgg/tstack 的 MIT 来源与署名。
10. `joyally-report` 的收尾技能清单改为逐项附带本轮具体作用，避免只罗列技能名而无法判断各技能实际贡献。
9. 将 `distill-zisheng` 迁至独立仓库维护；本仓库保留外部入口，不再重复发布本地副本。
8. 删除重复维护的 `joyally-git`；Git 交付能力统一迁移到独立 [JoyStack `joy-git`](https://github.com/youngjunning/joystack/tree/main/skills/joy-git)，并同步更新仍在使用的跨 Skill 引用。
5. 优化 YingMusic-Singer 的旋律保持：分段对齐参考、目标与 VAE 时间轴，裁掉条件间隔；增加连续 F0 保音、原始人声对照、修正范围门禁与产物记录。固定 MIDI 短样和授权导唱副歌的自动音高校验通过，保留对原生模型偏移、音色与自然度验收的边界。
4. 接入 `joyally-music` 与 YingMusic-Singer V1 本地试验入口，固定代码、权重与依赖版本，补充 CPU 注意力和音频读取适配及产物记录；MIDI、旋律音频与不同采样参数已实际出声。短句歌词检查通过，旋律保持和本人音色尚未验收；官方权重为 CC-BY-NC-4.0，不将试验能力标为成品质量。
1. 将 `joyally-media-reading` 更名为 `joyally-media`，同步目录、Skill 名称、安装入口、UI 元数据与公开索引；能力与触发范围保持不变。

## 2026-11-21

8. Joyally Fiction 新增 Authoring、Traffic site 与 Hybrid 模式路由，普通小说创作不再默认继承广告套利的 201 章、统一 cliffhanger、固定群像和 Meta 封面约束；同时加入人类主导的生成工作流：先固定故事事实、情绪因果、人物触发机制和对话潜台词，再按场景小批生成并执行因果、人设、信息增量、语言与原创决策走读。AI 检测分数只作噪声较高的诊断线索，不作为作者身份、原创性、平台合规或规避检测的目标。
7. 优化 `joyally-git` 的并行交付：脏工作区、无关 staged 内容和分支分叉优先转入基于目标 ref 的隔离 worktree，复验任务补丁后 fast-forward push；只有任务语义无法拆分、真实冲突或目标不明时才停止请求决定。
6. 新增 `joyally-media-reading`：从 B 站、微信视频号和公众号视频等托管页面、直接媒体链接及本地音视频提取字幕、转写、时间线和关键画面；显式报告覆盖范围与证据来源，并把结构化材料交给后续写作、小说或视频工作流。
5. 将 `top-architect` 更名为 `joyally-arch`；吸收 arch-grower 的局部决策切片、显式待定与储备状态、Walking Skeleton、稳定子图折叠及失败路径学习机制，同时保留现有业务、产品、AI 架构和交付主线，不复制其 CLI、图 schema 或强制二选一/子代理策略。
4. 新增 `joyally-voice`：覆盖录音、人声修复、TTS、配音、声音克隆、说话/歌声音色转换、转写对齐及授权与质量验收；配音作为 Voice 分支统一维护。
3. 新增 `joyally-music`：独立维护作曲、写歌、音乐与歌声生成、分轨、音频转 MIDI、混音和母带；与 `joyally-voice` 按歌曲整体和人声身份分工。
2. 新增 `joyally-motion`：基于 20 个官方开源项目建立产品动效、网页动画、代码视频、角色、2D/3D、物理与粒子选型矩阵，统一 motion intent、单一时钟、reduced motion、性能和真实交付验收；保留许可证与第三方资产边界。
1. 将 `joyally-test-quality` 更名为 `joyally-test`，融合 10 个 AI Native 测试 Skill 的差异化机制，扩展为 TDD、性质/fuzz/mutation、Web/E2E/辅助技术、API 契约、AI/Agent evals、失败诊断与套件治理的统一入口；保留按真实回归判断测试价值的核心标准与来源许可边界。

## 2026-11-20

2. 将 `zisheng-site-sync` 的双站共同能力与定向内容同步流程合入 `distill-zisheng`：按方向审查接收受众，使用私有审核账本和只读规划器，分别验收与报告功能、内容流向及交付状态。
1. `distill-zisheng` 明确：本人标为个人隐私的材料不得进入公司目标，即使已有公开原稿或技术价值；重新分类时按撤回移除当前源稿及派生引用，不将拒收原因留在公司仓库。

## 2026-11-18

3. 新增 `joyally-git`：在任务收尾时先核对授权、改动归属、验证、分支、远端和发布副作用，再判断提交并推送、只提交、保留改动或请求确认；只暂存本任务文件，区分 Git 交付与部署、发布及真实业务结果。
2. 细化三技能协作：Joyally Design 主导图像的视觉方向、构图、版式、品牌与设计验收，Joyally image 主导像素落成、身份连续性与图像技术验收；使用任一技能时，对缺失的另两个技能给出一次非阻塞的可选安装建议。
1. 统一 Joyally Design、Joyally writting 与 Joyally image 的协作边界：三者均可独立使用，联合任务只设一个主导 Skill；分别对交互/布局、事实/文案和栅格图像负责，跨域变更回到责任 Skill，避免支持阶段互相改写成果。

## 2026-11-16

2. 删除不再维护的 `qoderwork-cup` 与 `qwenwork-cup`，同步清理公开目录和索引。
1. 新增 `joyally-browser-extension-dev`：沉淀 Agent 驱动浏览器扩展的四层职责边界、语义变体处理、受保护工具设计、MV3 生命周期回归与交付验收，避免把按钮文案和业务流程写死在扩展脚本中。

## 2026-11-14

1. 新增 `joyally-theme-creation`，以同内容对比检验主题的结构差异；要求组件具备主题自己的层级、细节和完整状态，不能只给 shadcn/ui 基础控件换色。Joyally Design 增加主题制作入口。

## 2026-11-13

2. 将 `joyally-imagegen` 更名为 `joyally-image`，同步目录、安装名和技能间引用；Joyally Image 与 Joyally Design 各自保留小界、小萌、小南的全身、上半身与头像参考素材。
1. 新增 `joyally-midway`：面向常驻 Midway Web 应用的开发与排障，整理依赖注入作用域、Middleware、配置、生命周期和完整 HTTP 链路验收；明确排除 FaaS。

## 2026-11-12

3. 新增 `joyally-test-quality`：按真实回归与维护成本审查测试，支持判断 AI 生成测试是否值得保留；记录上游启发来源，不复制无许可文本。
2. 将报告技能统一命名为 `joyally-report`，保留从简短进度到完整工程交付的按需汇报能力；同步安装入口、元数据与索引。
1. 新增 product-demo-media：从真实产品操作制作文章截图和落地页演示录屏，提供 OCR 候选扫描、确定性遮盖与马赛克渲染，并要求逐帧覆盖和发布前复核。

## 2026-11-11

1. Joyally Design、Joyally imagegen 和 Joyally writting 统一使用 `joyally-design`、`joyally-imagegen` 和 `joyally-writting` 作为安装及调用名。原 `better-imagegen` 和 `writting-skill` 的目录、项目引用和 CI 路径已迁移。

## 2026-11-09

1. 将 `memory-distill` 更名为 `distill-me`，同步 Skill 入口、调用提示、目录索引与 CI 校验路径。

## 2026-11-08

5. 将 `personal-records-reader` 的只读查询与接口文档合入 `memory-distill`，移除独立技能入口；查询不触发蒸馏写入，站点读取包继续复用同字节脚本。
1. 按常见问题和五个类别重排技能入口，保留 `catalog.json` 与原安装方式；校验 README 中的技能路径与目录一致。
2. 将 report-skill 更名为 report-for-human，覆盖简短进展、完成反馈、交付、排障与评审；按读者需要调整篇幅，并同步目录、元数据和引用。
3. 在 top-architect 的系统边界与评审中增加高内聚、低耦合的可检查信号：同一业务变化的归属、跨边界契约、变更传播与循环依赖。
4. 移除独立的 `polyglot-service-deploy`；多运行时服务的部署与排障规则合并回内部开发技能，不再维护公开副本。

## 2026-11-05

1. 补齐 top-architect 的 AI 技术与交付专项：覆盖 Skill 资产生命周期、模型与上下文/数据/工具、Agent 运行协作、数字员工职责与运营，以及分层评测和版本化发布；同步入口、评审、决策模板及示例，按任务选择相关深度。
1. 整体重构 top-architect：由技术架构入口扩展为业务判断、产品取舍、技术设计与稳定交付的统一决策流程；覆盖行业价值链、使用者与付费者、产品采用、完整结果成本及继续或停止投入的条件。
2. 新增业务产品与系统交付参考，重写决策、评审、讨论模板并同步技能元数据和目录；保留 Web、CLI、运行时性能与开源框架专项资料，小型技术问题按需处理。
3. 通过三名独立 GPT-6.1 Sol 评估者演练六个合成场景，覆盖产品机会、拆分、Agent 恢复、CLI、内存诊断和窄技术问题；只验证推理与范围，未执行真实业务或目标平台验收。

## 2026-11-02

1. 将 Qingshan Design 与 Lake Report Design 合并为 Joyally Design，统一跨平台入口、语义 token 契约和安装名；保留原生平台、React、HTML 报告及 Archify 能力。
2. 原生示例和报告脚本统一 Joyally 命名，旧项目采用迁移说明更新；内部服务与上传配置继续留在使用项目。

## 2026-11-01

1. 补充项目级来源复核，迁入维护改编的 macOS 开发技能；保留 SwiftUI 资料 MIT 署名，并以原创检查清单替换未获分发许可的参考正文。

1. 完成第二轮脱敏审查，新增记忆蒸馏、个人资料读取、两种桌面 Chat 验收、可移植报告设计，以及多运行时部署的通用工作流。
2. 私有目标、主机规则、身份和部署适配器留在使用项目或本机配置；报告包移除私有上传实现与角色素材，保留带原始许可的第三方图表和排版 runtime。

1. 将 9 个独立技能仓库与通用浏览器性能审查技能整合到 4 类目录，保留既有技能名。
2. 统一安装说明、目录、维护约定和校验入口，新增可先预览且自动备份冲突的本地链接工具。
3. 将小说站点示例中的广告账号、Pixel ID、个人路径与站点配置替换为占位与项目配置；原始历史只保留在私有迁移备份。
