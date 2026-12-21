---
name: joyally-diagrams
description: 制作和验收静态架构图、流程图、关系图、思维导图和动态交互结构图。负责可编辑源、随包制图运行时、静态图片与交互 HTML 交付。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Diagrams

先确定读者需要看懂的系统边界、层级、路径或关系，再确定节点与连线语义、目标视口、交互方式和交付格式。架构决策由 `joy-arch` 负责。页面整体设计由 `joyally-design` 负责，生成背景等位图素材时使用 `joyally-image`。统计图和仪表盘使用 [`joyally-charts`](../joyally-charts/SKILL.md)。

## Type Routing

- **静态架构、知识、流程或关系图：** 读[结构化静态图](references/knowledge-map.md)；系统调用关系可读[系统架构关系图](references/system-architecture-relationships.md)。静态架构图还要读[静态架构分析](references/static-architecture-analysis.md)，在制图前生成语义与路由指导，在制图过程中把布局缺陷归一成可执行诊断，并在成图后提供路径、上下游、循环、枢纽和版本差异分析。图中的节点、文字、连线、方向和状态用确定性 HTML/CSS/SVG 绘制，运行相应布局校验并检查实际导出画面。只有需要生成不含文字的背景时才使用 `joyally-image`。
- **软件架构视角选型：** 读[架构视角](references/architecture-viewpoints.md)。C4 系统上下文图和容器图使用各自的显式语义画像；组件、代码和部署视角目前单独核对语义，不把通用图形类型当成标准符合性证明。
- **可点击、缩放、编辑、聚焦或探索的结构化图：** 读[交互图](references/interactive-diagram.md)；嵌入报告或产品时读[嵌入契约](references/embedding.md)。使用本 Skill 的 `scripts/joyally-diagram.mjs` 和 `runtime/diagram`，保留类型化 JSON 源、交互 HTML 与静态预览。
- **思维导图：** 读[思维导图](references/mindmaps.md)，由本 Skill 负责分类语义、Markmap 源、交互 HTML、静态 PNG/SVG 导出及实图验收；需要图片时交付图片。
- **分层架构图：** 读[分层架构图](references/layered-architecture.md)，保留可编辑 HTML；调用、数据流或依赖关系改走结构化图示路径。

## Output Convention

保留可编辑源，逐图核对标签、连线端点、分组、画布留白与阅读顺序。检查实际导出画面。交互图还要检查键盘、窄屏、Reduced Motion、打印与静态回退。分别报告源文件、静态校验、浏览器画面和目标页面的实际结果。

交互运行时随本 Skill 离线提供，生产命令直接调用 `node <joyally-diagrams-dir>/scripts/joyally-diagram.mjs`。Charts 的旧 `joyally-diagram.mjs` 和 `joyally-archify.mjs` 命令仍可调用。
