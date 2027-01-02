# 领域分工与仓库边界

技能按用户要拿走的成果划分。仓库按需要一起修改、测试和发布的内容划分。一次任务中经常互相调用，只说明需要清楚的交接约定。用户可以只安装需要的技能。

## 从任务选择专业能力

[主入口](../SKILL.md)负责选型、来源核对与分工。主导技能掌握最终成果的专业判断，协作者负责约定的子产物。JoyStack 处理工程流程。已有负责方时直接继续，避免入口之间相互转交同一个问题。

以最终交付物和验收条件决定主导方，按已有输入排除无须重做的部分。需要新的专业能力时，从完整目录匹配，跨分组、跨仓库都可以。每项具体决策由一方负责。协作者只处理约定范围，同一能力在同一任务中复用已有结果。

| 同一场景中的不同需求 | 主导与支持 | 不应触发 |
| --- | --- | --- |
| 网页已有音乐与讲解录音，增加播放、暂停和进度反馈 | Design 定义界面反馈，工程流程验证播放和错误恢复 | 重新制作音轨 |
| 新做有声互动网页 | Design 统筹界面，缺背景音乐找 Music，缺旁白找 Voice，有特殊运动约束时找 Motion | 仅因出现音频就调用 Video |
| 交付一段旁白，附试听界面 | Voice 负责音轨，Design 提供界面，已有组件可复用 | 让 Design 决定音色 |
| 视频里的树枝随风摆动，相机同时推进 | Video 决定起止构图、焦点和时长，Motion 按需提供枝叶运动规律，3D 在 Blender 内完成场景、动画、相机与离线渲染，Video 剪辑验收 | 相机和物体各自重复应用同一段位移 |
| 文章或视频沿用已有版式 | Writing 或 Video 验收整体。遇到新的层级或构图问题再找 Design | 每轮都重新做视觉设计 |

脚本按已拆分的能力词提供候选，实际选用取决于宿主、现有素材与用户授权。未知能力保持未匹配，多候选先结合输入和验收标准消歧。找到登记项不代表执行过对应技能。

比如查「仪表盘」时，Design 与 Charts 都有可能。验收整页筛选、布局和状态时用「仪表盘页面」，只验图中单位和读数时用「仪表盘图表」。若每一张图都已经验证通过，页面接入时复用组件，并在实际容器里检查筛选联动和布局。

入口设计参考了 [Agent Skills 的分层加载](https://agentskills.io/specification#progressive-disclosure)、[Find Skills 的发现与安装流程](https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md)和 [OpenAI Agents SDK 的交接机制](https://openai.github.io/openai-agents-python/handoffs/)。这里保留随包离线目录，将长案例移到按需阅读的指南。通常由当前 Agent 按领域读取指南，交给协作者一项子任务时，整体交付责任仍归原主导方。

## Joyally Images 的五个入口

同一份系统运行记录，可以画出两张完全不同的图。要回答「请求经过哪些服务」，Diagrams 核对边的方向、条件和节点。要回答「哪个服务的尾延迟升高」，Charts 核对样本、时间窗、单位和分位数。两张图都可以交付为 SVG。文件类型无法决定责任。

| 组合 | 共同维护的价值 | 分开验收的理由 |
| --- | --- | --- |
| Image 与 Icons | 源图会经过裁切、透明处理和小尺寸适配 | 一张透明源图可能合格，工具栏里仍看不清。Icons 负责真实尺寸与接入，复用组件库时无需生图 |
| Diagrams 与 Charts | 结构图与数据图可共用名称、颜色、尺寸及来源，历史制图命令仍要验证转发 | 节点和连线需要语义源，定量图需要可核对的数据。普通图表不依赖结构图运行时 |
| 两组之间 | 技术插图可以同时用到背景、图标、关系与读数。约定可替换图层，减少重画 | 共同使用素材不要求共同安装。3D 资产、图标组件和图表代码各有独立的验收方法 |

Image 负责风格化像素，3D 负责可编辑几何、材质与形变。Icons 按产品设计归入 Design，保持 Images 的安装来源。五个入口共享[协作约定](https://github.com/youngjunning/joyally-images/blob/main/docs/collaboration.md)，没有一套共同的制作引擎。Charts 的[旧命令](https://github.com/youngjunning/joyally-images/blob/main/docs/migration.md)需要同级的 Diagrams，这是一项兼容成本。若数据图与结构图开始独立发布、图像依赖持续拖累两者验证，再优先评估将信息可视化一组拆出。拆前先验证旧命令的替代入口、独立安装和原用户升级。

## 音视频与插画的六个入口

[Studio](https://github.com/youngjunning/joyally-studio) 维护五个音视频技能，[Illust](https://github.com/youngjunning/joyally-illust) 单独维护场景叙事型 Hero 与动态插画。用 `--group Studio` 浏览全部六项。按 Audio 查找配乐（Music）和人声（Voice），按 Video 查找成片（Video）、角色表演（Avatar）、动态插画（Animated Illustration）和已有音视频的内容提取（Media）。

交付可播放或可交互的单幅插画时，由 Animated Illustration 划分实时图层与预渲染图层，检查遮挡、交互、循环和静态替代。只调整步态、惯性或节奏时交给 Motion。需要整片剪辑和声画验收时由 Video 统筹。

## 其他容易重复负责的任务

| 情况 | 选谁负责 | 维护建议 |
| --- | --- | --- |
| 设计平台页面、制作全套主题、交付一个按钮图标 | Design 管页面与整套主题，Icons 管图标语义和尺寸 | 在 Design 内按需读取[主题制作指南](https://github.com/youngjunning/joyally-design/blob/main/references/theme-creation.md)，用相同内容验证各个主题 |
| 做图表、做仪表盘、做一页决策说明 | Charts 管数据图内表达，Design 管整页操作，Page 管答复论证与一页结构 | 复用 Design 的版式与组件，避免派生三套页面规范 |
| 生成角色、驱动角色、输出视频、分析原片 | Image 交原画，3D 交模型与骨骼、脸部绑定，Avatar 负责 Live2D Cubism 绑定、3D 接入和口播表演，Video 收口声画，Media 提取证据 | Video 与 Avatar 可按共同短样组织。Media、Music、Voice 保留可独立使用的入口 |
| 设计动效、设置反馈、制作动画镜头 | Design 判断何时反馈，Motion 处理交互与物体运动，Video 制定并验收镜头运动与时间线，3D 实现 Blender 相机路径 | 通过时间、状态和输出规格交接，避免让 Design 或 Video 各养一份运动指南 |
| 写文章和连载小说 | Writing 管事实、结构与表达，Fiction 管人物、世界观和章节连续性 | 可共用编辑检查。阅读站实现仍按工程验收 |
| 开发普通扩展或 Agent 驱动的扩展 | [Browser Extension](https://github.com/youngjunning/joyally-tools/blob/main/skills/joyally-browser-extension/SKILL.md) 统一处理平台生命周期、打包和验收 | 仅在 Agent 操作网页时读取[运行时与工具边界](https://github.com/youngjunning/joyally-tools/blob/main/skills/joyally-browser-extension/references/agent-runtime.md)，业务决策留在业务 Skill |
| 财会底稿、可视化与工程交付 | CPA 对数据来源、勾稽关系和底稿负责。Charts 管图，JoyStack 管工程交付 | CPA 保留独立模板、评测与发行周期。npm 版本核对由 Package 提供，发布验收由 JoyStack 负责 |

迁移时先在新源验证独立安装，再切换登记和调用方，最后处理旧入口。对照同一案例验证新旧用户都能找到正确版本。
