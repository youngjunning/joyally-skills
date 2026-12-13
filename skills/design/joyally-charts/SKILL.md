---
name: joyally-charts
description: 设计、实现和验收数据图表及结构化图示，包括页面统计图、静态架构图、流程图和可交互图表。按任务选择图表方案，维护类型化图示源、运行时与视觉回归；页面整体设计由 joyally-design 负责，生成背景图像时使用 joyally-image。
metadata:
  author: 杨俊宁
  email: luozhu2021@gmail.com
---

# Joyally Charts

本 Skill 是图表和结构化图示的制作入口。先确认读者要从数据或关系中判断什么、真实数据与来源、图表所在的产品、交互要求、目标视口和可编辑源。页面整体布局、品牌方向和语义色由 `joyally-design` 提供；本 Skill 负责图表类型、实现、数据语义、运行时和图表内部验收。同一项目可以按图表任务并用多种方案。已有项目先核对其实际使用的方案。

## Type Routing

- **页面数据图表：** 读[数据图表选型与验收](references/data-charts.md)，从 Recharts、Chart.js、Tremor Raw、TanStack Charts 和 visx 中按每张图的任务选用；Tremor Raw 的图表基于 Recharts。选型不表示五套依赖都要安装。
- **静态架构、知识、流程或关系图：** 读[结构化静态图](references/knowledge-map.md)；系统调用关系可读[系统架构关系图](references/system-architecture-relationships.md)。静态架构图还要读[静态架构分析](references/static-architecture-analysis.md)，在制图前生成语义与路由指导，在制图过程中把布局缺陷归一成可执行诊断，并在成图后提供路径、上下游、循环、枢纽和版本差异分析。图中的节点、文字、连线、方向和状态用确定性 HTML/CSS/SVG 绘制，运行相应布局校验并检查实际导出画面。只有需要生成不含文字的背景时才使用 `joyally-image`。
- **软件架构视角选型：** 读[架构视角](references/architecture-viewpoints.md)。C4 系统上下文图和容器图使用各自的显式语义画像；组件、代码和部署视角目前单独核对语义，不把通用图形类型当成标准符合性证明。
- **可点击、缩放、编辑、聚焦或探索的结构化图：** 读[交互图](references/interactive-diagram.md)；嵌入报告或产品时读[嵌入契约](references/embedding.md)。使用本 Skill 的 `scripts/joyally-diagram.mjs` 和 `runtime/diagram`，保留类型化 JSON 源、交互 HTML 与静态预览。
- **思维导图：** 读[思维导图](references/mindmaps.md)，保留 Markmap Markdown 和可阅读的交互视图。
- **分层架构图：** 读[分层架构图](references/layered-architecture.md)，保留可编辑 HTML；调用、数据流或依赖关系改走结构化图示路径。

## Output Convention

逐张图核对数据口径、单位、时间范围、空值、图形编码、标注、图例和可访问文字；同一产品中的色彩语义、交互状态与页面保持一致。按参考图复刻时，在同一视口逐项比较图形、坐标、端点、标注、图例、数值和间距；有差异就列出并修正，不用“类似”代替验收。交互图还要检查键盘、窄屏、Reduced Motion 与静态回退。分别报告源文件、静态校验、浏览器画面和目标页面的实际结果。
