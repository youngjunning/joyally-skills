# Joyally Skills

先说要交付什么、手头有什么。主入口 [joyally-skills](SKILL.md) 帮你找负责最终结果的技能，列出仍缺的能力、安装来源和验收条件。明确只做一件事时，可以直接使用下表的专业技能。

例如，做一页已有旁白的产品介绍。Design 负责页面和播放体验，旁白直接复用。需要新配乐时再找 Music，需要设计交互节奏时再找 Motion。最终在页面上检查播放、暂停、音量和反馈。涉及工程开发、测试与发布时，按项目协议使用 [JoyStack](https://github.com/youngjunning/joystack)。

## 安装与查找

**按版本安装**可从 [Joyally Skills Releases](https://github.com/youngjunning/joyally-skills/releases) 选择一个组合版本。每版的 [versions.json](versions.json) 记录专业仓标签、完整提交和技能路径。在对应标签的仓库根目录运行 `python3 bundle.py list`，按需安装或整套升级，详见[安装与回滚](references/releases.md)。

**直接安装主入口**可用以下命令。

```sh
npx skills add youngjunning/joyally-skills --skill joyally-skills
```

上面的 npx 命令只安装主入口。在已安装的技能目录或仓库根目录中运行以下离线查询。也可以直接阅读[专业目录](registry.json)。

```sh
python3 find.py 仪表盘
python3 find.py --group Studio
python3 find.py --task 网页 --have 配音 --need 背景音乐
python3 find.py --task 口播视频 --need 角色表演 --need Blender动画 --json
```

- 关键词会列出相关项。查「仪表盘」会找到 Design 和 Charts。要验收整页，查「仪表盘页面」。只验数据图，查「仪表盘图表」。
- `--task` 和 `--need` 精确匹配能力词或技能全名。同名的可复用输入用 `--have` 抵扣。未知或有歧义的请求会保留待确认项。
- `--group Studio` 合并浏览 Audio 和 Video，也可分别查询。分组只用于查找，任何技能都可以按需合作。查询不会安装或执行技能。
- 关键词结果列出的安装命令指向对应仓库。例如要制作架构图，运行 `npx skills add youngjunning/joyally-images --skill joyally-diagrams`。

## 按问题找技能

| 需要交付什么 | 技能 | 安装源 |
| --- | --- | --- |
| 找技能、核对安装源、按已有材料分工并明确验收人 | [joyally-skills](SKILL.md) | [skills](https://github.com/youngjunning/joyally-skills) |
| 设计网页、产品界面、整套主题、HTML 报告或演示稿 | [joyally-design](https://github.com/youngjunning/joyally-design) | [design](https://github.com/youngjunning/joyally-design) |
| 生成、编辑图片，画漫画或 3D 风格海报 | [joyally-image](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-image) | [images](https://github.com/youngjunning/joyally-images) |
| 制作模型、骨骼、材质、Blender 场景、相机动画和渲染序列 | [joyally-3d](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-3d) | [images](https://github.com/youngjunning/joyally-images) |
| 设计产品、导航或 App 图标 | [joyally-icons](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-icons) | [images](https://github.com/youngjunning/joyally-images) |
| 制作架构图、流程图、思维导图或交互结构图 | [joyally-diagrams](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-diagrams) | [images](https://github.com/youngjunning/joyally-images) |
| 制作统计图、趋势图或仪表盘里的数据图 | [joyally-charts](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-charts) | [images](https://github.com/youngjunning/joyally-images) |
| 设计网页动效、物体运动、角色步态和反馈节奏 | [joyally-motion](https://github.com/youngjunning/joyally-motion) | [motion](https://github.com/youngjunning/joyally-motion) |
| 设计场景叙事型 Hero（含静态首屏），制作动态插画或比较创作技术与渲染方案 | [joyally-illust](https://github.com/youngjunning/joyally-illust) | [illust](https://github.com/youngjunning/joyally-illust) |
| 做分镜、剪辑、合成，验收口播视频等成片 | [joyally-video](https://github.com/youngjunning/joyally-studio/tree/main/skills/joyally-video) | [studio](https://github.com/youngjunning/joyally-studio) |
| 制作数字人和可合成的角色表演层，检查口型与姿态 | [joyally-avatar](https://github.com/youngjunning/joyally-studio/tree/main/skills/joyally-avatar) | [studio](https://github.com/youngjunning/joyally-studio) |
| 录音、配音、语音合成、人声修复与对齐 | [joyally-voice](https://github.com/youngjunning/joyally-studio/tree/main/skills/joyally-voice) | [studio](https://github.com/youngjunning/joyally-studio) |
| 作曲、配乐、音乐制作与混音 | [joyally-music](https://github.com/youngjunning/joyally-studio/tree/main/skills/joyally-music) | [studio](https://github.com/youngjunning/joyally-studio) |
| 分析已有音视频，提取字幕、片段或内容证据 | [joyally-media](https://github.com/youngjunning/joyally-studio/tree/main/skills/joyally-media) | [studio](https://github.com/youngjunning/joyally-studio) |
| 撰写文章、论文、书稿、绘本和报告 | [joyally-writing](https://github.com/youngjunning/joyally-writing/tree/main/skills/joyally-writing) | [writing](https://github.com/youngjunning/joyally-writing) |
| 创作小说，维护人物、设定、章节连续性与阅读站点 | [joyally-fiction](https://github.com/youngjunning/joyally-writing/tree/main/skills/joyally-fiction) | [writing](https://github.com/youngjunning/joyally-writing) |
| 财务分析、银行对账、审计抽样与工作底稿 | [joyally-cpa](https://github.com/youngjunning/joyally-cpa) | [cpa](https://github.com/youngjunning/joyally-cpa) |
| 组织聊天答复、工作汇报和交付回执 | [joyally-answer](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-answer) | [tools](https://github.com/youngjunning/joyally-tools) |
| 把比较与决策说明做成一页 HTML 回答 | [joyally-page](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-page) | [tools](https://github.com/youngjunning/joyally-tools) |
| 盘点上下文、磁盘、缓存和残留目录，整理 Chrome 标签页 | [joyally-clean](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-clean) | [tools](https://github.com/youngjunning/joyally-tools) |
| 拆解产品行为，研究并实现可操作的功能切片 | [joyally-craft](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-craft) | [tools](https://github.com/youngjunning/joyally-tools) |
| 开发、排查或评审 MV3 和 Agent 驱动的浏览器扩展 | [joyally-browser-extension](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-browser-extension) | [tools](https://github.com/youngjunning/joyally-tools) |
| 核查网页加载、交互和内存表现，验证性能回归 | [joyally-web-perf](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-web-perf) | [tools](https://github.com/youngjunning/joyally-tools) |
| 开发原生 macOS 应用，使用 SwiftUI、Instruments | [joyally-macos](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-macos) | [tools](https://github.com/youngjunning/joyally-tools) |
| 配置 Ubuntu 桌面，排查输入法与后台任务 | [joyally-ubuntu](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-ubuntu) | [tools](https://github.com/youngjunning/joyally-tools) |
| 核对 npm 版本、标签、依赖锁定和实际安装 | [joyally-package](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-package) | [tools](https://github.com/youngjunning/joyally-tools) |
| 查询、变更并回验阿里云 DNS 解析 | [joyally-aliyun](https://github.com/youngjunning/joyally-tools/tree/main/skills/joyally-aliyun) | [tools](https://github.com/youngjunning/joyally-tools) |

更多交接案例见[选择示例](references/selection.md)和[领域分工](docs/skill-boundaries.md)。

## 从旧版迁移

动态插画已从 Studio 迁至[独立仓库](https://github.com/youngjunning/joyally-illust)，见[作品与技能指南](https://illust.youngjunning.com/)。直接安装使用 `npx skills add youngjunning/joyally-illust --skill joyally-illust`。使用版本清单安装时，按[升级步骤](references/releases.md)迁移。用旧名 `joyally-animated-illustration` 查询本目录仍能找到新安装命令。重新安装和显式调用请使用新名，先备份本地修改，验证新入口后再清理旧安装。

主入口现位于仓库根目录。通过 `npx skills` 安装时命令不变。使用旧软链接时，先确认目标仓库根目录有 `SKILL.md` 和 `registry.json`，再把 `joyally-skills` 链接从原来的三级子目录切到根目录。

从 [v6.1.1](https://github.com/youngjunning/joyally-skills/tree/v6.1.1) 升级前，先核对安装位置并备份本地修改。

1. 写作、小说改从 `youngjunning/joyally-writing` 安装。答复、一页回答、清理及工程专项改从 `youngjunning/joyally-tools` 安装。原技能名保留。用旧软链接的用户，先验证新仓的 `skills/<技能名>/SKILL.md`，再将链接切到对应目录。
2. 主题制作并入 [Design 的主题制作指南](https://github.com/youngjunning/joyally-design/blob/main/references/theme-creation.md)。更新 Design 并确认指南可用后，才移除旧的 `joyally-theme` 入口。
3. 本仓的 `scripts/link-skills.py --dest <技能目录> --dry-run` 只预览主入口。它不迁移其他技能，也不修改宿主配置。需要 Answer 的 Codex 配置时，参阅 [Tools](https://github.com/youngjunning/joyally-tools)。

## 版本与发布

Joyally Skills 按仓库发布。稳定版本以 Git 标签 `vX.Y.Z` 为准，首版为 `v0.1.0`。[GitHub Releases](https://github.com/youngjunning/joyally-skills/releases) 提供发布记录，[CHANGELOG.md](CHANGELOG.md) 保留按日期整理的维护记录。从 v9.3.0 起，本仓标签固定主入口、目录和专业技能版本清单。专业仓独立发版，维护者按需[更新组合](references/releases.md)。

[`main` 工作流](.github/workflows/validate.yml) 校验通过后才为通过验证的提交分配版本。Pull Request 只跑校验。首版之后，以最近稳定标签以来的提交决定最大升级幅度：

| 提交 | 版本变化 |
| --- | --- |
| `feat!:`、带 `!` 的其他 Conventional Commit，或正文有 `BREAKING CHANGE:` | 主版本 |
| `feat:` 或 `feat(scope):` | 次版本 |
| 其他提交，包括修复和文档 | 补丁版本 |

发布串行执行。若标签已创建但 Release 未发出，重跑分配该标签的原工作流；保留原标签和提交。新版本等上一稳定标签的 Release 确认后再发布。

## 维护与许可

[本仓清单](catalog.json)只含主入口。新增或迁移专业技能时，同步更新专业目录、上表与来源测试。参见[贡献指南](CONTRIBUTING.md)。本仓自有内容采用 [MIT](LICENSE) 许可，参见[第三方来源](THIRD_PARTY.md)。
