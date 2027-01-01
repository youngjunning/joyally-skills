# Joyally Skills

Joyally Skills 是一套可以独立使用、组合交付的 Agent 专业技能，覆盖产品设计、图像与视频制作、写作、财会等领域。

**从 [`joyally-skills`](skills/productivity/joyally-skills/SKILL.md) 开始。** 说清你要的成果、已有材料和不能改的部分。主入口负责选主导技能、复用已有成果、补齐协作缺口，并跟进最终验收。知道要用哪个专业技能时，可以直接使用。

> 用 $joyally-skills 做一个有声网页。旁白已录好，保留原音，另做背景音乐。

这项任务交给 Design 负责整页，复用已有旁白，按需由 Music 制作配乐。最后在网页里检查播放、暂停和音轨衔接。若只问「应该用哪些技能」，主入口只给选型和依据。

| 谁负责 | 负责到哪里 |
| --- | --- |
| [Joyally Skills 主入口](skills/productivity/joyally-skills/SKILL.md) | 判断交付目标、查找来源、划分职责，检查缺口与交接结果 |
| 各专业技能 | 决定专业方法、完成制作和专项检查。每项独立成果由一个主导技能组装并验收 |
| [JoyStack](https://github.com/youngjunning/joystack) | 涉及工程改动时，按项目协议推进实现、测试、评审与发布 |

[安装主入口](#安装) · [按问题找技能](#按问题找技能) · [容易选错的场景](skills/productivity/joyally-skills/references/selection.md) · [领域分工与仓库边界](docs/skill-boundaries.md)

俊宁，阿里高级工程师、AI 开发者，拥有 10 年研发经验，现专注 AI 应用、AI 浏览器、Agent、AI Infra 与软件工程。

## 按专业找能力

| 专业分组 | 可独立使用的技能 |
| --- | --- |
| Design · 设计 | Design、Theme、Icons |
| Images · 视觉资产与信息表达 | Image、3D、Charts、Diagrams |
| Motion · 运动与反馈 | Motion（现行公开安装源未登记） |
| Audio · 音频 | Music、Voice |
| Video · 影音制作 | Video、Avatar、Media |
| Writing · 写作 | Writing、Fiction |
| CPA · 财会 | CPA |

通用工具与专项技术仍可按 General、Technology 查询。专业分组用于查找，安装按[目录](skills/productivity/joyally-skills/registry.json)里的 repository。例如 Icons 在 Design 分组，安装源是 Joyally Images。

## 安装

下面的命令只安装主入口，随包提供跨仓目录和分工指南。实际制作前需要核对宿主可用的专业技能、工具和权限。

```bash
npx skills add youngjunning/joyally-skills --skill joyally-skills
```

Joyally CPA 已迁到[独立仓库](https://github.com/youngjunning/joyally-cpa)。新安装使用下方的独立来源。旧安装不会自动切换，更新前请核对来源，避免同名副本。原仓库的 [v1.1.0](https://github.com/youngjunning/joyally-skills/tree/v1.1.0/skills/productivity/joyally-cpa) 保留迁移前的版本。

```bash
npx skills add youngjunning/joyally-cpa -g
```

已知目标时可直接安装单项技能。不要从主仓批量选择兼容快照。

```bash
npx skills add youngjunning/joyally-design -g
npx skills add youngjunning/joyally-skills --skill joyally-browser-extension -g
```

Image、Diagrams、Charts 和 Icons 的现行版本统一在 [Joyally Images](https://github.com/youngjunning/joyally-images) 维护。本仓库保留同名技能的兼容快照，便于继续使用已有安装和固定版本。新安装可从新仓库选取技能：

```bash
npx skills add youngjunning/joyally-images --skill joyally-image -g
# 仅在需要可编辑三维资产时选择
npx skills add youngjunning/joyally-images --skill joyally-3d -g
```

`skills` CLI 的 Agent 选择与目标位置以安装时显示的选项为准。安装第三方工具不代表本仓库提供其服务、账号或额度。

维护者可以在主仓检索所有登记项，或通过软链接安装本仓维护的技能。链接脚本跳过兼容快照，即使指定 `--replace` 也保留这些技能原有的安装。独立来源需另行安装或更新。

```bash
git clone https://github.com/youngjunning/joyally-skills.git
cd joyally-skills
python3 skills/productivity/joyally-skills/find.py
python3 skills/productivity/joyally-skills/find.py 仪表盘
python3 skills/productivity/joyally-skills/find.py --group Audio
python3 skills/productivity/joyally-skills/find.py --task 网页 --have 配音 --need 背景音乐
python3 skills/productivity/joyally-skills/find.py --task 视频 --need 物体运动 --need 建模 --json
```

无参数时按分组浏览，`--all` 展开全部详情。`--task` 指定成果，`--have` 标记可复用输入，`--need` 指定缺口。查询只生成建议，不执行安装。下面是维护者批量链接本仓技能的独立操作。

```bash
python3 scripts/link-skills.py --dest ~/.codex/skills --dry-run
python3 scripts/link-skills.py --dest ~/.codex/skills
```

已有同名安装时脚本默认停止；明确需要替换时加 `--replace`，旧内容会先移入本机备份目录。其他 Agent 可显式指定其技能目录，例如 `--dest ~/.claude/skills`。同一个 Agent 使用一种安装方式，避免重复加载。

使用上面的 `--dest ~/.codex/skills` 安装时，脚本还会在用户级 `~/.codex/AGENTS.md`（或 `$CODEX_HOME/AGENTS.md`）加入 `joyally-answer` 的最终回复规则；`--dry-run` 只预览，重复安装不会重复写入，已有等效规则会原样保留。若已有不明确的同名规则，脚本会在修改前停止并要求人工确认。安装到其他 Agent 的技能目录不会修改 Codex 配置。`npx skills add` 不运行本仓库的安装脚本，使用该方式时需自行配置 `AGENTS.md`。

## 版本与发布

Joyally Skills 按仓库发布。稳定版本以 Git 标签 `vX.Y.Z` 为准，首版为 `v0.1.0`。[GitHub Releases](https://github.com/youngjunning/joyally-skills/releases) 提供发布记录，[CHANGELOG.md](CHANGELOG.md) 保留按日期整理的维护记录。稳定标签发布后，可以用 Git tag 固定整套技能：

```bash
git clone --branch v0.1.0 https://github.com/youngjunning/joyally-skills.git
```

[`main` 工作流](.github/workflows/validate.yml) 校验通过后才为通过验证的提交分配版本。Pull Request 只跑校验。首版之后，以最近稳定标签以来的提交决定最大升级幅度：

| 提交 | 版本变化 |
| --- | --- |
| `feat!:`、带 `!` 的其他 Conventional Commit，或正文有 `BREAKING CHANGE:` | 主版本 |
| `feat:` 或 `feat(scope):` | 次版本 |
| 其他提交，包括修复和文档 | 补丁版本 |

发布串行执行。若标签已创建但 Release 未发出，重跑分配该标签的原工作流；保留原标签和提交。新版本等上一稳定标签的 Release 确认后再发布。

## 按问题找技能

| 你要解决的问题 | 从这里开始 |
| --- | --- |
| 不确定用哪个技能、从哪安装，或要协调多个领域完成一项交付 | [joyally-skills 主入口](skills/productivity/joyally-skills/SKILL.md) |
| 拆解现有网站、App 或游戏，并边研究边实现、验证可玩的功能切片 | [joyally-craft](skills/engineering/joyally-craft/SKILL.md) |
| 开发、排查或验收浏览器扩展，含 Chrome Manifest V3 和 Agent 驱动的扩展 | [joyally-browser-extension](skills/engineering/joyally-browser-extension/SKILL.md) |
| 配置 Ubuntu 桌面、修复搜狗输入法、排查锁屏与后台任务，或学习 Ubuntu 日常操作 | [joyally-ubuntu](skills/engineering/joyally-ubuntu/SKILL.md) |
| 审计网页加载、交互、长会话、内存或发布性能回归 | [joyally-web-perf](skills/engineering/joyally-web-perf/SKILL.md) |
| 先回答问题，再用证据判断结果、差距与责任闭环；按需保留汇报回执 | [joyally-answer](skills/engineering/joyally-answer/SKILL.md) |
| 清理 Codex 上下文与本地资产，或盘点 Mac 磁盘、缓存、应用残留与废弃目录 | [joyally-clean](skills/engineering/joyally-clean/SKILL.md) |
| 核对 npm 开发版本、registry 标签和消费者锁定版本 | [joyally-package](skills/engineering/joyally-package/SKILL.md) |
| 用阿里云官方 CLI 查询、变更和回验域名 DNS 解析 | [joyally-aliyun](skills/engineering/joyally-aliyun/SKILL.md) |
| 制作真实 3D 模型、材质、骨骼和可编辑 Blender 场景、相机动画与渲染序列 | [Joyally 3D](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-3d) |
| 生成图像、漫画或 3D 风格插画 | [Joyally Image](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-image) |
| 设计产品图标、导航图标或 App 图标 | [Joyally Icons](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-icons) |
| 制作统计图、仪表盘中的数据图表或交互数据图表 | [Joyally Charts](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-charts) |
| 选技术文章配图，制作 draw.io、架构图、流程图、思维导图或交互结构图 | [Joyally Diagrams](https://github.com/youngjunning/joyally-images/tree/main/skills/joyally-diagrams) |
| 自动留存关键操作截图、找回写作素材或制作脱敏演示 | [JoyStack Spotlight](https://github.com/youngjunning/joystack/tree/main/skills/joy-spotlight) |
| 设计完整仪表盘页面、统一产品设计、制作 HTML 报告或 HTML PPT | [Joyally Design 独立仓库](https://github.com/youngjunning/joyally-design) |
| 制作或整改视频，统筹脚本、美术、动画与音频，以短样和成片视听验收驱动交付 | [Joyally Video](skills/design/joyally-video/SKILL.md) |
| 制作 Live2D 或 3D 口播主播，让角色随配音说话并输出可合成人物层 | [Joyally Avatar](skills/design/joyally-avatar/SKILL.md) |
| 录音、配音、人声修复、TTS、声音克隆、音色转换或转写对齐 | [Joyally Voice](skills/design/joyally-voice/SKILL.md) |
| 作曲、写歌、音乐生成、歌声合成、分轨、混音或母带 | [Joyally Music](skills/design/joyally-music/SKILL.md) |
| 为产品制作或重做整套主题，避免只换配色 | [Joyally 主题制作](skills/design/joyally-theme/SKILL.md) |
| 写论文、文章、绘本或建设内容站点 | [Joyally Writing](skills/writing/joyally-writing/SKILL.md)、[Joyally Fiction](skills/writing/joyally-fiction/SKILL.md)、[adsense-site-builder](skills/publishing/adsense-site-builder/SKILL.md) |
| 编制货币资金审计底稿、[解析银行 PDF、批量对账、筛查异常流水、检查资金池及复算利息](https://github.com/youngjunning/joyally-cpa/blob/main/references/cash-analysis.md)、审计抽样与财务分析 | [Joyally CPA](https://github.com/youngjunning/joyally-cpa) |
| 从 B 站、微信等视频链接或音视频文件提取字幕、时间点与结构化内容 | [Joyally Media](skills/productivity/joyally-media/SKILL.md) |
| 把复杂解释、比较或决策做成可回看的一页 HTML 回答 | [Joyally Page](skills/productivity/joyally-page/SKILL.md) |
| 本地整理对话、笔记和资料，不部署也可使用 | [distill-me](https://github.com/youngjunning/distill-me) |
| 维护硅基紫升与硅基俊宁的资料、项目方案、工作脉络与定向同步 | [distill-zisheng](https://github.com/youngjunning/distill-zisheng) |

Joyally Writing、Joyally Design 和 Joyally image 可分别独立完成写作、交互/版式设计和栅格图像任务，也可联合交付。联合任务只设一个整体主导 Skill：写作负责读者、事实、论证与准确文案，设计负责视觉方向、构图、信息层级、版式、品牌与审美验收，图像负责像素落成、身份连续性与图像技术验收。图像任务可由 Joyally image 主导整体交付，其中的设计阶段仍由 Joyally Design 主导。跨域变更回到责任 Skill，支持 Skill 不改写上游成果。使用任一 Skill 时，会对当前环境缺失的另两个 Skill 给出一次可选安装建议，不阻塞当前任务。

Joyally Design 只在[独立仓库](https://github.com/youngjunning/joyally-design)维护和分发，本仓库不再保留兼容副本。已有的旧副本不会自动迁移；请按原安装方式移除或替换，并使用 `npx skills add youngjunning/joyally-design -g` 安装唯一维护源。

## 按源码目录查找与迁移旧版

### Engineering

| 技能 | 用途 |
| --- | --- |
| [joyally-craft](skills/engineering/joyally-craft/SKILL.md) | 编排 Craft Anything、REA 与按需 Ghidra，边拆解边独立实现并验证纵向切片 |
| [joyally-browser-extension](skills/engineering/joyally-browser-extension/SKILL.md) | 收录官方 `chrome-extensions` 子 Skill，补充重载、冷启动与导航排障。Agent 扩展另有页面观察、宿主适配和受保护工具指南 |
| [joyally-web-perf](skills/engineering/joyally-web-perf/SKILL.md) | 可复现的 lab/field 性能审计、用户流 Trace、长会话内存分析、基线对比与预算门禁 |
| [joyally-aliyun](skills/engineering/joyally-aliyun/SKILL.md) | 阿里云官方 Domain CLI 的身份核对、DNS 记录预览、写入与回验 |
| [joyally-answer](skills/engineering/joyally-answer/SKILL.md) | 先判断用户问题与结果，再用证据、真实状态和责任闭环作答，按需保留蒸馏、技能与 Git 回执 |
| [joyally-clean](skills/engineering/joyally-clean/SKILL.md) | Codex 常驻上下文与本地资产、Mac 磁盘缓存、应用残留及废弃目录的分支化盘点、授权清理和回验 |
| [joyally-package](skills/engineering/joyally-package/SKILL.md) | npm 版本盘点、发布前后核验、dist-tag 检查与消费者锁版 |
| [tauri-skills](skills/engineering/tauri-skills/SKILL.md) | Tauri 2 安全边界与 Node.js sidecar |
| [joyally-macos](skills/engineering/joyally-macos/SKILL.md) | 原生 macOS、SwiftUI 与 Instruments 工作流（含许可改编） |
| [joyally-ubuntu](skills/engineering/joyally-ubuntu/SKILL.md) | Ubuntu 桌面与本机配置基线、搜狗输入法、故障排查与操作教学 |

### Design

| 技能 | 用途 |
| --- | --- |
| [Joyally Image 兼容快照](skills/design/joyally-image/SKILL.md) | 图像与漫画制作、真实 3D 建模、角色拓扑材质与骨骼脸部绑定、资产验收 |
| [Joyally Icons 兼容快照](skills/design/joyally-icons/SKILL.md) | 产品图标、导航图标、品牌标记及应用图标的小尺寸验收 |
| [Joyally Charts 兼容快照](skills/design/joyally-charts/SKILL.md) | 数据图表的选型、实现与逐图验收 |
| [Joyally Diagrams 兼容快照](skills/design/joyally-diagrams/SKILL.md) | 技术配图选型、可编辑 draw.io、静态架构图、交互结构图与思维导图 |
| [Joyally Design](https://github.com/youngjunning/joyally-design) | 独立维护的统一设计、HTML 报告与 HTML PPT 能力 |
| [Joyally Video](skills/design/joyally-video/SKILL.md) | 视频总流程：专项交接、组合短样确认、成片实际音轨与观看验收、可追溯交付 |
| [Joyally Avatar](skills/design/joyally-avatar/SKILL.md) | Live2D 分层绑定与模型包检查、3D 角色接入、配音驱动的口型表情与手势，交付人物层及带声短样 |
| [Joyally Voice](skills/design/joyally-voice/SKILL.md) | 人声录制、修复、合成、配音、克隆、音色转换、转写对齐与授权验收 |
| [Joyally Music](skills/design/joyally-music/SKILL.md) | 音乐创作、生成、歌声合成、分轨、音频转 MIDI、混音与母带验收 |
| [Joyally 主题制作](skills/design/joyally-theme/SKILL.md) | 从参考素材提炼构图与交互，设计有区分度的布局、自有组件和语义 token |

### Writing

| 技能 | 用途 |
| --- | --- |
| [Joyally Writing](skills/writing/joyally-writing/SKILL.md) | 中英文论文、文章、书稿、绘本与报告写作，核对事实、引文、论证和叙事 |
| [Joyally Fiction](skills/writing/joyally-fiction/SKILL.md) | 小说创作与阅读站点建设 |

### Publishing

| 技能 | 用途 |
| --- | --- |
| [adsense-site-builder](skills/publishing/adsense-site-builder/SKILL.md) | AdSense 站点规划、建设与就绪审查 |

### Productivity

| 技能 | 用途 |
| --- | --- |
| [Joyally Skills](skills/productivity/joyally-skills/SKILL.md) | 专业技能主入口，按成果和缺口跨仓选型、分工与交接 |
| [Joyally CPA](https://github.com/youngjunning/joyally-cpa) | [会计与审计业务指南](https://github.com/youngjunning/joyally-cpa/blob/main/references/workflows.md)，从银行流水匹配到货币资金底稿复核，覆盖月结、取证、经营分析和美国税表 |
| [Joyally Media](skills/productivity/joyally-media/SKILL.md) | B 站、微信等视频链接和音视频文件的字幕、时间线、关键画面与证据化内容提取 |
| [Joyally Page](skills/productivity/joyally-page/SKILL.md) | 复杂回答的内容结构、证据与一页 HTML 交付，版式复用 Joyally Design |
| [distill-me](https://github.com/youngjunning/distill-me) | 用零部署本地工作台整理材料与草稿，栏目可自由取舍 |
| [distill-zisheng](https://github.com/youngjunning/distill-zisheng) | 独立维护硅基紫升与硅基俊宁的资料、项目方案、工作脉络与定向内容同步 |

[专业目录](skills/productivity/joyally-skills/registry.json)列出跨仓技能名、成果、公开来源和可选协作者。[本仓清单](catalog.json)只描述本地目录，`snapshot: true` 表示兼容副本。实际版本以各来源安装时的提交或发行标签为准。

整片制作与质量整改用 `joyally-video`。GPT-6.3 Astra 按现有工程组织分镜、调用工具、检查导出并返修。单一引擎能完成时沿用原工作流，指定双框架时由 Remotion 制作镜头、HyperFrames 总合成。单独配音、作曲或提取内容仍交原专项。

需要代码驱动的 3D 镜头时，见[Blender 与 Three.js 的 3D 镜头流程](skills/design/joyally-video/references/blender-threejs-production.md)。从源资产、GLB 导入和确定性取帧开始，按实际画面回验后接回现有时间线。

花草随风、树影和静机位循环可从[自然环境镜头](skills/design/joyally-video/references/natural-environment.md)开始。Video 负责分镜、剪辑、环境声与成片验收。[Joyally 3D](https://github.com/youngjunning/joyally-images/blob/main/skills/joyally-3d/references/blender-animation.md) 可独立完成建景、风动、运镜和离线渲染。已有脚本调用请将 `joyally-video/scripts/` 换为 `joyally-3d/scripts/`，文件名和参数不变。

## 使用与维护

按 Agent 支持的方式调用技能，例如 `$joyally-design`，或描述任务让 Agent 按匹配条件选择。部分技能依赖浏览器、Computer Use、图像服务或额外工具，具体前提见对应入口；静态校验不代表这些外部能力已完成验收。

```bash
python3 scripts/validate.py
```

新增技能放在 `skills/<category>/<name>/`，更新目录与说明，运行相关脚本测试后提交。涉及行为变化的更新记录到 [CHANGELOG.md](CHANGELOG.md)。发布边界和贡献要求见 [CONTRIBUTING.md](CONTRIBUTING.md)。
每个自有技能的 `SKILL.md` frontmatter 必须保留 `metadata.author: 杨俊宁` 与 `metadata.email: luozhu2021@gmail.com`；仓库校验会检查这两个字段。

## 公开范围与来源

通用技能在这里维护；依赖私有业务、内部系统、未公开协议或敏感数据的技能保留在各自私有仓库。目标地址、账号、密钥、个人安装记录应留在使用项目或本机配置中。

已安装的第三方技能继续跟随上游，不因本机安装而收录为原创。已有借鉴与改编的署名、许可和 `NOTICE` 随技能保留，参见 [THIRD_PARTY.md](THIRD_PARTY.md)。

目录组织与统一维护方式参考 [mattpocock/skills](https://github.com/mattpocock/skills)。本仓库使用分类目录、统一安装入口与本地链接，不要求额外控制服务或发布平台。

## 许可

MIT。根目录许可适用于本仓库新增的自有内容；各技能已有的 `LICENSE`、署名和第三方声明继续有效。
