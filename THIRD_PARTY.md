# 第三方来源

本仓库维护自有技能。随包提供的第三方材料在下表登记，保留各自的维护源和许可证。

各技能内已有来源说明与许可证保留原位：

| 技能 | 说明 |
| --- | --- |
| joyally-cpa | 业务模块与美国税务检查清单改编自 AdoptAI CPA Skills，详见[改编说明与 MIT 许可](skills/productivity/joyally-cpa/NOTICE.md) |
| joyally-chrome-extensions | [第三方声明](skills/engineering/joyally-chrome-extensions/NOTICE.md)记录 Google Chrome 官方 `chrome-extensions` 子 Skill 的固定版本、Apache-2.0 许可证和更新方法 |
| joyally-diagrams | [第三方声明](skills/design/joyally-diagrams/THIRD_PARTY_NOTICES.md)记录随包 Archify 版本、许可证与修改范围 |
| tauri-skills | [NOTICE](skills/engineering/tauri-skills/NOTICE) 记录社区参考与 MIT 来源；未许可的参考文本未复制 |
| joyally-fiction | `references/*attribution.md` 保留小说写作与 deslop 参考的归属及使用说明；`story-human-drafting.md` 标注熊叔的茅草屋视频启发并独立改写工作流，未复制其完整提示词 |
| joyally-writing | [attribution.md](skills/writing/joyally-writing/references/attribution.md) 保留写作规则来源 |
| joyally-page | [QingYunA/answer-me-with-html](https://github.com/QingYunA/answer-me-with-html)（MIT）启发了简短内容稿与一页 HTML 回答的分工；本技能独立编写，复用 Joyally Design，不包含上游 CLI、模板或基准测试结论 |
| joyally-image | [动态与双色 UI 图标流程](skills/design/joyally-image/references/animated-ui-icon.md) 链接 Kubai Icons 官方目录与包；图标数据及 React、Vue、JavaScript、静态 SVG 组件包按 MIT 使用，Kubai Skill、规则、引擎、自检、网站与双色风格说明仍遵循上游独立许可；Joyally 仅独立编写路由和验收契约，不复制或改写上游 Skill 文本 |
| joyally-motion | [工具能力矩阵](skills/design/joyally-motion/references/tool-matrix.md) 链接 20 个官方项目并记录选型与许可证边界；流程为独立编写，不复制视频稿件、第三方 Skill 或源码 |
| joyally-voice | [人声工具矩阵](skills/design/joyally-voice/references/tool-matrix.md) 链接官方语音、转换、分离与对齐项目；流程与审查协议为独立编写，不复制上游源码、模型或第三方 Skill |
| joyally-music | [音乐工具矩阵](skills/design/joyally-music/references/tool-matrix.md) 链接官方生成、歌声、分轨与转录项目；流程为独立编写，模型权重、训练数据和输出许可仍按上游分别核对 |
| joyally-macos | [NOTICE](skills/engineering/joyally-macos/NOTICE) 说明 SwiftUI-Agent-Skill 的改编、MIT 许可和未分发的无许可参考材料 |
| joyally-test（已迁入 JoyStack joy-test） | 原有质量治理分支参考 [Marcello Curto 的 Test Quality Audit](https://github.com/marcellocurto/skills/tree/main/skills/test-quality-audit) 的审查目标；扩展能力融合的 10 个 Agent Skill、固定版本与 MIT、Apache-2.0、CC BY-SA 4.0 边界见[来源复核](https://github.com/youngjunning/joystack/blob/main/skills/engineering/joy-test/references/source-review.md)。全部流程独立编写，未复制无许可原文或上游脚本 |
| joyally-arch（已晋升为 JoyStack joy-arch） | 渐进式架构分支参考 [Tobi1chi/arch-grower](https://github.com/Tobi1chi/arch-grower)（MIT）的局部切片、待定/储备状态、Walking Skeleton、稳定子图折叠与失败路径学习；现由 [JoyStack joy-arch](https://github.com/youngjunning/joystack/tree/main/skills/engineering/joy-arch) 维护来源和 MIT 许可证 |

Joyally Image 的真实 3D 能力另见 [专业 Skill 融合来源](skills/design/joyally-image/references/3d-sources.md)：固定版本的 Scenario Blender 七项专项已内置，包含九个 Python 工具和操作参考，保留 MIT 许可证、来源及文件哈希；入口改为本技能内部手册，无外部 Skill 调度。Meshy、VRoid/VRM 与 Three.js 来源按各自能力范围参考。Blender 应用、模型、MCP 和付费服务未随本技能安装；统一加载器与 glTF/VRM 结构检查器独立实现。

Joyally Image 的真实 3D 能力另见 [专业 Skill 融合来源](skills/design/joyally-image/references/3d-sources.md)：固定版本的 Scenario Blender 七项专项已内置，包含九个 Python 工具和操作参考，保留 MIT 许可证、来源及文件哈希；入口改为本技能内部手册，无外部 Skill 调度。Meshy、VRoid/VRM 与 Three.js 来源按各自能力范围参考。Blender 应用、模型、MCP 和付费服务未随本技能安装；统一加载器与 glTF/VRM 结构检查器独立实现。

仓库管理方式参考 Matt Pocock 的 [skills](https://github.com/mattpocock/skills)。本仓库的管理脚本单独实现。
